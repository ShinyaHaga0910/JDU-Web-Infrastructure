#!/usr/bin/env python3
"""One teacher run and one student run for the S3-free Web Lab foundation."""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager, suppress
import errno
import fcntl
import hashlib
import http.client
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import secrets
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import tempfile
import termios
from threading import Event, Thread
import time
import tty
from unicodedata import east_asian_width
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import urlopen
import uuid


REGION = 'us-east-1'
PORTAL_STACK = 'jdu-web-infrastructure-portal'
PORTAL_NOT_READY = {
    'en': 'The grading portal is not ready. Run teacher setup again in teacher CloudShell and complete Google sign-in setup.',
    'ja': '採点ポータルはまだ利用できません。教師用CloudShellで初回セットアップ（teacher）を再実行し、Googleログインの設定まで完了してください。',
    'ru': 'Портал оценок ещё не готов. Повторите teacher в CloudShell преподавателя и завершите настройку входа Google.',
    'uz': 'Baholash portali hali tayyor emas. O‘qituvchi CloudShell da teacher ni qayta bajarib, Google kirishini sozlashni tugating.',
}
TEACHER_STACK = 'jdu-web-infrastructure-teacher'
STUDENT_STACK_PREFIX = 'jdu-web-infrastructure-student-'
REPO = 'https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure'
TOOLS = 'development/01_roles/cyber_security/tools'
BOOT = TOOLS + '/web_lab_bootstrap'
TEACHER = TOOLS + '/web_lab_teacher'
ASSESSMENT = TOOLS + '/web_lab_assessment'
LOCK = 'development/03_knowledge/aws_official/web_lab_packages_2026-10-15'
ROLES = {role.lower(): role for role in ('Bastion', 'Web', 'Dns', 'Db', 'Repo')}
IPS = dict(bastion='10.20.1.10', web='10.20.1.20', dns='10.20.2.10', db='10.20.2.20', repo='10.20.2.30')
ACCOUNT = re.compile('[0-9]{12}')
RELEASE = 'web-2026-10-r1'
GUEST_ROOT = '/var/lib/jdu-web-classroom'
SESSION_PREFERENCES = 'SSM-SessionManagerRunShell'
SESSION_PROMPT = rf'''if [ -r {GUEST_ROOT}/configured.json ] && [ "$(id -un)" = ssm-user ]; then cd "$HOME" && exec env PS1='\u@\h:\w\$ ' bash --norc -i; fi'''
PORT = 18974
MAX_ASSET = 200 * 1024 * 1024
ARCHIVE_TARGET = 160 * 1024 * 1024
ASSET_DOWNLOAD_WORKERS = 8
ARCHIVE_TRANSFER_WORKERS = 5
UBUNTU_SNAPSHOT = 'https://snapshot.ubuntu.com/ubuntu/20261015T090000Z/'
UBUNTU_BUNDLE_URL = ('https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/releases/download/'
                     'classroom-ubuntu-packages-20261204/jdu-ubuntu-noble-amd64-20261015.tar')
UBUNTU_BUNDLE_SHA256 = '22a6aa2aaf6f834de6aec320746749aa83417b3dce8537de4b7a769304b6ec57'
UBUNTU_BUNDLE_LIMIT = 850 * 1024 * 1024
AWS_PROGRESS_INTERVAL = 30
STAGES = {
    'teacher': ('aws', 'stack', 'invites', 'portal', 'done'),
    'student': ('aws', 'session_tool', 'stack', 'waiting', 'assets', 'repo', 'nodes',
                'ssh', 'lessons', 'grading', 'done'),
    'reset-rdp': ('aws', 'reset_target', 'reset_password', 'reset_done'),
}

# UI messages follow the same order for all four languages.
LABELS = ('teacher', 'student', 'invite', 'share_code', 'paste_code', 'rdp_setup', 'password_reminder', 'password_masked',
          'password', 'password_again', 'password_invalid', 'password_mismatch', 'aws', 'stack', 'waiting',
          'invites', 'assets', 'repo', 'nodes', 'ssh', 'lessons', 'grading', 'done', 'tty', 'input_error', 'invitation_error', 'notice')
TEXT = {
    'en': ('Teacher setup', 'Student setup', 'Course enrollment code', 'Share this code with your students.',
           'Copy and paste the code you received from your teacher.',
           'Choose your own password. You will use it later to open the desktop of the lab’s bastion server (RDP).',
           'Remember this password. If you forget it, you cannot connect and continue the lab.',
           'Each character appears as *. Enter the same password twice.',
           'Choose a password (4–128 characters)', 'Enter the same password again',
           'Use 4–128 characters on one line.', 'The two entries do not match. Enter your password again.',
           'Checking the AWS account and prerequisites',
           'Deploying with CloudFormation', 'Waiting for the AWS resources', 'Preparing the shared course enrollment code',
           'Preparing and transferring package archives', 'Building the signed internal package repository',
           'Preparing and checking the five servers', 'Verifying internal SSH', 'Staging lesson files', 'Registering and testing grading',
           'Foundation setup complete', 'Use an interactive CloudShell terminal.',
           'Check the values entered and the current AWS account.',
           'The course enrollment code is incorrect. Please restart the setup.',
           'Use the assignment portal provided by your teacher to sign in with Google and submit your work.'),
    'ja': ('教師側の構築', '学生側の構築', '授業の共通登録コード', 'このコードを学生に伝えてください。',
           '教師から教えられたコードをコピー＆ペーストで入力してください。',
           '自分でパスワードを決めてください。後で、演習用の踏み台サーバーのデスクトップを開くとき（RDP接続）に使います。',
           'このパスワードを忘れないでください。忘れると踏み台サーバーに接続できず、演習を進められません。',
           '入力した文字は1文字ずつ * で表示されます。同じパスワードを2回入力してください。',
           '自分で決めたパスワード（4〜128文字）', '同じパスワードをもう一度入力',
           'パスワードは1行で4〜128文字にしてください。', '2回の入力が一致しません。もう一度設定してください。',
           'AWSアカウントと前提条件を確認',
           'CloudFormationで構築', 'AWSリソースの準備を待機', '授業の共通登録コードを準備',
           '依存パッケージをまとめて転送', '署名付きの内部パッケージ配布先を構築',
           'サーバー5台を準備・確認', '内部SSHを確認', '授業用ファイルを配置', '採点登録と試験送信', '基盤の構築・確認が完了',
           '対話型のCloudShellで実行してください。', '入力内容と現在のAWSアカウントを確認してください。',
           '共通登録コードが違います。最初からやり直してください。',
           '課題を提出するときは、教師から案内された課題画面に学校のGoogleアカウントでログインしてください。'),
    'ru': ('Настройка преподавателя', 'Настройка студента', 'Код регистрации на курс', 'Передайте этот код студентам.',
           'Скопируйте и вставьте код, который вам дал преподаватель.',
           'Придумайте свой пароль. Позже он понадобится, чтобы открыть рабочий стол учебного сервера доступа (RDP).',
           'Запомните этот пароль. Если вы его забудете, то не сможете подключиться к серверу и продолжить практикум.',
           'Каждый введённый символ отображается как *. Введите один и тот же пароль дважды.',
           'Придуманный пароль (4–128 символов)', 'Введите тот же пароль ещё раз',
           'Введите от 4 до 128 символов в одной строке.', 'Введённые пароли не совпадают. Попробуйте ещё раз.',
           'Проверка аккаунта AWS и требований',
           'Развёртывание через CloudFormation', 'Ожидание ресурсов AWS', 'Подготовка общего кода регистрации на курс',
           'Подготовка и передача архивов с пакетами', 'Создание подписанного внутреннего репозитория пакетов',
           'Настройка и проверка пяти серверов', 'Проверка внутреннего SSH', 'Размещение учебных файлов', 'Регистрация и проверка оценивания',
           'Базовая настройка завершена', 'Используйте интерактивный терминал CloudShell.',
           'Проверьте введённые данные и текущий аккаунт AWS.',
           'Неверный код регистрации на курс. Запустите настройку заново.',
           'Для сдачи заданий откройте страницу, указанную преподавателем, и войдите через учебный аккаунт Google.'),
    'uz': ('O‘qituvchi muhiti', 'Talaba muhiti', 'Kursga ro‘yxatdan o‘tish kodi', 'Ushbu kodni talabalarga bering.',
           'O‘qituvchi bergan kodni nusxalab, kiritish maydoniga joylang.',
           'Parolni o‘zingiz tanlang. Keyin undan amaliyotdagi oraliq serverning ish stolini ochishda (RDP) foydalanasiz.',
           'Bu parolni unutmang. Parolni unutsangiz, serverga ulana olmaysiz va amaliyotni davom ettira olmaysiz.',
           'Har bir kiritilgan belgi * ko‘rinishida chiqadi. Bir xil parolni ikki marta kiriting.',
           'O‘zingiz tanlagan parol (4–128 belgi)', 'Xuddi shu parolni yana kiriting',
           'Parol bir qatorda 4–128 belgidan iborat bo‘lsin.', 'Parollar mos kelmadi. Qaytadan kiriting.',
           'AWS hisobi va talablarni tekshirish',
           'CloudFormation orqali yaratish', 'AWS resurslarini kutish', 'Kurs uchun umumiy ro‘yxatdan o‘tish kodini tayyorlash',
           'Paket arxivlarini tayyorlash va uzatish', 'Imzolangan ichki paket repozitoriysini yaratish',
           'Beshta serverni tayyorlash va tekshirish', 'Ichki SSH aloqasini tekshirish', 'Dars fayllarini joylash', 'Ro‘yxatdan o‘tkazish va baholashni tekshirish',
           'Asosiy muhit tayyor', 'Interaktiv CloudShell terminalidan foydalaning.',
           'Kiritilgan ma’lumotlar va joriy AWS hisobini tekshiring.',
           'Kursga ro‘yxatdan o‘tish kodi noto‘g‘ri. Sozlashni boshidan boshlang.',
           'Topshiriqni topshirish uchun o‘qituvchi bergan sahifaga ta’lim muassasasining Google hisobi bilan kiring.'),
}
SERVER_NAMES = {
    'en': ('Bastion server', 'Web server', 'DNS server', 'Database server', 'Package server'),
    'ja': ('踏み台サーバー', 'Webサーバー', 'DNSサーバー', 'DBサーバー', '配布サーバー'),
    'ru': ('Сервер доступа', 'Веб-сервер', 'DNS-сервер', 'Сервер базы данных', 'Сервер пакетов'),
    'uz': ('Oraliq server', 'Veb-server', 'DNS serveri', 'Ma’lumotlar bazasi serveri', 'Paket tarqatish serveri'),
}
SESSION_TOOL = {
    'en': 'Preparing the AWS Session Manager plugin',
    'ja': 'AWS Session Managerプラグインを準備',
    'ru': 'Подготовка плагина AWS Session Manager',
    'uz': 'AWS Session Manager plaginini tayyorlash',
}
PROGRESS_TEXT = {
    'en': ('Total stages: {total}', 'This takes about {minutes} minutes. Keep this terminal open.',
           'Waiting for AWS · elapsed {elapsed}'),
    'ja': ('全{total}工程', '{minutes}分程度かかります。この画面を開いたままお待ちください。',
           'AWSで処理中です · 経過 {elapsed}'),
    'ru': ('Всего этапов: {total}', 'Это займёт около {minutes} минут. Оставьте терминал открытым.',
           'Ожидание AWS · прошло {elapsed}'),
    'uz': ('Jami {total} bosqich', 'Bu taxminan {minutes} daqiqa davom etadi. Terminalni ochiq qoldiring.',
           'AWS jarayoni davom etmoqda · o‘tgan vaqt {elapsed}'),
}
RESET_LABELS = ('reset-rdp', 'reset_target', 'reset_choice', 'reset_password', 'reset_done', 'reset_error')
RESET_TEXT = {
    'en': ('Reset your RDP password', 'Check your bastion server', 'Enter the number of your Lab',
           'Set a new password', 'RDP password reset complete',
           'Use the CloudShell where you set up this Lab. Check that the bastion is running and managed by Systems Manager.'),
    'ja': ('RDPパスワードの再設定', '自分の踏み台サーバーを確認', '対象のLabの番号を入力',
           '新しいパスワードを設定', 'RDPパスワードの再設定が完了しました',
           'このLabを構築したCloudShellを開き、踏み台サーバーが稼働中でSystems Managerに接続されていることを確認してください。'),
    'ru': ('Сброс пароля RDP', 'Проверка вашего сервера доступа', 'Введите номер вашей лабораторной среды',
           'Задайте новый пароль', 'Пароль RDP успешно изменён',
           'Откройте CloudShell, где вы настроили эту среду. Убедитесь, что сервер доступа запущен и подключён к Systems Manager.'),
    'uz': ('RDP parolini qayta o‘rnatish', 'Oraliq serveringizni tekshirish', 'Lab raqamingizni kiriting',
           'Yangi parolni tanlang', 'RDP paroli qayta o‘rnatildi',
           'Lab muhitini sozlagan CloudShell’ni oching. Oraliq server ishlayotganini va Systems Manager’ga ulanganini tekshiring.'),
}
STUDENT_WAIT_TEXT = {
    'en': ('CloudFormation finished. Waiting for all five servers to connect to Systems Manager.',
           'All five servers are connected. Installing the setup helpers.'),
    'ja': ('CloudFormationの構築が完了しました。5台のサーバーがSystems Managerに接続するのを待っています。',
           '5台すべてが接続しました。サーバーにセットアップ用のファイルを配置しています。'),
    'ru': ('CloudFormation завершил развёртывание. Ожидается подключение всех пяти серверов к Systems Manager.',
           'Все пять серверов подключены. Размещаются файлы для настройки.'),
    'uz': ('CloudFormation muhitni yaratdi. Beshta serverning Systems Manager’ga ulanishi kutilmoqda.',
           'Beshta serverning barchasi ulandi. Sozlash fayllari joylanmoqda.'),
}


PACKAGE_LABELS = ('package_hint', 'download_progress', 'packing', 'archive_progress', 'repo_hint', 'package_elapsed',
                  'archive_reuse_check', 'archive_reused')
PACKAGE_TEXT = {
    'en': ('Downloading and transferring packages may take about 20 minutes. Keep this terminal open.',
           'Files downloaded and verified {done}/{total}', 'Grouping verified files into archives.',
           'Archives transferred and verified {done}/{total}',
           'The package server is unpacking the archives and verifying each file. Keep this terminal open.',
           'Working · elapsed {elapsed}',
           'Checking for previously transferred archives on the package server.',
           'Verified and reused {count} package files in the existing archives. Download and transfer skipped.'),
    'ja': ('パッケージの取得と転送は、通信状況によって20分程度かかることがあります。この画面を開いたままお待ちください。',
           '取得・検証済みのファイル {done}/{total}', '検証済みのファイルをアーカイブにまとめています。',
           '転送・検証済みのアーカイブ {done}/{total}',
           '配布サーバーでアーカイブを展開し、ファイルを一つずつ検証しています。この画面を開いたままお待ちください。',
           '処理中です · 経過 {elapsed}',
           '配布サーバーに転送済みのアーカイブを確認しています。',
           '確認済みのアーカイブに含まれる {count} ファイルを再利用します。取得と転送を省略します。'),
    'ru': ('Загрузка и передача пакетов могут занять около 20 минут. Оставьте терминал открытым.',
           'Файлов загружено и проверено {done}/{total}', 'Проверенные файлы объединяются в архивы.',
           'Архивов передано и проверено {done}/{total}',
           'Сервер пакетов распаковывает архивы и проверяет каждый файл. Оставьте терминал открытым.',
           'Выполняется · прошло {elapsed}',
           'Проверяются ранее переданные архивы на сервере пакетов.',
           'Проверенные архивы с {count} файлами будут использованы повторно. Загрузка и передача пропущены.'),
    'uz': ('Paketlarni yuklab olish va uzatish taxminan 20 daqiqa olishi mumkin. Terminalni ochiq qoldiring.',
           'Yuklab olingan va tekshirilgan fayllar {done}/{total}', 'Tekshirilgan fayllar arxivlarga yig‘ilmoqda.',
           'Uzatilib, tekshirilgan arxivlar {done}/{total}',
           'Paket tarqatish serveri arxivlarni ochib, har bir faylni tekshirmoqda. Terminalni ochiq qoldiring.',
           'Jarayon davom etmoqda · o‘tgan vaqt {elapsed}',
           'Paket tarqatish serveriga avval uzatilgan arxivlar tekshirilmoqda.',
           'Tekshirilgan arxivlardagi {count} ta fayl qayta ishlatiladi. Yuklab olish va uzatish o‘tkazib yuboriladi.'),
}


STUDENT_SUCCESS = {
    'en': 'Student environment setup is complete.',
    'ja': '学生用の環境設定が完了しました。',
    'ru': 'Настройка учебной среды студента завершена.',
    'uz': 'Talaba muhiti sozlandi.',
}

SESSION_PROMPT_MANUAL = {
    'en': 'Could not enable the Session Manager prompt automatically. See P0 for the terminal command to display your current directory.',
    'ja': 'Session Managerの現在地表示を自動設定できませんでした。P0にある端末コマンドで表示できます。',
    'ru': 'Не удалось включить автоматический показ текущего каталога в Session Manager. Команда для терминала приведена в P0.',
    'uz': 'Session Manager’da joriy katalogni avtomatik ko‘rsatish sozlanmadi. Terminal buyrug‘i P0 da berilgan.',
}


STUDENT_RDP = {
    'en': ('Use Windows Remote Desktop Connection (RDP) to connect to the bastion server.',
           'Public IP  {ip}  |  Username  labuser'),
    'ja': ('Windowsの「リモート デスクトップ接続」（RDP）で踏み台サーバーに接続してください。',
           '公開IP  {ip}  |  ユーザー名  labuser'),
    'ru': ('Подключитесь к серверу доступа через «Подключение к удалённому рабочему столу» (RDP) в Windows.',
           'Публичный IP  {ip}  |  Имя пользователя  labuser'),
    'uz': ('Windows’dagi Remote Desktop Connection (RDP) orqali oraliq serverga ulaning.',
           'Ommaviy IP  {ip}  |  Foydalanuvchi nomi  labuser'),
}


class Screen:
    def __init__(self, language, role):
        self.language = language
        self.text = dict(zip(LABELS, TEXT[language]))
        self.text.update(zip(RESET_LABELS, RESET_TEXT[language]))
        self.text.update(zip(('wait_for_ssm', 'deploy_helpers'), STUDENT_WAIT_TEXT[language]))
        self.text.update(zip(PACKAGE_LABELS, PACKAGE_TEXT[language]))
        self.text['session_tool'] = SESSION_TOOL[language]
        self.text['student_success'] = STUDENT_SUCCESS[language]
        self.text['rdp_instruction'], self.text['rdp_details'] = STUDENT_RDP[language]
        self.text['portal'] = {'en':'Set up the grading portal and Google sign-in', 'ja':'採点ポータルとGoogleログインを設定',
            'ru':'Настройка портала оценок и входа Google', 'uz':'Baholash portali va Google kirishini sozlash'}[language]
        self.text['portal_incomplete'] = PORTAL_NOT_READY[language]
        self.stages = STAGES[role]
        self.total = len(self.stages)
        total_label, wait_hint, self.wait_update = PROGRESS_TEXT[language]
        self.wait_hint = wait_hint.format(minutes=5)
        self.servers = dict(zip(ROLES, SERVER_NAMES[language]))
        print('\n' + '═' * 56 + f'\n  JDU WEB INFRASTRUCTURE  /  {self.text[role]}\n'
              f'  {total_label.format(total=self.total)}\n' + '═' * 56)

    def step(self, key):
        number = self.stages.index(key) + 1
        print(f'\n┌─ {number:02d}/{self.total:02d}  {self.text[key]}', flush=True)

    def record(self, value):
        print(f'│  {value}', flush=True)

    @contextmanager
    def aws_wait(self, *, hint=None, progress=None):
        self.record(self.wait_hint if hint is None else self.text[hint])
        template = self.wait_update if hint is None else self.text['package_elapsed']
        started = time.monotonic()
        finished = Event()

        def show_elapsed():
            while not finished.wait(AWS_PROGRESS_INTERVAL):
                minutes, seconds = divmod(int(time.monotonic() - started), 60)
                detail = progress() if progress is not None else ''
                suffix = f' ({detail})' if detail else ''
                self.record(template.format(elapsed=f'{minutes:02d}:{seconds:02d}') + suffix)

        reporter = Thread(target=show_elapsed, daemon=True)
        reporter.start()
        try:
            yield
        finally:
            finished.set()
            reporter.join()

    def prompt(self, key, secret=False):
        prompt = f'  ▸ {self.text[key]}: '
        return masked_password(prompt) if secret else input(prompt)


def masked_password(prompt):
    fd = sys.stdin.fileno()
    original = termios.tcgetattr(fd)
    characters = []
    escape = ''

    try:
        tty.setcbreak(fd)
        print(prompt, end='', file=sys.stderr, flush=True)
        while True:
            char = sys.stdin.read(1)
            if not char or char == '\x04':
                raise EOFError
            if char in '\r\n':
                return ''.join(characters)
            if char == '\x1b':
                escape = char
                continue
            if escape == '\x1b':
                escape = char if char in '[O' else ''
                if escape:
                    continue
            elif escape:
                if '@' <= char <= '~':
                    escape = ''
                continue
            if char in ('\x7f', '\b') and characters:
                characters.pop()
                print('\b \b', end='', file=sys.stderr, flush=True)
            elif char.isprintable():
                characters.append(char)
                print('*', end='', file=sys.stderr, flush=True)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, original)
        print(file=sys.stderr, flush=True)


def encoded(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()


def summary(path):
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def write(path, data):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), 'wb') as stream:
        stream.write(data)


def remote_source(ref, path):
    with urlopen(f'{REPO}/{ref}/{path}', timeout=35) as response:
        data = response.read(4 * 1024 * 1024 + 1)
    if len(data) > 4 * 1024 * 1024:
        raise ValueError('SOURCE_SIZE')
    return data


def ensure_session_plugin(ref):
    if shutil.which('session-manager-plugin'):
        return
    platform_name = {'x86_64': 'linux_64bit', 'aarch64': 'linux_arm64'}.get(platform.machine())
    if not platform_name or not shutil.which('rpm'):
        raise ValueError('SSM_PLUGIN_PLATFORM')
    url = ('https://s3.amazonaws.com/session-manager-downloads/plugin/latest/'
           f'{platform_name}/session-manager-plugin.rpm')
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        key = root / 'aws.asc'
        key.write_bytes(remote_source(ref, BOOT + '/session-manager-signer.asc'))
        package = root / 'session-manager-plugin.rpm'
        signature = root / 'session-manager-plugin.rpm.sig'
        for path, address, limit in ((package, url, 32 * 1024 * 1024), (signature, url + '.sig', 8192)):
            with urlopen(address, timeout=40) as response:
                data = response.read(limit + 1)
            if not 0 < len(data) <= limit:
                raise ValueError('SSM_PLUGIN_SIZE')
            path.write_bytes(data)
        gpg = ['gpg', '--homedir', scratch, '--batch', '--no-options']
        subprocess.run(gpg + ['--import', str(key)], check=True, capture_output=True)
        status = subprocess.check_output(gpg + ['--status-fd', '1', '--verify', str(signature), str(package)],
                                         stderr=subprocess.DEVNULL, text=True)
        fingerprint = '7959637124CE093AD501D47A2C4D4AFF6F6757EE'
        if not any(line.startswith(f'[GNUPG:] VALIDSIG {fingerprint} ') for line in status.splitlines()):
            raise ValueError('SSM_PLUGIN_SIGNATURE')
        subprocess.run(['sudo', '-n', 'rpm', '-U', str(package)], capture_output=True, check=True)
    if not shutil.which('session-manager-plugin'):
        raise ValueError('SSM_PLUGIN_MISSING')


def invitation(value):
    prefix = 'jdu2.' if 'enrollment_token' in value else 'jdu1.'
    return prefix + base64.urlsafe_b64encode(encoded(value)).decode().rstrip('=')


def parse_invitation(value, account):
    if len(value) > 2048 or not re.fullmatch(r'jdu[12]\.[A-Za-z0-9_-]+', value):
        raise ValueError('INVITATION_FORMAT')
    body = value[5:]
    try:
        info = json.loads(base64.urlsafe_b64decode(body + '=' * (-len(body) % 4)))
    except ValueError:
        raise ValueError('INVITATION_FORMAT') from None
    fields = {'teacher_account', 'api_base_url', 'fixed_ingress_ipv4', 'release_id', 'schema_version'}
    shared = value.startswith('jdu2.')
    fields |= {'enrollment_token'} if shared else {'student_account', 'lab_id', 'lab_token'}
    if (not isinstance(info, dict) or set(info) != fields
            or not all(isinstance(info[k], str) for k in fields - {'schema_version'})
            or not ACCOUNT.fullmatch(info['teacher_account']) or info['teacher_account'] == account
            or not re.fullmatch(r'[A-Za-z0-9_-]{43}', info['enrollment_token' if shared else 'lab_token'])
            or info['release_id'] != RELEASE or info['schema_version'] != 1):
        raise ValueError('INVITATION_ACCOUNT_OR_SCOPE')
    if not shared and (info['student_account'] != account or not re.fullmatch(r'[a-z0-9][a-z0-9-]{2,31}', info['lab_id'])):
        raise ValueError('INVITATION_ACCOUNT_OR_SCOPE')
    return info


def classroom_template(base):
    removed = {'S3Endpoint', 'RepoHandleC3', 'AllNodesHandleC3', 'RepoReadyC3', 'AllNodesReadyC3'}
    for name in removed:
        del base['Resources'][name]
    parameters = {'AvailabilityZone', 'StudentKeyName', 'RdpPasswordHash', 'LabId', 'DeploymentId',
                  'GradingIpv4', 'BastionInstanceType', 'SmallInstanceType', 'DnsInstanceType'}
    base['Parameters'] = {k: {p: v for p, v in value.items() if p != 'Default'}
                          for k, value in base['Parameters'].items() if k in parameters}
    del base['Conditions']
    base['Outputs'].pop('S3Endpoint', None)
    resources = base['Resources']
    resources['BootstrapSg']['Properties']['GroupDescription'] = 'Classroom SSM only'
    resources['BootstrapSg']['Properties']['SecurityGroupEgress'] = [{'IpProtocol': '-1', 'CidrIp': '127.0.0.1/32'}]
    resources['BastionSsmOut']['Properties']['GroupId'] = {'Ref': 'BootstrapSg'}
    resources['SsmSg']['Properties']['SecurityGroupIngress'][0]['SourceSecurityGroupId'] = {'Ref': 'BootstrapSg'}
    for label in ROLES.values():
        resource = resources[label + 'Instance']
        dependencies = [n for n in resource['DependsOn'] if n not in removed]
        resource['DependsOn'] = sorted(set(dependencies) | {'SsmEndpoint', 'SsmMessagesEndpoint', 'BastionSsmOut'})
        properties = resource['Properties']
        properties.pop('UserData')
        properties['IamInstanceProfile'] = 'LabInstanceProfile'
        if label == 'Bastion':
            data = {'write_files': [{'path': '/var/lib/jdu-web-classroom/rdp.hash', 'permissions': '0600',
                                     'content': '${RdpPasswordHash}'}]}
            properties['UserData'] = {'Fn::Base64': {'Fn::Sub': '#cloud-config\n' + json.dumps(data) + '\n'}}
    base['Description'] = 'Five Web Lab nodes with private Systems Manager delivery.'
    return base


def assessment_api_source(ref):
    from build_teacher import inline_source

    sources = {name: remote_source(ref, f'{ASSESSMENT}/{name}.py').decode()
               for name in ('registry', 'grading', 'dashboard', 'progress_api_v2')}
    sources['progress_api'] = remote_source(ref, TEACHER + '/progress_api.py').decode()
    sources['registry_data'] = remote_source(ref, ASSESSMENT + '/assessment-registry.json').decode()
    return inline_source(sources)


SEMESTER_PROMPT = {
    'en': 'Last day of the semester (YYYY-MM-DD, Tashkent time)',
    'ja': '学期最終日を入力してください（YYYY-MM-DD、タシケント時間）',
    'ru': 'Последний день семестра (ГГГГ-ММ-ДД, время Ташкента)',
    'uz': 'Semestrning oxirgi kuni (YYYY-MM-DD, Toshkent vaqti)',
}
TEACHER_EMAIL_PROMPT = {
    'en': 'Enter your school Google email address (@jdu.uz) for the teacher portal',
    'ja': '教師用ポータルで使う学校の Google メールアドレス（@jdu.uz）を入力してください',
    'ru': 'Введите адрес школьного аккаунта Google (@jdu.uz) для портала преподавателя',
    'uz': 'O‘qituvchi portali uchun maktab Google hisobingiz manzilini (@jdu.uz) kiriting',
}


def prepare_assignment_portal(args, directory):
    launcher = remote_source(args.ref, 'development/setup-classroom.sh')
    marker = b"\nref=''\n"
    if launcher.count(marker) != 1:
        raise ValueError('PORTAL_LAUNCHER_REVISION')
    path = Path(directory, 'setup-assignment-portal.sh')
    path.write_bytes(launcher.replace(marker, f"\nref='{args.ref}'\n".encode()))
    try:
        subprocess.run(['bash', str(path), 'portal-setup', '--expires-on', args.expires_on, '--lang', args.lang,
                        '--teacher-email', args.teacher_email, '--classroom-scope', args.classroom_scope], check=True)
    except subprocess.CalledProcessError:
        raise ValueError('PORTAL_SETUP_INCOMPLETE') from None


def assignment_portal_url(cfn):
    from botocore.exceptions import ClientError

    try:
        stack = cfn.describe_stacks(StackName=PORTAL_STACK)['Stacks'][0]
    except ClientError as error:
        info = error.response['Error']
        if info['Code'] == 'ValidationError' and info['Message'] == f'Stack with id {PORTAL_STACK} does not exist':
            return None
        raise
    values = {row['ParameterKey']: row['ParameterValue'] for row in stack.get('Parameters', [])}
    if stack['StackStatus'] not in ('CREATE_COMPLETE', 'UPDATE_COMPLETE', 'UPDATE_ROLLBACK_COMPLETE'):
        return None
    expiry = values.get('PortalExpiresAt', '')
    if not re.fullmatch(r'[0-9]{10}', expiry) or time.time() >= int(expiry):
        return None
    if values.get('PortalMode') != 'enabled' or values.get('CheckerEnabled') != 'true':
        return None
    for row in stack.get('Outputs', []):
        if row['OutputKey'] == 'PortalUrl':
            origin = row['OutputValue']
            if (re.fullmatch(r'https://[a-z0-9]{10,64}\.[a-z0-9]{2,16}\.lambda-web\.us-east-1\.on\.aws', origin)
                    and values.get('PublicOrigin') == origin):
                return origin
    return None


def teacher_run(args, screen, session, account, work):
    import install_teacher

    key_path = work / 'enrollment.private.json'
    if not key_path.exists():
        write(key_path, encoded({'token': secrets.token_urlsafe(32)}))
    token = install_teacher.read_private(key_path)['token']
    if not re.fullmatch(r'[A-Za-z0-9_-]{43}', token):
        raise ValueError('ENROLLMENT_KEY')
    enrollment = (assessment_api_source(args.ref), hashlib.sha256(token.encode()).hexdigest())
    args.classroom_scope = hashlib.sha256(('classroom-v1:' + enrollment[1]).encode()).hexdigest()
    screen.step('stack')
    name = TEACHER_STACK
    with screen.aws_wait():
        credentials = install_teacher.install(session, session.client('cloudformation'), session.client('ec2'), account,
                                              name, work, distribution_bucket=False, inform=lambda *_, **__: None,
                                              enrollment=enrollment)
    screen.record(name)
    screen.step('invites')
    info = {k: credentials[k] for k in ('schema_version', 'api_base_url', 'fixed_ingress_ipv4', 'release_id')}
    code = work / 'classroom.invitation.txt'
    data = (invitation(dict(info, teacher_account=account, enrollment_token=token)) + '\n').encode()
    if not code.exists():
        write(code, data)
    elif code.is_symlink() or code.stat().st_mode & 0o077 or code.read_bytes() != data:
        raise ValueError('EXISTING_INVITATION_DIFFERS')
    return data.decode().strip()


def capacity(ec2):
    zones = {x['ZoneName'] for x in ec2.describe_availability_zones(Filters=[
        {'Name': 'zone-type', 'Values': ['availability-zone']}, {'Name': 'state', 'Values': ['available']},
    ])['AvailabilityZones']}
    families = ('t3a', 't3')
    sizes = ('micro', 'small', 'medium')
    offers = ec2.get_paginator('describe_instance_type_offerings').paginate(LocationType='availability-zone', Filters=[
        {'Name': 'instance-type', 'Values': [f'{f}.{s}' for f in families for s in sizes]},
    ])
    available = {(o['Location'], o['InstanceType']) for page in offers for o in page['InstanceTypeOfferings']}
    for family in families:
        for zone in sorted(zones):
            if all((zone, f'{family}.{size}') in available for size in sizes):
                return zone, family
    raise ValueError('EC2_CAPACITY')


def rdp_password_hash(screen):
    screen.record(screen.text['rdp_setup'])
    screen.record(screen.text['password_reminder'])
    screen.record(screen.text['password_masked'])
    while True:
        password = screen.prompt('password', secret=True)
        if not 4 <= len(password) <= 128 or any(ch in password for ch in '\r\n\0'):
            screen.record(screen.text['password_invalid'])
            continue
        if password != screen.prompt('password_again', secret=True):
            screen.record(screen.text['password_mismatch'])
            continue
        return subprocess.check_output(
            ['openssl', 'passwd', '-6', '-stdin'], input=(password + '\n').encode()
        ).decode().strip()


def stack_setup(cfn, ec2, account, invite, work, ref, screen):
    import install_teacher
    name = STUDENT_STACK_PREFIX + invite['lab_id']
    # Validate bytes even on resume. A changed installer revision must not adopt a different stack.
    body = json.dumps(classroom_template(json.loads(remote_source(ref, 'development/templates/web-lab-student.template.json'))), separators=(',', ':'))
    intent_path = work / 'deployment.json'
    receipt = work / 'stack.json'
    stack = install_teacher.find_stack(cfn, name)
    if receipt.exists() and not stack:
        raise ValueError('STACK_MISSING')
    if intent_path.exists():
        state = install_teacher.read_private(intent_path)
        if (state['account'], state['name'], state['ref']) != (account, name, ref):
            raise ValueError('DEPLOYMENT_IDENTITY')
    elif stack:
        raise ValueError('UNOWNED_STACK')
    else:
        nodes = ec2.get_paginator('describe_instances').paginate(Filters=[
            {'Name': 'instance-state-name', 'Values': ['pending', 'running', 'stopping', 'stopped', 'shutting-down']},
        ])
        if sum(len(r['Instances']) for page in nodes for r in page['Reservations']) + 5 > 9:
            raise ValueError('EC2_BUDGET')
        zone, family = capacity(ec2)
        key = ec2.describe_key_pairs(KeyNames=['vockey'], IncludePublicKey=True)['KeyPairs'][0]
        public = ' '.join(key['PublicKey'].split()[:2])
        if not re.fullmatch(r'ssh-(rsa|ed25519) [A-Za-z0-9+/=]+', public):
            raise ValueError('ACADEMY_PUBLIC_KEY')
        cfn.validate_template(TemplateBody=body)
        state = dict(account=account, name=name, ref=ref, deployment_id=str(uuid.uuid4()), public_key=public, zone=zone, family=family)
        write(intent_path, encoded(state))
    if not stack:
        password_hash = rdp_password_hash(screen)
        values = dict(AvailabilityZone=state['zone'], StudentKeyName='vockey', RdpPasswordHash=password_hash,
                      LabId=invite['lab_id'], DeploymentId=state['deployment_id'], GradingIpv4=invite['fixed_ingress_ipv4'])
        for field, size in (('Bastion', 'medium'), ('Small', 'small'), ('Dns', 'micro')):
            values[field+'InstanceType'] = state['family'] + '.' + size
        stack_id = cfn.create_stack(StackName=name, TemplateBody=body, DisableRollback=True, ClientRequestToken=state['deployment_id'],
                                    Parameters=[{'ParameterKey': k, 'ParameterValue': v} for k, v in values.items()])['StackId']
    else:
        ids = {p['ParameterKey']: p['ParameterValue'] for p in stack['Parameters']}
        if ids['DeploymentId'] != state['deployment_id'] or ids['LabId'] != invite['lab_id']:
            raise ValueError('WRONG_STACK')
        stack_id = stack['StackId']
        live = cfn.get_template(StackName=stack_id, TemplateStage='Original')['TemplateBody']
        if (json.loads(live) if isinstance(live, str) else live) != json.loads(body):
            raise ValueError('STACK_TEMPLATE_CHANGED')
    if receipt.exists() and install_teacher.read_private(receipt)['id'] != stack_id:
        raise ValueError('STACK_REPLACED')
    if not receipt.exists():
        write(receipt, encoded({'id': stack_id}))
    return state, stack_id


def wait_online(ssm, nodes):
    for _ in range(60):
        info = ssm.describe_instance_information(Filters=[{'Key': 'InstanceIds', 'Values': list(nodes.values())}])
        if {i['InstanceId'] for i in info['InstanceInformationList'] if i['PingStatus'] == 'Online'} == set(nodes.values()):
            return
        time.sleep(10)
    raise ValueError('SSM_ONLINE')


def command(ssm, node, shell, seconds=300):
    request = ssm.send_command(InstanceIds=[node], DocumentName='AWS-RunShellScript',
                               Parameters={'commands': [shell], 'executionTimeout': [str(seconds)]})['Command']['CommandId']
    end = time.monotonic() + seconds + 45
    while time.monotonic() < end:
        try:
            state = ssm.get_command_invocation(CommandId=request, InstanceId=node)
        except ssm.exceptions.InvocationDoesNotExist:
            time.sleep(2)
            continue
        if state['Status'] == 'Success':
            return state['StandardOutputContent'].strip()
        if state['Status'] not in ('Pending', 'InProgress', 'Delayed'):
            diagnostics = state.get('StandardErrorContent', '')
            last = diagnostics.rstrip().splitlines()[-1:] if diagnostics else []
            # Include only the Python exception type, never remote stdout, argv or input.
            failure = last[0].split(':', 1)[0] if last else ''
            detail = failure if re.fullmatch('[A-Za-z][A-Za-z0-9.]{1,45}', failure) else state['Status']
            raise ValueError(f'SSM_{detail} {request}')
        time.sleep(4)
    raise ValueError(f'SSM_TIMEOUT {request}')


def deploy_guest(ref, ssm, nodes, installer_ref):
    files = ('classroom_guest.py', 'node_bootstrap.py', 'payload_runtime.py', 'release_validation.py', 'internal_ssh_guest.py')
    # The receiver follows the installer protocol when resuming a lab pinned to an older commit.
    encoded_files = {
        name: base64.b64encode(remote_source(installer_ref if name == 'classroom_guest.py' else ref,
                                             BOOT + '/' + name)).decode()
        for name in files
    }
    for node in nodes.values():
        # Separate invocations keep every command comfortably below the SSM input limit.
        for name, data in encoded_files.items():
            command(ssm, node, f'install -d -m 0755 {GUEST_ROOT} && printf %s {shlex.quote(data)} | base64 -d > {GUEST_ROOT}/{name}')
    for name in ('progress_enrollment_guest.py', 'web_progress.py'):
        data = base64.b64encode(remote_source(ref, TEACHER + '/' + name)).decode()
        command(ssm, nodes['bastion'], f'printf %s {shlex.quote(data)} | base64 -d > {GUEST_ROOT}/{name}')


def guest(ssm, node, config, file='classroom_guest.py', seconds=900):
    data = base64.b64encode(encoded(config)).decode()
    return json.loads(command(ssm, node, f'printf %s {shlex.quote(data)} | base64 -d | python3 -B {GUEST_ROOT}/{file}', seconds))


def register_bastion(ref, ssm, bastion, config, deployment):
    from enroll_five_node_progress import encrypt

    helper = 'progress_enrollment_guest.py'
    binding = dict(lab_id=config['lab_id'], release_id=RELEASE, deployment_id=deployment, instance_id=bastion)
    status = guest(ssm, bastion, dict(binding, command='status'), helper)
    source = remote_source(ref, TEACHER + '/web_progress.py')
    request = dict(binding, client_source_b64=base64.b64encode(source).decode(),
                   client_sha256=hashlib.sha256(source).hexdigest())
    if status['credential_present']:
        request['command'] = 'complete' if status['transport_private_key_present'] else 'verify'
    else:
        cert = guest(ssm, bastion, dict(binding, command='recipient'), helper)
        certificate = cert['certificate_pem'].encode()
        if hashlib.sha256(certificate).hexdigest() != cert['certificate_sha256']:
            raise ValueError('GRADING_CERTIFICATE')
        envelope = encoded(dict(binding, schema_version=1, purpose='progress_registration', credentials=config))
        request.update(command='register', ciphertext_b64=base64.b64encode(encrypt(certificate, envelope)).decode())
    result = guest(ssm, bastion, request, helper)
    if not result['registered'] or not result['transport_private_key_retired'] or result['instance_count'] != 5:
        raise ValueError('GRADING_REGISTRATION')


def stage_lessons(ref, ssm, nodes, common):
    base = 'course/labs/resources'
    signed_resources = LOCK + '/web-course-class193548-20261103-r3/assessment'
    files = {name: remote_source(ref, signed_resources + '/' + name)
             for name in ('catalog-app.tar.gz', 'registry.py', 'assessment-registry.json', 'database_secret.py')}
    files['offline_assets.py'] = remote_source(ref, base + '/offline_assets.py')
    files['database_secret.py'] = remote_source(ref, 'development/01_roles/cyber_security/tools/web_lab_assessment/database_secret.py')
    files['classroom-python-packages.json'] = remote_source(ref, LOCK + '/python-packages.json')
    files['classroom-requirements.lock'] = remote_source(ref, LOCK + '/requirements.lock')
    with tempfile.TemporaryDirectory() as scratch:
        helper_path = Path(scratch) / 'stage_resources.py'
        helper_path.write_bytes(remote_source(ref, base + '/stage_resources.py'))
        spec = importlib.util.spec_from_file_location('stage_resources', helper_path)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        encoded_files = {name: base64.b64encode(data).decode() for name, data in files.items()}

        def stage(role):
            request = {k: common[k] for k in ('lab_id', 'deployment_id')}
            request.update(role=role, instance_id=nodes[role], files=encoded_files)
            outcome = helper.send_stage(ssm, nodes[role], request)
            if not outcome['public_resources_ready'] or outcome['role'] != role:
                raise ValueError('LESSON_RESOURCES')

        with ThreadPoolExecutor(max_workers=2) as executor:
            placements = [executor.submit(stage, role) for role in ('web', 'db')]
            for placement in placements:
                placement.result()


def assets(ref):
    definition = json.loads(remote_source(ref, BOOT + '/classroom-dependencies.json'))
    debs = json.loads(remote_source(ref, LOCK + '/deb-packages.json'))
    wheels = json.loads(remote_source(ref, LOCK + '/python-packages.json'))
    profile = json.loads(remote_source(ref, BOOT + '/package-profile.json'))
    index = {}
    versions = {}
    snapshot = f'https://snapshot.ubuntu.com/ubuntu/{definition["ubuntu_snapshot"]}'
    for row in debs:
        if row['package'] == 'firefox':
            continue
        name = Path(row['path']).name
        path = urlsplit(row['source']).path.removeprefix('/ubuntu')
        index[name] = (snapshot + path, row['sha256'])
        versions[row['package']] = row['version']
    for path, digest in definition.get('additional_debs', {}).items():
        index[Path(path).name] = (snapshot + path, digest)
    for wheel in wheels:
        with urlopen(f'https://pypi.org/pypi/{wheel["name"]}/{wheel["version"]}/json', timeout=30) as response:
            matches = [r for r in json.load(response)['urls'] if r['filename'] == wheel['filename']
                       and r['digests']['sha256'] == wheel['sha256'] and urlsplit(r['url']).hostname == 'files.pythonhosted.org']
        if len(matches) != 1:
            raise ValueError('PYTHON_DEPENDENCY_LOCK')
        index[wheel['filename']] = (matches[0]['url'], wheel['sha256'])
    firefox = definition['firefox']
    index[firefox['filename']] = (firefox['url'], firefox['sha256'])
    if not all(re.fullmatch(r'[a-zA-Z0-9_.+%~:-]{1,200}', k)
               and k not in ('.', '..', 'recipe.json') and not k.startswith('jdu-dependencies-')
               and re.fullmatch('[a-f0-9]{64}', v[1]) for k, v in index.items()):
        raise ValueError('DEPENDENCY_LOCK')
    return index, versions, profile['roles'], definition, remote_source(ref, LOCK + '/requirements.lock').decode()


def exchange(port, method, name, digest, path=None):
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=180)
    try:
        headers = {'X-Asset-SHA256': digest}
        if path is None:
            conn.request(method, '/' + name, headers=headers)
        else:
            headers['Content-Length'] = str(path.stat().st_size)
            with path.open('rb') as stream:
                conn.request(method, '/' + name, stream, headers)
        response = conn.getresponse()
        response.read()
        return response.status
    finally:
        conn.close()


def download_asset(name, url, expected, path, *, size_limit=MAX_ASSET):
    digest = hashlib.sha256()
    size = 0
    with urlopen(url, timeout=45) as response, path.open('wb') as stream:
        while chunk := response.read(1024 * 1024):
            size += len(chunk)
            if size > size_limit:
                raise ValueError(f'ASSET_SIZE {name}')
            digest.update(chunk)
            stream.write(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f'ASSET_VERIFICATION {name}')


def download_ubuntu_bundle(path):
    for attempt in range(3):
        try:
            download_asset('ubuntu-package-bundle', UBUNTU_BUNDLE_URL, UBUNTU_BUNDLE_SHA256, path,
                           size_limit=UBUNTU_BUNDLE_LIMIT)
            return
        except HTTPError as error:
            if error.code not in (408, 429, 500, 502, 503, 504) or attempt == 2:
                raise ValueError(f'UBUNTU_BUNDLE_HTTP_{error.code}') from None
        except (OSError, http.client.HTTPException):
            if attempt == 2:
                raise ValueError('UBUNTU_BUNDLE_CONNECTION') from None
        time.sleep(2 ** attempt)


def download_packages(index, cache, directory, update_count):
    if cache.is_symlink():
        raise ValueError('PACKAGE_CACHE_PATH')
    cache.mkdir(mode=0o700, exist_ok=True)
    for partial in cache.glob('.partial-*'):
        partial.unlink(missing_ok=True)

    def reuse(name):
        path = cache / name
        if not path.is_symlink() and path.is_file() and 0 < path.stat().st_size <= MAX_ASSET:
            if summary(path) == index[name][1]:
                return path
        return None

    def save(name, source):
        partial = None
        try:
            with tempfile.NamedTemporaryFile(dir=cache, prefix='.partial-', delete=False) as stream:
                partial = Path(stream.name)
                with source.open('rb') as verified:
                    shutil.copyfileobj(verified, stream, 1024 * 1024)
            saved = cache / name
            partial.replace(saved)
        except OSError as exc:
            if exc.errno not in (errno.ENOSPC, errno.EDQUOT):
                raise
            # CloudShell home storage is limited. This package can still be used in this run.
            return source
        finally:
            if partial is not None:
                partial.unlink(missing_ok=True)
        source.unlink()
        return saved

    def download(name):
        url, expected = index[name]
        source = directory / name
        download_asset(name, url, expected, source)
        return save(name, source)

    with ThreadPoolExecutor(max_workers=ASSET_DOWNLOAD_WORKERS) as executor:
        sources = {name: path for name, path in zip(index, executor.map(reuse, index)) if path is not None}
        update_count(len(sources))
        ubuntu = {name: item for name, item in index.items()
                  if name not in sources and item[0].startswith(UBUNTU_SNAPSHOT)}
        if ubuntu:
            bundle = directory / '.ubuntu-packages.tar'
            try:
                download_ubuntu_bundle(bundle)
                existing = len(sources)
                extracted = load_package_bundle(bundle, ubuntu, directory,
                                                lambda count: update_count(existing + count))
            finally:
                bundle.unlink(missing_ok=True)
            sources.update((name, save(name, path)) for name, path in extracted.items())
        futures = {executor.submit(download, name): name for name in index if name not in sources}
        try:
            for future in as_completed(futures):
                sources[futures[future]] = future.result()
                update_count(len(sources))
        finally:
            for future in futures:
                future.cancel()
    return sources


def load_package_bundle(bundle, index, directory, update_count):
    sources = {}
    update_count(0)
    try:
        with tarfile.open(bundle, mode='r|*') as archive:
            for member in archive:
                if member.name not in index:
                    continue
                name = member.name
                if not member.isfile() or name in sources or not 0 < member.size <= MAX_ASSET:
                    raise ValueError(f'PACKAGE_BUNDLE_MEMBER {name}')
                destination = directory / name
                with archive.extractfile(member) as stream, destination.open('xb') as output:
                    shutil.copyfileobj(stream, output, 1024 * 1024)
                if summary(destination) != index[name][1]:
                    raise ValueError(f'ASSET_VERIFICATION {name}')
                sources[name] = destination
                update_count(len(sources))
    except (OSError, tarfile.TarError):
        raise ValueError('PACKAGE_BUNDLE_READ') from None
    if missing := sorted(index.keys() - sources.keys()):
        raise ValueError(f'PACKAGE_BUNDLE_MISSING {missing[0]}')
    return sources


def build_archives(sources, directory):
    archives = {}
    group = []
    size = 0

    def pack():
        name = f'jdu-dependencies-{len(archives) + 1:04d}.tar'
        path = directory / name
        with tarfile.open(path, 'w', format=tarfile.GNU_FORMAT) as archive:
            for member in group:
                source = sources[member]
                info = tarfile.TarInfo(member)
                info.size = source.stat().st_size
                with source.open('rb') as stream:
                    archive.addfile(info, stream)
        if path.stat().st_size > MAX_ASSET:
            raise ValueError(f'ASSET_SIZE {name}')
        archives[name] = summary(path)
        for member in group:
            if sources[member].parent == directory:
                sources[member].unlink()

    for name in sorted(sources):
        # Allow for block padding and long-name headers in the target size.
        member_size = sources[name].stat().st_size + 2048
        if group and size + member_size > ARCHIVE_TARGET:
            pack()
            group = []
            size = 0
        group.append(name)
        size += member_size
    if group:
        pack()
    return archives


@contextmanager
def transfer_session(node):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    params = json.dumps({'portNumber': [str(PORT)], 'localPortNumber': [str(port)]})
    process = None
    try:
        process = subprocess.Popen(['aws', 'ssm', 'start-session', '--region', REGION, '--target', node,
                                    '--document-name', 'AWS-StartPortForwardingSession', '--parameters', params],
                                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   start_new_session=True)
        for _ in range(30):
            if process.poll() is not None:
                raise ValueError('SSM_PORT_FORWARD')
            try:
                if exchange(port, 'HEAD', 'ready', '0' * 64) == 404:
                    break
            except (OSError, http.client.HTTPException):
                time.sleep(2)
        else:
            raise ValueError('SSM_PORT_FORWARD_TIMEOUT')
        yield port
    finally:
        if process is not None:
            # The AWS CLI starts the Session Manager plugin as a child process.
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
                process.wait()


def transfer(ssm, node, directory, recipe, update_count):
    command(ssm, node, 'systemctl stop jdu-classroom-receiver.service 2>/dev/null || true; '
            f'systemd-run --unit=jdu-classroom-receiver --property=RuntimeMaxSec=3600 python3 -B {GUEST_ROOT}/classroom_guest.py receive')

    def send_archive(name, expected):
        # Each upload uses its own tunnel to avoid sharing a single SSM data stream.
        with transfer_session(node) as port:
            if exchange(port, 'HEAD', name, expected) == 200:
                return
            if exchange(port, 'PUT', name, expected, directory / name) != 201:
                raise ValueError(f'ASSET_VERIFICATION {name}')

    try:
        with ThreadPoolExecutor(max_workers=ARCHIVE_TRANSFER_WORKERS) as executor:
            futures = [executor.submit(send_archive, name, digest) for name, digest in recipe['archives'].items()]
            try:
                for number, future in enumerate(as_completed(futures), 1):
                    future.result()
                    update_count(number)
            finally:
                for future in futures:
                    future.cancel()

        temp = directory / 'recipe.json'
        temp.write_bytes(encoded(recipe))
        expected = summary(temp)
        with transfer_session(node) as port:
            if exchange(port, 'PUT', 'recipe.json', expected, temp) != 201:
                raise ValueError('RECIPE_TRANSFER')
        return expected
    finally:
        command(ssm, node, 'systemctl stop jdu-classroom-receiver.service')


def student_credentials(invite, parent):
    import install_teacher
    import web_progress

    config = {k: invite[k] for k in ('schema_version', 'api_base_url', 'fixed_ingress_ipv4', 'release_id')}
    if 'enrollment_token' not in invite:
        config.update(lab_id=invite['lab_id'], lab_token=invite['lab_token'])
        web_progress.request(config, '/api/web/student/session', {'lab_id': config['lab_id']}, config['lab_token'])
        return config

    endpoint = hashlib.sha256(config['api_base_url'].rstrip('/').encode()).hexdigest()
    identity = parent / f'enrollment-{endpoint}.json'
    if not identity.exists():
        write(identity, encoded({'lab_id': 'lab-' + secrets.token_hex(10), 'lab_token': secrets.token_urlsafe(32)}))
    lab = install_teacher.read_private(identity)
    config.update(lab_id=lab['lab_id'], lab_token=lab['lab_token'])
    request = {k: config[k] for k in ('lab_id', 'lab_token', 'release_id')}
    result = web_progress.request(config, '/api/web/enroll', request, invite['enrollment_token'])
    if result.get('ok') is not True or any(result.get(k) != config[k] for k in ('lab_id', 'release_id')):
        raise ValueError('ENROLLMENT_RECEIPT')
    return config


def student_run(args, screen, session, account, parent):
    import install_teacher

    screen.record(screen.text['paste_code'])
    invite = parse_invitation(screen.prompt('invite').strip(), account)
    if not shutil.which('aws'):
        raise ValueError('SSM_CLIENT')
    with os.fdopen(os.open(parent / 'install.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        from web_progress import ProgressHttpError

        try:
            config = student_credentials(invite, parent)
        except ProgressHttpError as exc:
            if exc.status == 401:
                raise ValueError('INVITATION_REJECTED') from None
            raise
        screen.step('session_tool')
        ensure_session_plugin(args.ref)
        screen.step('stack')
        work = parent / config['lab_id']
        work.mkdir(mode=0o700, exist_ok=True)
        credential_path = work / 'student.credentials.json'
        if not credential_path.exists():
            write(credential_path, encoded(config))
        elif install_teacher.read_private(credential_path) != config:
            raise ValueError('OLD_STUDENT_CREDENTIAL_DIFFERS')
        return setup_student(args, screen, session, account, config, work, invite['teacher_account'])


def enable_session_prompt(ssm):
    try:
        result = ssm.get_document(Name=SESSION_PREFERENCES, DocumentVersion='$DEFAULT', DocumentFormat='JSON')
    except Exception as exc:
        code = getattr(exc, 'response', {}).get('Error', {}).get('Code')
        if code in ('AccessDenied', 'AccessDeniedException', 'UnauthorizedOperation'):
            return False
        if code != 'InvalidDocument':
            raise
    else:
        config = json.loads(result['Content'])
        return config.get('inputs', {}).get('shellProfile', {}).get('linux') == SESSION_PROMPT

    document = {'schemaVersion': '1.0', 'sessionType': 'Standard_Stream',
                'description': 'Show the working directory on configured JDU Web Lab instances.',
                'inputs': {'s3EncryptionEnabled': True, 'cloudWatchEncryptionEnabled': True,
                           'cloudWatchStreamingEnabled': False, 'runAsEnabled': False,
                           'shellProfile': {'linux': SESSION_PROMPT}}}
    try:
        ssm.create_document(Name=SESSION_PREFERENCES, DocumentType='Session', DocumentFormat='JSON',
                            Content=encoded(document).decode())
    except Exception as exc:
        code = getattr(exc, 'response', {}).get('Error', {}).get('Code')
        if code in ('AccessDenied', 'AccessDeniedException', 'UnauthorizedOperation', 'DocumentAlreadyExists',
                    'DocumentLimitExceeded'):
            return False
        raise
    return True


def setup_student(args, screen, session, account, config, work, teacher_account):
    import install_teacher

    intent = work / 'deployment.json'
    ref = install_teacher.read_private(intent)['ref'] if intent.exists() else args.ref
    if not re.fullmatch('[a-f0-9]{40}', ref):
        raise ValueError('SOURCE_REVISION')
    cfn = session.client('cloudformation')
    ssm = session.client('ssm')
    index, versions, roles, definitions, requirements = assets(ref)
    ec2 = session.client('ec2')
    state, stack_id = stack_setup(cfn, ec2, account, config, work, ref, screen)
    screen.step('waiting')
    with screen.aws_wait():
        cfn.get_waiter('stack_create_complete').wait(StackName=stack_id)
        result = cfn.describe_stacks(StackName=stack_id)['Stacks'][0]
        output = {x['OutputKey']: x['OutputValue'] for x in result['Outputs']}
        nodes = {role: output[label + 'InstanceId'] for role, label in ROLES.items()}
        screen.record(screen.text['wait_for_ssm'])
        wait_online(ssm, nodes)
        screen.record(screen.text['deploy_helpers'])
        deploy_guest(ref, ssm, nodes, args.ref)
    common = dict(lab_id=config['lab_id'], deployment_id=state['deployment_id'], release_id=RELEASE,
                  student_public_key=state['public_key'], grading_api_url=config['api_base_url'],
                  grading_ipv4=config['fixed_ingress_ipv4'], instances=nodes)

    def pinned(packages):
        return [f'{n}={versions[n]}' for n in sorted(set(packages) - {'firefox'})]

    screen.step('assets')
    recipe = dict(assets={n: item[1] for n, item in index.items()}, requirements=requirements,
                  packages=pinned(roles['common'] + roles['repo']))
    cache = work / '.package-cache'
    progress = ''

    def download_progress(done):
        nonlocal progress
        first_update = not progress
        progress = screen.text['download_progress'].format(done=done, total=len(index))
        if first_update or done == len(index):
            screen.record(progress)

    def archive_progress(done):
        nonlocal progress
        progress = screen.text['archive_progress'].format(done=done, total=len(recipe['archives']))
        screen.record(progress)

    with screen.aws_wait(hint='archive_reuse_check'):
        repo_hash = guest(ssm, nodes['repo'], {'operation': 'reuse-archives',
                         'pinned_sha256': hashlib.sha256(encoded(recipe)).hexdigest()})['recipe_sha256']
    if repo_hash is None:
        with tempfile.TemporaryDirectory() as scratch, screen.aws_wait(hint='package_hint', progress=lambda: progress):
            directory = Path(scratch)
            sources = download_packages(index, cache, directory, download_progress)
            progress = screen.text['packing']
            screen.record(progress)
            recipe['archives'] = build_archives(sources, directory)
            archive_progress(0)
            repo_hash = transfer(ssm, nodes['repo'], directory, recipe, archive_progress)
    else:
        screen.record(screen.text['archive_reused'].format(count=len(index)))
    screen.step('repo')
    with screen.aws_wait(hint='repo_hint'):
        public_key = guest(ssm, nodes['repo'], {'operation': 'repo', 'recipe_sha256': repo_hash})['key']
    screen.step('nodes')

    def configure_node(role):
        node = nodes[role]
        packages = roles['common'] + roles.get(role, [])
        if role == 'bastion':
            packages += definitions['firefox_libraries'] + definitions['desktop_tools']
        request = dict(common, operation='configure', role=role, instance_id=node, public_key=public_key,
                       packages=pinned(packages), firefox=definitions['firefox'])
        check = guest(ssm, node, request)
        if check['role'] != role or check['instance_id'] != node or not all(check['checks'].values()):
            raise ValueError('ROLE_VERIFICATION')
        return role, node

    with ThreadPoolExecutor(max_workers=len(nodes)) as executor:
        settings = [executor.submit(configure_node, role) for role in nodes]
        for setting in as_completed(settings):
            role, node = setting.result()
            screen.record(f'✓  {screen.servers[role]}  {node}')

    screen.step('ssh')
    peer_roles = [role for role in nodes if role != 'bastion']

    def read_host_key(role):
        node = nodes[role]
        key = command(ssm, node, "cut -d ' ' -f1,2 /etc/ssh/ssh_host_ed25519_key.pub")
        return role, dict(private_ip=IPS[role], instance_id=node, host_key=key)

    bastion = nodes['bastion']
    ssh_id = dict(lab_id=config['lab_id'], deployment_id=state['deployment_id'])
    helper = 'internal_ssh_guest.py'
    with ThreadPoolExecutor(max_workers=len(peer_roles)) as executor:
        peers = dict(executor.map(read_host_key, peer_roles))
        local_key = guest(ssm, bastion, dict(ssh_id, command='init', instance_id=bastion, peers=peers), helper)['public_key']

        def authorize_peer(role):
            node = peers[role]['instance_id']
            request = dict(ssh_id, command='authorize', role=role, instance_id=node, public_key=local_key)
            reply = guest(ssm, node, request, helper)
            if reply != {'role': role, 'instance_id': node, 'authorized': True}:
                raise ValueError('SSH_PEER_VERIFICATION')

        authorizations = [executor.submit(authorize_peer, role) for role in peer_roles]
        for authorization in authorizations:
            authorization.result()

    for role in peer_roles:
        command(ssm, bastion, f'sudo -u labuser timeout 15 /usr/local/bin/lab-ssh {role} < /dev/null')
    screen.step('lessons')
    stage_lessons(ref, ssm, nodes, common)

    screen.step('grading')
    from classroom_checker import provision
    checker_state = dict(account=account, lab_id=config['lab_id'], deployment_id=state['deployment_id'],
                         release_id=RELEASE, stack_id=stack_id, foundation='classroom')
    with screen.aws_wait():
        provision(session, install_teacher.find_stack, lambda path: remote_source(args.ref, path),
                  checker_state, nodes, local_key, teacher_account)
    register_bastion(ref, ssm, bastion, config, state['deployment_id'])
    request_path = work / 'foundation-request.json'
    if not request_path.exists():
        write(request_path, encoded({'id': str(uuid.uuid4())}))
    report = dict(schema_version=1, kind='bootstrap', lab_id=config['lab_id'], release_id=RELEASE,
                  deployment_id=state['deployment_id'], request_id=install_teacher.read_private(request_path)['id'], checks=[
                      dict(id=f'CLASSROOM_{r.upper()}', role=r, instance_id=nodes[r], status='PASS') for r in nodes])
    receipt = guest(ssm, bastion, {'operation': 'submit', 'report': report})
    screen.record('✓  ' + receipt['received_at'])
    from sg_exercise import prepare as prepare_sg_exercises
    prepare_sg_exercises(cfn, ec2, account, stack_id, work / ('sg-exercise-' + state['deployment_id']))
    # The stack output can contain an old address after an instance stop and start.
    instance = ec2.describe_instances(InstanceIds=[bastion])['Reservations'][0]['Instances'][0]
    if not instance.get('PublicIpAddress'):
        raise ValueError('BASTION_PUBLIC_IP')
    if not enable_session_prompt(ssm):
        screen.record(SESSION_PROMPT_MANUAL[screen.language])
    shutil.rmtree(cache, ignore_errors=True)
    return instance['PublicIpAddress']


def reset_labs(cfn, account, parent):
    from install_teacher import find_stack, read_private

    candidates = {}
    for directory in sorted(parent.glob('lab-*')):
        lab_id = directory.name
        if directory.is_symlink() or not directory.is_dir() or not re.fullmatch(r'lab-[a-z0-9-]{1,28}', lab_id):
            continue
        info = directory.stat()
        if info.st_mode & 0o077 or info.st_uid != os.getuid():
            continue
        intent, receipt = directory / 'deployment.json', directory / 'stack.json'
        if not intent.is_file() or not receipt.is_file():
            continue
        try:
            state = read_private(intent)
            stack_id = read_private(receipt)['id']
            deployment = str(uuid.UUID(state['deployment_id']))
        except (AttributeError, KeyError, OSError, TypeError, ValueError):
            continue
        name = STUDENT_STACK_PREFIX + lab_id
        expected_arn = f'arn:aws:cloudformation:{REGION}:{account}:stack/{name}/'
        if (state.get('account') != account or state.get('name') != name or not isinstance(stack_id, str)
                or not stack_id.startswith(expected_arn) or deployment != state['deployment_id']):
            continue
        stack = find_stack(cfn, stack_id)
        if (not stack or stack['StackId'] != stack_id or stack['StackName'] != name
                or stack['StackStatus'] not in ('CREATE_COMPLETE', 'UPDATE_COMPLETE', 'UPDATE_ROLLBACK_COMPLETE')):
            continue
        parameters = {item['ParameterKey']: item['ParameterValue'] for item in stack['Parameters']}
        if (parameters.get('LabId'), parameters.get('DeploymentId')) == (lab_id, deployment):
            candidates[lab_id] = (stack, deployment)
    return candidates


def reset_bastion(cfn, ec2, ssm, account, lab_id, stack, deployment):
    resource = cfn.describe_stack_resource(StackName=stack['StackId'],
                                           LogicalResourceId='BastionInstance')['StackResourceDetail']
    node = resource['PhysicalResourceId']
    output = {item['OutputKey']: item['OutputValue'] for item in stack['Outputs']}
    if (resource['ResourceType'] != 'AWS::EC2::Instance' or resource['StackId'] != stack['StackId']
            or resource['ResourceStatus'] not in ('CREATE_COMPLETE', 'UPDATE_COMPLETE')
            or not re.fullmatch(r'i-[0-9a-f]{8}(?:[0-9a-f]{9})?', node) or output.get('BastionInstanceId') != node):
        raise ValueError('RDP_RESET_TARGET')
    reservations = ec2.describe_instances(InstanceIds=[node])['Reservations']
    instances = [instance for reservation in reservations if reservation['OwnerId'] == account
                 for instance in reservation['Instances'] if instance['InstanceId'] == node]
    if len(instances) != 1:
        raise ValueError('RDP_RESET_TARGET')
    instance, = instances
    tags = {tag['Key']: tag['Value'] for tag in instance.get('Tags', [])}
    if ((tags.get('LabId'), tags.get('DeploymentId'), tags.get('Name')) !=
            (lab_id, deployment, stack['StackName'] + '-bastion') or instance['PrivateIpAddress'] != IPS['bastion']):
        raise ValueError('RDP_RESET_TARGET')
    if instance['State']['Name'] != 'running':
        raise ValueError('RDP_RESET_BASTION_NOT_RUNNING')
    records = ssm.describe_instance_information(Filters=[{'Key': 'InstanceIds', 'Values': [node]}])
    if not any(record['InstanceId'] == node and record['PingStatus'] == 'Online'
               for record in records['InstanceInformationList']):
        raise ValueError('RDP_RESET_SSM_OFFLINE')
    return instance


def reset_rdp(args, screen, session, account, parent):
    from enroll_five_node_progress import encrypt

    screen.step('reset_target')
    cfn, ec2, ssm = (session.client(service) for service in ('cloudformation', 'ec2', 'ssm'))
    with os.fdopen(os.open(parent / 'install.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        candidates = reset_labs(cfn, account, parent)
        if not candidates:
            raise ValueError('RDP_RESET_NO_LAB')
        labs = list(candidates)
        lab_id = labs[0]
        if len(labs) > 1:
            choices = {str(index): lab for index, lab in enumerate(labs, 1)}
            for number, lab in choices.items():
                screen.record(f'{number}. {lab}')
            while True:
                selection = screen.prompt('reset_choice').strip()
                if selection in choices:
                    lab_id = choices[selection]
                    break
        stack, deployment = candidates[lab_id]
        instance = reset_bastion(cfn, ec2, ssm, account, lab_id, stack, deployment)
        node = instance['InstanceId']
        screen.record(f'{lab_id} / {node}')
        screen.step('reset_password')
        binding = dict(lab_id=lab_id, deployment_id=deployment, instance_id=node, nonce=secrets.token_hex(16))
        source = base64.b64encode(remote_source(args.ref, BOOT + '/rdp_reset_guest.py')).decode()
        program = ('import base64,sys; '
                   f'sys.path.insert(0,{GUEST_ROOT!r}); exec(base64.b64decode({source!r}))')

        def request(phase, **fields):
            payload = base64.b64encode(encoded(dict(binding, phase=phase, **fields))).decode()
            shell = f'printf %s {shlex.quote(payload)} | base64 -d | python3 -B -c {shlex.quote(program)}'
            return json.loads(command(ssm, node, shell, seconds=25 if phase == 'cancel' else 90))

        envelope = encoded(dict(binding, purpose='rdp-password-reset', password_hash=rdp_password_hash(screen)))
        try:
            recipient = request('prepare')
            certificate = recipient['certificate_pem'].encode()
            if (recipient['nonce'] != binding['nonce'] or not certificate.startswith(b'-----BEGIN CERTIFICATE-----')
                    or hashlib.sha256(certificate).hexdigest() != recipient['certificate_sha256']):
                raise ValueError('RDP_RESET_CERTIFICATE')
            ciphertext = base64.b64encode(encrypt(certificate, envelope)).decode()
            if request('apply', ciphertext=ciphertext) != dict(binding, applied=True):
                raise ValueError('RDP_RESET_RECEIPT')
        except (Exception, KeyboardInterrupt):
            with suppress(Exception):
                request('cancel')
            raise
    screen.step('reset_done')
    if instance.get('PublicIpAddress'):
        screen.record(f'RDP: {instance["PublicIpAddress"]}  /  labuser')


def student_link_code(args):
    import boto3

    labels = {
        'en': ('Enter the confirmation number shown on the portal', 'Copy this linking code into the portal'),
        'ja': ('採点ページの確認番号を貼り付けてください', 'この連携コードを採点ページに貼り付けてください'),
        'ru': ('Введите номер подтверждения с портала', 'Вставьте этот код привязки на портале'),
        'uz': ('Portalda ko‘rsatilgan tasdiqlash raqamini kiriting', 'Bu bog‘lash kodini portalga kiriting'),
    }[args.lang or 'ja']
    if not re.fullmatch(r'[a-f0-9]{40}', args.ref):
        raise ValueError('SOURCE_REVISION')
    challenge = args.challenge or input(labels[0] + ': ').strip()
    if not re.fullmatch(r'[a-f0-9]{64}', challenge):
        raise ValueError('INVALID_PORTAL_CONFIRMATION_NUMBER')
    session = boto3.Session(region_name=REGION)
    account = session.client('sts').get_caller_identity()['Account']
    if not ACCOUNT.fullmatch(account):
        raise ValueError('AWS_ACCOUNT')
    parent = Path.home() / '.local/share/jdu-web-classroom' / account / 'student'
    with tempfile.TemporaryDirectory() as path:
        for name, source in (('install_teacher.py', TEACHER + '/install_teacher.py'),
                             ('lab_link_code.py', 'development/web_portal_poc/lab_link_code.py')):
            Path(path, name).write_bytes(remote_source(args.ref, source))
        sys.path.insert(0, path)
        from install_teacher import read_private
        from lab_link_code import signed_code

        labs = reset_labs(session.client('cloudformation'), account, parent)
        identities = [read_private(file) for file in sorted(parent.glob('enrollment-*.json'))
                      if re.fullmatch(r'enrollment-[a-f0-9]{64}\.json', file.name)]
        enrolled = {item['lab_id']: item['lab_token'] for item in identities if item.get('lab_id') in labs}
        if args.lab_id:
            lab = args.lab_id
        elif len(enrolled) == 1:
            lab = next(iter(enrolled))
        else:
            if not enrolled:
                raise ValueError('NO_REGISTERED_STUDENT_LAB')
            options = sorted(enrolled)
            for index, name in enumerate(options, 1):
                print(f'[{index}] {name}')
            choice = input('1-' + str(len(options)) + ': ').strip()
            if not re.fullmatch(r'[1-9][0-9]*', choice) or int(choice) > len(options):
                raise ValueError('INVALID_STUDENT_LAB')
            lab = options[int(choice)-1]
        if lab not in enrolled or not re.fullmatch(r'[A-Za-z0-9_-]{43}', enrolled[lab]):
            raise ValueError('NO_REGISTERED_STUDENT_LAB')
        value = signed_code(challenge, lab, account, int(time.time()), hashlib.sha256(enrolled[lab].encode()).hexdigest())
        print(f'{labels[1]}:\n{value}')


def main():
    try:
        return run_cli()
    except KeyboardInterrupt:
        print(file=sys.stderr)
        return 130


def update_student(args):
    import boto3

    if not re.fullmatch('[a-f0-9]{40}', args.ref):
        raise ValueError('SOURCE_REVISION')
    session = boto3.Session(region_name=REGION)
    account = session.client('sts').get_caller_identity()['Account']
    if not ACCOUNT.fullmatch(account):
        raise ValueError('AWS_ACCOUNT')
    parent = Path.home()/'.local/share/jdu-web-classroom'/account/'student'
    if (parent.is_symlink() or not parent.is_dir() or parent.stat().st_mode & 0o077
            or parent.stat().st_uid != os.getuid()):
        raise ValueError('NO_REGISTERED_STUDENT_LAB')
    source = lambda path: remote_source(args.ref, path)
    portal = 'development/web_portal_poc/'
    with tempfile.TemporaryDirectory() as directory:
        for repo_path in (TEACHER + '/install_teacher.py', portal + 'classroom_version.py',
                *(BOOT + '/' + name for name in ('classroom_update.py', 'classroom_checker.py',
                 'setup_internal_ssh.py', 'internal_ssh_guest.py', 'sg_exercise.py'))):
            Path(directory, Path(repo_path).name).write_bytes(source(repo_path))
        sys.path.insert(0, directory)
        from classroom_update import apply
        with os.fdopen(os.open(parent/'install.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)) as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            choices = reset_labs(session.client('cloudformation'), account, parent)
            if not choices:
                raise ValueError('NO_REGISTERED_STUDENT_LAB')
            lab = args.lab_id
            if not lab and len(choices) == 1:
                lab = next(iter(choices))
            if not lab:
                print('Select Lab ID / Lab IDを選択 / Выберите Lab ID / Lab IDni tanlang')
                for index, name in enumerate(choices, 1):
                    print(f'[{index}] {name}')
                options = {str(i): name for i, name in enumerate(choices, 1)}
                lab = options.get(input('> ').strip())
            if lab not in choices:
                raise ValueError('INVALID_STUDENT_LAB')
            stack, deployment = choices[lab]
            print(f'{lab} / {REGION}', flush=True)
            from sg_exercise import prepare as prepare_sg_exercises
            def prepare_network():
                prepare_sg_exercises(session.client('cloudformation'), session.client('ec2'), account,
                                     stack['StackId'], parent / lab / ('sg-exercise-' + deployment))
            version = apply(session, account, lab, stack, deployment, source, command,
                            prepare_network=prepare_network)
            print(f'Complete: {version}', flush=True)


def run_cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=(*STAGES, 'portal-url', 'portal-link-code', 'student-update'))
    parser.add_argument('--ref', required=True, help='Exact GitHub commit for the installer and accompanying source files.')
    parser.add_argument('--lang', choices=TEXT)
    parser.add_argument('--expires-on', help='Last day of the semester in Tashkent (teacher setup)')
    parser.add_argument('--challenge', help='Confirmation number shown on the assignment portal')
    parser.add_argument('--lab-id', help='Select an existing Lab for the portal link code')
    args = parser.parse_args()
    if args.role == 'student-update':
        try:
            update_student(args)
            return 0
        except Exception as error:
            code = str(error) if isinstance(error, ValueError) and re.fullmatch(r'[A-Z][A-Z0-9_]+', str(error)) else type(error).__name__
            print(f'Student update incomplete: {code}', file=sys.stderr)
            return 1
    if args.role == 'portal-link-code':
        try:
            student_link_code(args)
            return 0
        except (OSError, ValueError, RuntimeError) as error:
            print(str(error) if isinstance(error, ValueError) else 'PORTAL_LINK_CODE_UNAVAILABLE', file=sys.stderr)
            return 1
    if args.role == 'portal-url':
        import boto3
        url = assignment_portal_url(boto3.client('cloudformation', region_name=REGION))
        if not url:
            print(PORTAL_NOT_READY[args.lang or 'ja'], file=sys.stderr)
            return 1
        print(url)
        return 0
    if not sys.stdin.isatty():
        print(dict(zip(LABELS, TEXT[args.lang or 'en']))['tty'], file=sys.stderr)
        return 2
    if not args.lang:
        lines = (
            'JDU WEB INFRASTRUCTURE',
            '',
            'Choose your language',
            'Enter one number from 1 to 4, then press Enter.',
            '',
            '[1] English',
            '[2] Japanese',
            '[3] Русский',
            '[4] O‘zbekcha',
        )
        width = 52
        border = '─' * (width + 4)
        print(f'\n┌{border}┐')
        for line in lines:
            columns = sum(2 if east_asian_width(char) in ('W', 'F') else 1 for char in line)
            print(f'│  {line}{" " * (width - columns)}  │')
        print(f'└{border}┘')
        selections = dict(zip('1234', TEXT))
        answer = input('  Enter your number (1-4): ').strip()
        while answer not in selections:
            answer = input('  Please enter 1, 2, 3, or 4: ').strip()
        args.lang = selections[answer]
    screen = Screen(args.lang, args.role)
    try:
        if args.role == 'teacher':
            from datetime import date, datetime
            from zoneinfo import ZoneInfo
            if not args.expires_on:
                args.expires_on = input(SEMESTER_PROMPT[args.lang] + ': ').strip()
            if (not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', args.expires_on)
                    or date.fromisoformat(args.expires_on) < datetime.now(ZoneInfo('Asia/Tashkent')).date()):
                raise ValueError('SEMESTER_END_DATE')
            args.teacher_email = input(TEACHER_EMAIL_PROMPT[args.lang] + ': ').strip().lower()
            while not args.teacher_email.isascii() or not re.fullmatch(r'[^@\s]{1,64}@jdu\.uz', args.teacher_email):
                args.teacher_email = input(TEACHER_EMAIL_PROMPT[args.lang] + ': ').strip().lower()
        screen.step('aws')
        if not re.fullmatch('[a-f0-9]{40}', args.ref):
            raise ValueError('SOURCE_REVISION')
        os.umask(0o077)
        sys.dont_write_bytecode = True
        with tempfile.TemporaryDirectory() as temp:
            sys.path.insert(0, temp)
            for name in ('install_teacher.py', 'web_progress.py', 'enroll_five_node_progress.py'):
                Path(temp, name).write_bytes(remote_source(args.ref, TEACHER + '/' + name))
            if args.role == 'teacher':
                Path(temp, 'build_teacher.py').write_bytes(remote_source(args.ref, ASSESSMENT + '/build_teacher.py'))
            elif args.role == 'student':
                for name in ('classroom_checker.py', 'sg_exercise.py'):
                    Path(temp, name).write_bytes(remote_source(args.ref, BOOT + '/' + name))
            import boto3
            session = boto3.Session(region_name=REGION)
            account = session.client('sts').get_caller_identity()['Account']
            if not ACCOUNT.fullmatch(account):
                raise ValueError('AWS_ACCOUNT')
            screen.record(f'{account} / {REGION}')
            role_dir = 'teacher' if args.role == 'teacher' else 'student'
            work = Path.home() / '.local/share/jdu-web-classroom' / account / role_dir
            if args.role != 'reset-rdp':
                work.mkdir(parents=True, mode=0o700, exist_ok=True)
            if args.role == 'reset-rdp' and not work.exists():
                raise ValueError('RDP_RESET_NO_LAB')
            if work.is_symlink() or not work.is_dir() or work.stat().st_mode & 0o077 or work.stat().st_uid != os.getuid():
                raise ValueError('PRIVATE_WORKSPACE')
            if args.role == 'teacher':
                with os.fdopen(os.open(work / 'install.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)) as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    enrollment_code = teacher_run(args, screen, session, account, work)
            elif args.role == 'student':
                bastion_ip = student_run(args, screen, session, account, work)
            else:
                reset_rdp(args, screen, session, account, work)
                return 0
        if args.role == 'teacher':
            screen.step('portal')
            with tempfile.TemporaryDirectory() as portal_directory:
                prepare_assignment_portal(args, portal_directory)
            url = assignment_portal_url(session.client('cloudformation'))
            if not url:
                raise ValueError('PORTAL_SETUP_INCOMPLETE')
            screen.step('done')
            screen.record(screen.text['notice'])
            if url:
                screen.record(f'PortalUrl: {url}')
            print(f'\n{screen.text["invite"]}\n{screen.text["share_code"]}\n{enrollment_code}', flush=True)
        else:
            screen.step('done')
            screen.record(screen.text['notice'])
            screen.record('✓  ' + screen.text['student_success'])
            screen.record(screen.text['rdp_instruction'])
            screen.record(screen.text['rdp_details'].format(ip=bastion_ip))
        return 0
    except Exception as exc:
        code = getattr(exc, 'response', {}).get('Error', {}).get('Code', type(exc).__name__)
        if type(exc) is ValueError and re.fullmatch('[A-Za-z0-9_.+%~: -]{1,220}', str(exc)):
            code = str(exc)
        guidance = 'reset_error' if args.role == 'reset-rdp' else 'input_error'
        if code == 'PORTAL_SETUP_INCOMPLETE':
            guidance = 'portal_incomplete'
        if code in ('INVITATION_FORMAT', 'INVITATION_ACCOUNT_OR_SCOPE', 'INVITATION_REJECTED'):
            guidance = 'invitation_error'
        print(f'\nError: [{code}]\n{screen.text[guidance]}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
