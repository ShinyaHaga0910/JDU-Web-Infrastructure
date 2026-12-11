"""C11 component diagrams with the same topology in all three editions."""
from PIL import ImageFont

from build_chapter01 import AMBER, ASSETS, BLUE, GREEN, INK, SANS, Scene


LANGUAGES = ('ja', 'ru', 'uz')
WEB = ('Webサーバー', 'Веб-сервер', 'Web server')
DB = ('DBサーバー', 'Сервер БД', 'DB server')
TERMINAL = ('SSM端末', 'Терминал SSM', 'SSM terminali')
FILLS = {BLUE: '#ebf4ff', GREEN: '#eaf7f1', AMBER: '#fff5df'}


class Diagram(Scene):
    def __init__(self, number, stem, title, height, lang, *, chapter=11):
        self.lang = lang
        self.stem = f'ch{chapter:02}-fig{number:02}-{stem}'
        prefix = ('図', 'Рис. ', '')[LANGUAGES.index(lang)]
        suffix = '-rasm' if lang == 'uz' else ''
        heading = f'{prefix}{chapter}-{number}{suffix}  {self.local(title)}'
        super().__init__(1280, height, heading)
        self.label(36, 21, heading, width=1208, size=37)

    def local(self, value):
        return value[LANGUAGES.index(self.lang)] if isinstance(value, tuple) else value

    def label(self, x, y, value, *, width, size=31, color=INK, center=False):
        value = self.local(value)
        font = ImageFont.truetype(str(SANS), size)
        while font.getlength(value) > width and size > 23:
            size -= 1
            font = ImageFont.truetype(str(SANS), size)
        if font.getlength(value) > width:
            raise ValueError(f'{self.stem}-{self.lang}: label wider than {width}: {value}')
        self.text(x, y, value, size, color, center)

    def frame(self, x, y, w, h, title, color=BLUE):
        self.rect(x, y, w, h, FILLS[color], color)
        self.label(x+18, y+12, title, width=w-36, color=color, size=30)

    def component(self, x, y, w, h, title, *details, color=BLUE):
        self.rect(x, y, w, h, '#ffffff', color, radius=11)
        self.label(x+w/2, y+11, title, width=w-22, color=color, center=True)
        for i, detail in enumerate(details):
            detail_y = y+52+i*35
            if detail_y + 32 > y+h:
                raise ValueError(f'{self.stem}: insufficient height for {detail!r}')
            self.label(x+w/2, detail_y, detail, width=w-22, size=28, center=True)

    def flow(self, points, color=BLUE):
        self.arrow(points, color, width=5)

    def save_edition(self):
        if self.lang == 'ja':
            self.save(self.stem)
        else:
            (ASSETS / f'{self.stem}-{self.lang}.svg').write_text(
                '\n'.join(self.svg + ['</svg>']), encoding='utf-8')


def placement(lang):
    s = Diagram(1, 'placement', ('設定とデータの置き場所', 'Где находятся файлы и данные', 'Fayllar va ma’lumotlar qayerda turadi'), 548, lang)
    s.frame(24, 82, 714, 442, WEB)
    s.frame(934, 82, 322, 442, DB, GREEN)
    s.component(48, 144, 440, 94, ('提供コード', 'Код приложения', 'Ilova kodi'), '/opt/jdu-catalog/app')
    s.component(48, 260, 440, 94, ('Pythonと依存パッケージ', 'Python и пакеты', 'Python va paketlar'), '/opt/jdu-catalog/venv')
    s.component(48, 376, 440, 94, ('DBの接続設定', 'Настройки подключения', 'DB ga ulanish sozlamalari'), '/etc/jdu-catalog/app.env')
    s.component(535, 258, 179, 102, ('アプリ', 'Приложение', 'Ilova'), 'Django')
    for y, end in ((190, 275), (305, 305), (422, 343)):
        s.flow([(488, y), (511, y), (511, end), (535, end)])
    s.component(954, 246, 282, 126, 'PostgreSQL', ('備品データ', 'Инвентарь', 'Jihoz yozuvlari'),
                ('管理者の情報', 'Администраторы', 'Administratorlar'), color=GREEN)
    s.flow([(714, 310), (954, 310)], GREEN)
    s.label(828, 268, 'TCP 5432', width=175, size=27, color=GREEN, center=True)
    s.save_edition()


def python_environment(lang):
    s = Diagram(2, 'python-environment', ('Pythonパッケージが入る場所', 'Куда устанавливаются пакеты Python', 'Python paketlari qayerga o‘rnatiladi'), 554, lang)
    s.frame(24, 82, 318, 431, ('内部配布サーバー', 'Сервер пакетов', 'Ichki paket serveri'), GREEN)
    s.component(45, 189, 276, 140, ('配布済みのパッケージ', 'Пакеты', 'Tayyor paketlar'), 'wheel (.whl)', color=GREEN)
    s.frame(487, 82, 769, 431, WEB)
    s.component(505, 150, 711, 104, TERMINAL, 'ssm-user / sudo')
    s.component(516, 311, 224, 136, ('展開済みファイル', 'Готовые файлы', 'Yoyilgan fayllar'), 'wheels/', 'requirements.lock')
    s.component(810, 282, 407, 188, 'venv', '/opt/jdu-catalog/venv', 'Django · Gunicorn · psycopg')
    s.flow([(321, 259), (402, 259), (402, 376), (516, 376)], GREEN)
    s.flow([(740, 378), (810, 378)])
    s.label(772, 334, 'pip', width=65, size=27, center=True)
    s.flow([(1013, 254), (1013, 282)], AMBER)
    s.save_edition()


def os_users(lang):
    s = Diagram(3, 'os-users', ('ファイルを管理する人と、アプリを動かすユーザー', 'Кто управляет файлами, а кто запускает приложение', 'Fayllarni kim boshqaradi va ilova kim nomidan ishlaydi'), 627, lang)
    s.frame(24, 83, 1232, 522, WEB)
    s.component(80, 156, 500, 112, 'root', ('端末から配置・設定（sudo）', 'Развёртывание из терминала (sudo)', 'Terminaldan joylashtirish (sudo)'), color=AMBER)
    s.component(700, 156, 500, 112, 'catalog', ('アプリのOSユーザー', 'Пользователь ОС для приложения', 'Ilovaning OS foydalanuvchisi'))
    s.component(80, 410, 546, 151, ('コードとvenv', 'Код и venv', 'Kod va venv'), '/opt/jdu-catalog/app', '/opt/jdu-catalog/venv', color=AMBER)
    s.component(675, 410, 525, 151, ('配信用のCSSなど', 'CSS и другие статические файлы', 'CSS va boshqa statik fayllar'), '/var/lib/jdu-catalog/static')
    s.flow([(330, 268), (330, 410)], AMBER)
    s.label(213, 327, ('管理・更新', 'Управление', 'Boshqarish'), width=180, color=AMBER, center=True)
    s.flow([(804, 268), (804, 358), (496, 358), (496, 410)])
    s.label(660, 313, ('読み取り・実行', 'Чтение и запуск', 'O‘qish va bajarish'), width=288, center=True)
    s.flow([(1075, 268), (1075, 410)])
    s.label(1152, 325, ('書き込み', 'Запись', 'Yozish'), width=153, center=True)
    s.save_edition()


def database_connection(lang):
    s = Diagram(4, 'database-connection', ('接続設定がWebからDBにつながるまで', 'Как настройки Web приводят к подключению к БД', 'Web sozlamalari orqali DB ga ulanish'), 674, lang)
    s.frame(24, 81, 729, 567, WEB)
    s.component(54, 145, 670, 147, '/etc/jdu-catalog/app.env', 'root:root · 0600', 'DB_HOST · DB_PORT · DB_NAME · DB_USER · DB_PASSWORD', color=AMBER)
    s.component(54, 348, 670, 96, 'systemd', 'EnvironmentFile')
    s.component(54, 532, 670, 91, ('アプリのプロセス', 'Процесс приложения', 'Ilova jarayoni'), 'Gunicorn / Django · catalog')
    s.flow([(389, 292), (389, 348)], AMBER)
    s.flow([(389, 444), (389, 532)])
    s.label(411, 472, ('環境変数を渡す', 'Передаёт переменные среды', 'Muhit qiymatlarini uzatadi'), width=305, size=27)
    s.frame(943, 81, 313, 567, DB, GREEN)
    s.component(961, 396, 277, 226, 'PostgreSQL', 'db.lab.test:5432', '10.20.2.20', ('DB名を選ぶ', 'Выбор БД', 'DB nomini tanlash'), ('ロールで認証', 'Вход под ролью', 'Rol bilan autentifikatsiya'), color=GREEN)
    s.flow([(724, 573), (961, 573)], GREEN)
    s.label(846, 530, 'TCP 5432', width=180, size=27, color=GREEN, center=True)
    s.save_edition()


def database_initialization(lang):
    s = Diagram(5, 'database-initialization', ('初期準備のコマンドとDBにできるもの', 'Что команды подготовки создают в БД', 'Tayyorlash buyruqlari DB da nima yaratadi'), 644, lang)
    s.frame(24, 83, 473, 538, WEB)
    s.frame(747, 83, 509, 538, DB, GREEN)
    s.label(47, 146, TERMINAL, width=420, size=29, color=BLUE)
    s.label(47, 184, 'manage_secure.py --phase setup', width=410, size=27)
    s.label(772, 146, 'PostgreSQL / jdu_catalog_practice', width=458, size=29, color=GREEN)
    s.label(772, 184, 'TCP 5432 · catalog_practice_setup', width=458, size=27)
    for y, command, outcome in (
        (236, 'migrate', ('アプリが使う表', 'Таблицы приложения', 'Ilova jadvallari')),
        (353, 'seed_catalog', ('見本の備品データ', 'Примеры записей инвентаря', 'Jihozlar bo‘yicha namuna yozuvlari')),
        (470, 'create_lab_admin', ('管理者のログイン情報', 'Учётная запись администратора', 'Administrator hisobi')),
    ):
        s.component(49, y, 422, 89, command)
        s.component(772, y, 459, 89, outcome, color=GREEN)
        s.flow([(471, y+44), (772, y+44)], GREEN)
    s.save_edition()


def roles(lang):
    s = Diagram(6, 'database-roles', ('同じDBに構築用・通常用のロールで接続する', 'Две роли подключаются к одной и той же БД', 'Bitta DB ga ikki xil rol bilan ulanish'), 596, lang)
    s.frame(24, 83, 535, 492, WEB)
    s.frame(767, 83, 489, 492, DB, GREEN)
    s.label(791, 146, 'PostgreSQL / jdu_catalog_practice', width=441, size=28, color=GREEN)
    s.component(48, 192, 487, 134, ('初期準備のプロセス', 'Процесс подготовки', 'Tayyorlash jarayoni'), 'setup.env', 'catalog_practice_setup', color=AMBER)
    s.component(791, 192, 440, 134, ('構築用ロール', 'Роль настройки', 'Sozlash roli'), ('表を作る', 'Создаёт таблицы', 'Jadvallarni yaratadi'), color=AMBER)
    s.component(48, 385, 487, 134, ('通常のアプリ', 'Работающее приложение', 'Ishlayotgan ilova'), 'app.env', 'catalog_practice_app')
    s.component(791, 385, 440, 134, ('通常用ロール', 'Рабочая роль', 'Odatiy ish roli'), 'catalog_item', 'SELECT · INSERT · UPDATE', color=GREEN)
    for y, color in ((256, AMBER), (451, GREEN)):
        s.flow([(535, y), (791, y)], color)
        s.label(650, y-42, 'TCP 5432', width=160, size=27, color=color, center=True)
    s.save_edition()


def systemd_service(lang):
    s = Diagram(7, 'systemd-service', ('systemdの起動設定が指すもの', 'На что указывают настройки запуска systemd', 'systemd ishga tushirish sozlamalari nimani ko‘rsatadi'), 648, lang)
    s.frame(24, 83, 1232, 540, WEB)
    s.component(58, 150, 690, 143, 'jdu-catalog.service', 'User=catalog    ·    WorkingDirectory=/opt/jdu-catalog/app', 'EnvironmentFile=/etc/jdu-catalog/app.env', color=AMBER)
    s.component(58, 373, 690, 153, 'systemd', 'systemctl daemon-reload', 'systemctl enable --now jdu-catalog')
    s.component(865, 373, 355, 153, 'Gunicorn / Django', 'OS: catalog', '127.0.0.1:8000')
    s.flow([(404, 293), (404, 373)], AMBER)
    s.flow([(748, 453), (865, 453)])
    s.label(805, 406, 'ExecStart', width=111, size=27, center=True)
    s.label(1040, 549, ('起動元はvenv内のGunicorn', 'Gunicorn запускается из venv', 'Gunicorn venv’dan ishga tushadi'), width=360, size=26, center=True)
    s.save_edition()


def nginx_routes(lang):
    s = Diagram(8, 'nginx-routes', ('Nginxが受け取る入口と振り分け先', 'Откуда Nginx принимает запросы и куда их направляет', 'Nginx so‘rovlarni qayerdan oladi va qayerga uzatadi'), 620, lang)
    s.frame(488, 83, 768, 514, WEB)
    s.component(24, 181, 280, 97, ('利用者のブラウザ', 'Браузер пользователя', 'Foydalanuvchi brauzeri'), 'HTTP 80')
    s.component(24, 348, 280, 124, ('踏み台のブラウザ', 'Браузер на бастионе', 'Bastion brauzeri'), 'HTTP 8080', 'admin.lab.test')
    s.component(517, 176, 242, 296, 'Nginx', '80 /', '8080 /admin/', '/static/')
    s.component(887, 176, 343, 117, 'Gunicorn / Django', '127.0.0.1:8000')
    s.component(887, 355, 343, 117, ('配信用ファイル（CSS等）', 'Статические файлы (CSS)', 'Statik fayllar (CSS)'), '/var/lib/jdu-catalog/static', color=GREEN)
    s.flow([(304, 224), (517, 224)])
    s.flow([(304, 409), (517, 409)])
    s.flow([(759, 235), (887, 235)])
    s.flow([(759, 414), (887, 414)], GREEN)
    s.label(822, 194, 'HTTP', width=107, size=27, center=True)
    s.label(750, 511, 'sites-enabled/jdu-catalog  →  systemctl reload nginx', width=712, size=29, center=True)
    s.save_edition()


def profiles(lang):
    s = Diagram(9, 'profiles', ('同じアプリで接続先を切り替える', 'То же приложение переключается на другую БД', 'Bitta ilova boshqa DB ga o‘tadi'), 698, lang)
    s.frame(24, 83, 1232, 382, WEB)
    s.component(340, 135, 600, 101, ('次にアプリが読む設定は1つ', 'При запуске используется один файл', 'Ilova ishga tushganda bitta fayl o‘qiladi'), '/etc/jdu-catalog/app.env', color=AMBER)
    s.label(640, 260, ('選んだ設定をコピー', 'Копируется выбранный профиль', 'Tanlangan profil nusxalanadi'), width=430, color=AMBER, center=True)
    for x, name, role in ((58, 'practice', 'catalog_practice_app'), (698, 'mission', 'catalog_app')):
        s.component(x, 335, 523, 121, name, f'profiles/{name}.app.env', role)
    s.flow([(320, 335), (320, 301), (480, 301), (480, 236)], AMBER)
    s.flow([(960, 335), (960, 301), (800, 301), (800, 236)], AMBER)
    s.frame(24, 510, 1232, 105, DB, GREEN)
    s.label(327, 562, 'jdu_catalog_practice', width=495, color=GREEN, center=True)
    s.label(950, 562, 'jdu_catalog', width=495, color=GREEN, center=True)
    for x in (320, 960):
        s.flow([(x, 456), (x, 552)], GREEN)
    s.label(640, 640, ('サービスを停止 → activate --profile … → 新しい設定で起動',
                        'Остановить сервис → activate --profile … → запустить с новыми настройками',
                        'Servisni to‘xtatish → activate --profile … → yangi sozlama bilan ishga tushirish'),
            width=1185, center=True, size=30)
    s.save_edition()


def chapter11():
    for lang in LANGUAGES:
        for render in (placement, python_environment, os_users, database_connection,
                       database_initialization, roles, systemd_service, nginx_routes, profiles):
            render(lang)
