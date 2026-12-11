"""C12 component diagrams for the network, Nginx and PostgreSQL controls."""
from functools import partial

from build_chapter01 import AMBER, BLUE, GREEN
from chapter11_figures import DB, LANGUAGES, WEB, Diagram

Figure = partial(Diagram, chapter=12)
BASTION = ('踏み台サーバー', 'Бастион', 'Bastion server')
CLIENT = ('利用者PC', 'ПК пользователя', 'Foydalanuvchi PC')
INTERNET = ('インターネット', 'Интернет', 'Internet')
PUBLIC = ('公開サブネット 10.20.1.0/24', 'Публичная подсеть 10.20.1.0/24', 'Public Subnet 10.20.1.0/24')
PRIVATE = ('非公開サブネット 10.20.2.0/24', 'Приватная подсеть 10.20.2.0/24', 'Private Subnet 10.20.2.0/24')
PURPLE = '#69429b'
RED = '#a52d3a'


def callout(s, x, y, w, h, anchor, *lines, color=PURPLE):
    s.arrow(anchor, color, dashed=True)
    s.rect(x, y, w, h, '#fff9e9', color, radius=26)
    for i, line in enumerate(lines):
        s.label(x+w/2, y+12+i*37, line, width=w-30, size=27, color=color, center=True)


def groups(lang):
    s = Figure(2, 'security-groups', ('例：SGでPostgreSQLへの通信を絞る',
        'Пример: доступ к PostgreSQL через SG', 'Misol: SG PostgreSQL ga ulanishni cheklaydi'), 650, lang)
    s.frame(24, 84, 1232, 542, 'AWS VPC')
    s.frame(49, 248, 468, 286, PUBLIC)
    s.frame(759, 248, 470, 286, PRIVATE, GREEN)
    for x, sg, role, ip in (
        (71, 'SG-Web', WEB, '10.20.1.20'),
        (781, 'SG-DB', DB, '10.20.2.20'),
    ):
        s.rect(x, 309, 424, 201, '#f6f0fc', PURPLE)
        s.label(x+212, 319, sg, width=398, size=29, color=PURPLE, center=True)
        s.component(x+21, 362, 382, 128, 'EC2', role, ip)
    s.flow([(474, 417), (802, 417)], GREEN)
    s.label(640, 371, 'PostgreSQL / TCP 5432', width=250, size=27, color=GREEN, center=True)
    callout(s, 63, 139, 480, 92, [(290, 231), (290, 309)],
        ('SG-Web の送信ルール', 'Исходящее правило SG-Web', 'SG-Web chiqish qoidasi'),
        ('宛先を SG-DB、TCP 5432 に絞る', 'Только к SG-DB по TCP 5432', 'Faqat SG-DB ga TCP 5432'))
    callout(s, 736, 139, 480, 92, [(991, 231), (991, 309)],
        ('SG-DB の受信ルール', 'Входящее правило SG-DB', 'SG-DB kirish qoidasi'),
        ('接続元を SG-Web、TCP 5432 に絞る', 'Только от SG-Web по TCP 5432', 'Faqat SG-Web dan TCP 5432'))
    s.label(640, 564, ('紫の枠はSG。吹き出しの矢印はルールの適用先を示す。',
        'Фиолетовые рамки — SG. Выноски указывают, где действуют правила.',
        'Binafsha ramkalar — SG. Izoh strelkalari qoida joyini ko‘rsatadi.'),
        width=1168, size=27, center=True)
    s.save_edition()


def subnets(lang):
    s = Figure(3, 'subnet-routes', ('AWS VPC内で公開側と非公開側を分ける',
        'Публичная и приватная подсети в AWS VPC', 'AWS VPC ichida Public va Private Subnet'), 850, lang)
    s.label(35, 104, INTERNET, width=235, size=28, color=BLUE)
    s.component(35, 153, 236, 73, CLIENT)
    s.frame(328, 86, 928, 734, 'AWS VPC · 10.20.0.0/16')
    s.component(302, 163, 248, 64, 'Internet Gateway', color=AMBER)
    s.frame(595, 141, 630, 305, PUBLIC)
    s.component(800, 202, 397, 99, 'EC2', WEB)
    s.component(800, 323, 397, 99, 'EC2', BASTION)
    s.flow([(271, 192), (302, 192)])
    s.flow([(550, 181), (651, 181), (651, 253), (800, 253)])
    s.flow([(550, 210), (631, 210), (631, 374), (800, 374)], GREEN)
    s.label(724, 214, 'HTTP / TCP 80', width=155, size=24, color=BLUE, center=True)
    s.label(724, 335, 'RDP / TCP 3389', width=155, size=24, color=GREEN, center=True)
    s.frame(355, 572, 870, 205, PRIVATE, GREEN)
    for x, role in (
        (377, ('DNSサーバー', 'DNS-сервер', 'DNS server')),
        (650, DB),
        (923, ('配布サーバー', 'Сервер пакетов', 'Paket serveri')),
    ):
        s.component(x, 637, 279, 103, 'EC2', role, color=GREEN)
    callout(s, 363, 299, 222, 117, [(475, 299), (475, 227)],
        ('公開側の経路', 'Путь наружу', 'Public route'),
        '0.0.0.0/0 → IGW')
    callout(s, 368, 453, 345, 92, [(515, 545), (515, 572)],
        ('非公開側の経路', 'Приватная подсеть', 'Private Subnet route'),
        ('IGWへの直接経路なし', 'Нет прямого пути к IGW', 'IGW ga bevosita route yo‘q'))
    s.flow([(1170, 301), (1170, 310), (1212, 310), (1212, 511), (789, 511), (789, 637)], GREEN)
    s.label(969, 473, 'PostgreSQL / TCP 5432', width=350, size=26, color=GREEN, center=True)
    s.save_edition()


def nginx(lang):
    s = Figure(4, 'nginx-entry', ('Nginxが公開・管理のリクエストを判定する',
        'Как Nginx проверяет публичные и административные запросы',
        'Nginx ochiq va boshqaruv so‘rovlarini tekshiradi'), 883, lang)
    s.label(25, 111, INTERNET, width=213, size=28, color=BLUE)
    s.component(25, 286, 212, 125, CLIENT, ('ブラウザ', 'Браузер', 'Brauzer'))
    s.frame(320, 98, 934, 758, 'AWS VPC')
    s.frame(394, 152, 839, 668, PUBLIC)
    s.component(277, 282, 137, 133, 'Internet', 'Gateway', color=AMBER)
    s.frame(611, 206, 596, 565, ('EC2  Webサーバー', 'EC2  Веб-сервер', 'EC2  Web server'))
    s.component(633, 269, 265, 173, ('公開用 Nginx', 'Публичный вход Nginx', 'Nginx ochiq kirishi'),
                'TCP 80', '/', '/admin/')
    s.component(633, 602, 265, 151, ('管理用 Nginx', 'Вход Nginx в админку', 'Nginx boshqaruv'),
                '10.20.1.20:8080', '/admin/', color=GREEN)
    s.component(962, 269, 223, 484, 'Gunicorn', 'Django', '127.0.0.1:8000', color=GREEN)
    s.component(414, 616, 174, 125, 'EC2', ('踏み台', 'Бастион', 'Bastion'), '10.20.1.10', color=GREEN)
    s.flow([(237, 315), (277, 315)])
    s.flow([(414, 315), (633, 315)])
    s.label(517, 282, 'HTTP 80  /', width=171, size=25, color=BLUE, center=True)
    s.flow([(237, 361), (277, 361)], RED)
    s.flow([(414, 361), (633, 361)], RED)
    s.label(517, 327, 'HTTP 80  /admin/', width=199, size=24, color=RED, center=True)
    s.flow([(633, 405), (414, 405)], RED)
    s.flow([(277, 405), (237, 405)], RED)
    s.label(517, 408, '404 Not Found', width=192, size=25, color=RED, center=True)
    s.flow([(898, 315), (962, 315)])
    s.label(1074, 432, 'X-JDU-Entry: public', width=209, size=24, color=BLUE, center=True)
    callout(s, 633, 464, 265, 111, [(765, 464), (765, 442)],
        ('/admin/ を遮断', 'Блокирует /admin/', '/admin/ ni to‘sadi'),
        ('Nginx が 404 を返す', 'Nginx возвращает 404', 'Nginx 404 qaytaradi'), color=RED)
    s.flow([(588, 680), (633, 680)], GREEN)
    s.label(511, 576, 'HTTP 8080  /admin/', width=202, size=24, color=GREEN, center=True)
    s.flow([(898, 680), (962, 680)], GREEN)
    s.label(1074, 621, 'X-JDU-Entry: admin', width=209, size=24, color=GREEN, center=True)
    s.save_edition()





def postgres(lang):
    s = Figure(5, 'postgresql', ('PostgreSQLの接続認証とSQL権限',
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
    callout(s, 350, 444, 407, 122, [(553, 444), (553, 396)],
            ('接続ルール', 'Правило подключения', 'Ulanish qoidasi'),
            ('条件外の接続を拒否', 'Прочие подключения отклоняются', 'Boshqa ulanishlar rad etiladi'),
            ('例：別のDB名を指定', 'Например: указана другая БД', 'Masalan: boshqa DB nomi'), color=AMBER)
    callout(s, 833, 444, 399, 122, [(1032, 444), (1032, 396)],
            ('SQL実行ルール', 'Правило выполнения SQL', 'SQL bajarish qoidasi'),
            ('未許可のSQLを拒否', 'Неразрешённый SQL отклоняется', 'Ruxsatsiz SQL rad etiladi'),
            'TRUNCATE catalog_item', color=AMBER)
    s.save_edition()


def chapter12_details():
    for lang in LANGUAGES:
        for draw in (groups, subnets, nginx, postgres):
            draw(lang)
