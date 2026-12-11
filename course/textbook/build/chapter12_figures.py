"""Illustrate the C12 control points in all three textbook editions."""
from functools import partial

from build_chapter01 import AMBER, BLUE, GREEN
from chapter11_figures import DB, LANGUAGES, WEB, Diagram

Figure = partial(Diagram, chapter=12)
BASTION = ('踏み台サーバー', 'Бастион', 'Bastion server')
CLIENT = ('利用者PC', 'ПК пользователя', 'Foydalanuvchi PC')


def groups(lang):
    s = Figure(2, 'security-groups', ('PostgreSQLへの通信を絞る',
        'Ограничение доступа к PostgreSQL', 'PostgreSQL ga ulanishni cheklash'), 536, lang)
    s.component(24, 120, 350, 157, ('EC2：Webサーバー', 'EC2: Веб-сервер', 'EC2: Web server'),
                ('SG-Webの送信', 'Исходящее правило SG-Web', 'SG-Web chiqish qoidasi'), '→ SG-DB, TCP 5432')
    s.component(897, 120, 359, 157, ('EC2：DBサーバー', 'EC2: Сервер БД', 'EC2: DB server'),
                ('SG-DBの受信', 'Входящее правило SG-DB', 'SG-DB kirish qoidasi'), '← SG-Web, TCP 5432', color=GREEN)
    s.flow([(374, 198), (897, 198)], GREEN)
    s.label(636, 146, 'PostgreSQL / TCP 5432', width=465, center=True, color=GREEN)
    s.component(24, 316, 550, 144, BASTION,
                ('SSH（TCP 22）でDBのOSを管理', 'SSH (TCP 22) к ОС сервера БД', 'DB server OS iga SSH (TCP 22)'))
    s.component(690, 316, 566, 144, ('踏み台からは許可しない', 'С бастиона доступ закрыт', 'Bastiondan ruxsat berilmaydi'),
                ('PostgreSQL / TCP 5432', 'PostgreSQL / TCP 5432', 'PostgreSQL / TCP 5432'), color=AMBER)
    s.label(640, 484, ('SGは用途ごとに接続元とポートを組み合わせる',
            'Для каждого назначения SG проверяет источник и порт',
            'SG har bir maqsad uchun manba va portni tekshiradi'), width=1180, center=True)
    s.save_edition()


def subnets(lang):
    s = Figure(3, 'subnet-routes', ('公開側と非公開側の経路',
        'Маршруты публичной и приватной подсетей', 'Public va Private Subnet yo‘llari'), 780, lang)
    s.component(24, 84, 1232, 104, 'Internet Gateway', '0.0.0.0/0 → IGW', color=AMBER)
    s.frame(24, 245, 1232, 203, ('公開サブネット 10.20.1.0/24',
                                   'Публичная подсеть 10.20.1.0/24', 'Public Subnet 10.20.1.0/24'))
    s.component(46, 307, 554, 116, ('EC2：踏み台サーバー', 'EC2: Бастион', 'EC2: Bastion server'),
                'RDP / TCP 3389')
    s.component(679, 307, 554, 116, ('EC2：Webサーバー', 'EC2: Веб-сервер', 'EC2: Web server'), 'HTTP / TCP 80')
    s.flow([(323, 188), (323, 307)])
    s.flow([(956, 188), (956, 307)])
    s.frame(24, 505, 1232, 252, ('非公開サブネット 10.20.2.0/24',
                                   'Приватная подсеть 10.20.2.0/24', 'Private Subnet 10.20.2.0/24'), GREEN)
    for x, role, address in (
        (46, ('EC2：DNSサーバー', 'EC2: DNS-сервер', 'EC2: DNS server'), '10.20.2.10'),
        (443, ('EC2：DBサーバー', 'EC2: Сервер БД', 'EC2: DB server'), '10.20.2.20'),
        (840, ('EC2：配布サーバー', 'EC2: Сервер пакетов', 'EC2: Paket serveri'), '10.20.2.30'),
    ):
        s.component(x, 561, 394, 117, role, address, color=GREEN)
    s.label(640, 699, ('公開IPv4なし・Internet Gatewayへの直接ルートなし',
        'Без публичных IPv4 и прямого маршрута к Internet Gateway',
        'Ommaviy IPv4 va Internet Gateway ga bevosita route yo‘q'), width=1160, center=True, color=GREEN)
    s.save_edition()


def nginx(lang):
    s = Figure(4, 'nginx-entry', ('Nginxが入口を区別してアプリへ渡す',
        'Nginx различает входы при передаче запроса', 'Nginx kirishni ajratib so‘rovni uzatadi'), 640, lang)
    s.frame(317, 85, 938, 530, WEB)
    s.component(24, 183, 248, 115, CLIENT, 'HTTP / TCP 80')
    s.component(24, 403, 248, 115, BASTION, 'HTTP / TCP 8080')
    s.component(344, 152, 414, 178, ('Nginx：公開の入口', 'Nginx: публичный вход', 'Nginx: ochiq kirish'),
                'X-JDU-Entry: public', '/admin/ → HTTP 404')
    s.component(344, 372, 414, 178, ('Nginx：管理の入口', 'Nginx: вход в админку', 'Nginx: boshqaruv kirishi'),
                'X-JDU-Entry: admin', '10.20.1.10 → /admin/', color=GREEN)
    s.component(891, 184, 334, 348, 'Gunicorn / Django', '127.0.0.1:8000',
                ('管理URLの入口を確認', 'Проверка входа в админку', 'Admin kirishini tekshirish'),
                '127.0.0.1', 'X-JDU-Entry: admin', color=GREEN)
    s.flow([(272, 240), (344, 240)])
    s.flow([(272, 460), (344, 460)], GREEN)
    s.flow([(758, 240), (891, 240)])
    s.flow([(758, 460), (891, 460)], GREEN)
    s.save_edition()


def os_permissions(lang):
    s = Figure(5, 'os-permissions', ('秘密の設定を読み、アプリを別のユーザーで動かす',
        'Секретные настройки и отдельный пользователь службы', 'Maxfiy sozlama va alohida servis user'), 468, lang)
    s.frame(24, 85, 1232, 360, WEB)
    s.component(43, 170, 357, 157, '/etc/jdu-catalog/app.env', 'root:root / 0600', color=AMBER)
    s.component(466, 170, 330, 157, 'systemd', 'EnvironmentFile', color=BLUE)
    s.component(864, 170, 371, 157, 'Gunicorn / Django', 'User=catalog', color=GREEN)
    s.flow([(400, 251), (466, 251)], AMBER)
    s.flow([(796, 251), (864, 251)], GREEN)
    s.label(640, 365, ('ファイルを読むのはsystemd。アプリは環境変数を受け取る',
        'systemd читает файл, а приложение получает переменные среды',
        'systemd faylni o‘qiydi, ilova muhit o‘zgaruvchilarini oladi'), width=1160, center=True)
    s.save_edition()


def postgres(lang):
    s = Figure(6, 'postgresql', ('PostgreSQLの接続認証とSQL権限',
        'Аутентификация и права SQL в PostgreSQL', 'PostgreSQL da autentifikatsiya va SQL huquqlari'), 625, lang)
    s.component(24, 210, 254, 167, WEB, '10.20.1.20', 'catalog_app')
    s.frame(326, 85, 929, 512, DB, GREEN)
    s.component(350, 176, 407, 220, ('接続時', 'При подключении', 'Ulanish vaqtida'),
                'pg_hba.conf / SCRAM', '10.20.1.20/32', 'jdu_catalog / catalog_app', color=GREEN)
    s.component(833, 176, 399, 220, ('接続後', 'После подключения', 'Ulangandan keyin'),
                'catalog_app / GRANT', 'catalog_item', 'SELECT / INSERT', 'UPDATE / DELETE', color=BLUE)
    s.flow([(278, 293), (350, 293)])
    s.flow([(757, 293), (833, 293)], GREEN)
    s.label(307, 160, 'TCP 5432', width=135, size=26, center=True)
    s.component(350, 432, 407, 133, ('条件外の接続を拒否', 'Прочие подключения отклоняются', 'Boshqa ulanishlar rad etiladi'),
                ('例：別のDB名を指定', 'Например: указана другая БД', 'Masalan: boshqa DB nomi'), color=AMBER)
    s.component(833, 432, 399, 133, ('未許可のSQLを拒否', 'Неразрешённый SQL отклоняется', 'Ruxsatsiz SQL rad etiladi'), 'TRUNCATE catalog_item', color=AMBER)
    s.save_edition()


def retirement(lang):
    s = Figure(7, 'setup-retirement', ('構築用のログインを終了する',
        'Отключение входа роли настройки', 'Sozlash rolining login huquqini yopish'), 514, lang)
    s.component(24, 140, 348, 273, ('構築用DBロール', 'Роль настройки БД', 'DB sozlash roli'),
                'catalog_setup',
                ('DBと表の所有者', 'Владелец БД и таблиц', 'DB va jadvallar egasi'),
                ('所有者として保持', 'Сохранить владельца', 'Egalik saqlanadi'), color=BLUE)
    s.component(432, 140, 416, 273, ('運用前に行うこと', 'Перед эксплуатацией', 'Ishga tushirishdan oldin'),
                'NOLOGIN / PASSWORD NULL',
                ('既存のDB接続を終了', 'Завершить существующие сеансы', 'Mavjud DB ulanishlarini yopish'),
                ('Webの一時設定を削除', 'Удалить временные настройки', 'Web dagi vaqtinchalik faylni o‘chirish'), color=AMBER)
    s.component(908, 140, 348, 273, ('通常運用用DBロール', 'Рабочая роль БД', 'Ishchi DB roli'),
                'catalog_app',
                ('運用に必要なSQLだけ', 'Только нужные операции SQL', 'Faqat kerakli SQL amallari'), color=GREEN)
    s.flow([(372, 268), (432, 268)], AMBER)
    s.flow([(848, 268), (908, 268)], GREEN)
    s.save_edition()


def chapter12_details():
    for lang in LANGUAGES:
        for draw in (groups, subnets, nginx, os_permissions, postgres, retirement):
            draw(lang)
