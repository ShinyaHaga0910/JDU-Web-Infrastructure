"""Checks, state changes and component diagrams for the eight operations in the last practice."""
from content import T
from diagrams import INK, MUTED, RED, SCALE, TEAL

STEPS = (2, 3, 4, 5, 6, 8)
WIDTH = 1040
HEIGHT = {n: 440 for n in STEPS}
HEIGHT[5] = 640
HEIGHT[8] = 300
PANEL, FRAME = '#eff5f8', '#b4c7d2'
PUBLIC, PUBLIC_EDGE = '#edf5fc', '#86a6bf'
PRIVATE, PRIVATE_EDGE = '#fcf6ec', '#b1956c'
MINT = '#e7f4f2'
DB, WEB, BST = '10.20.2.20', '10.20.1.20', '10.20.1.10'
APP, SETUP, DATABASE = 'catalog_practice_app', 'catalog_practice_setup', 'jdu_catalog_practice'
SERVER = {
    'db': T('DBサーバー', 'Сервер БД', 'DB server'),
    'web': T('Webサーバー', 'Веб-сервер', 'Web server'),
    'bastion': T('踏み台サーバー', 'Бастион', 'Bastion server'),
}
ALT = {
    2: T('構築用ロールの新規ログインを止め、アプリ用ロールの接続を残す。',
         'Запретите новый вход роли настройки и сохраните доступ для роли приложения.',
         'Sozlash roli uchun yangi kirishni yoping, ilova roliga kirish huquqini qoldiring.'),
    3: T('Webサーバーの /etc/jdu-catalog/ で setup.env と profiles/practice.setup.env だけを削除し、profiles/practice.app.env の設定を app.env に反映する。',
         'На веб-сервере в /etc/jdu-catalog/ удалите только setup.env и profiles/practice.setup.env. Примените настройки из profiles/practice.app.env к app.env.',
         'Web serverdagi /etc/jdu-catalog/ ichidan faqat setup.env va profiles/practice.setup.env fayllarini o‘chiring. profiles/practice.app.env sozlamalarini app.env ga qo‘llang.'),
    4: T('踏み台のFirefoxからWebの80番へ接続し、公開一覧だけが開くことを確認する。',
         'Из Firefox на бастионе через порт 80 веб-сервера открывается только публичный список.',
         'Bastiondagi Firefox orqali Web serverning 80-portida faqat ochiq ro‘yxat ochiladi.'),
    5: T('DBからWebへのTCP 8080を遮断する。踏み台からWebへのTCP 8080とWebからDBへのTCP 5432は残す。',
         'Закройте TCP 8080 с БД к Web. Сохраните TCP 8080 с бастиона к Web и TCP 5432 с Web к БД.',
         'DB dan Web ga TCP 8080 ni yoping. Bastiondan Web ga TCP 8080 va Web dan DB ga TCP 5432 ni saqlang.'),
    6: T('Webサーバー内で app.env を読み書きできるのは所有者の root だけ。アプリを実行する catalog は /opt/jdu-catalog/app 内に書き込めない。',
         'На веб-сервере только владелец root может читать и изменять app.env. Пользователь приложения catalog не может записывать данные в /opt/jdu-catalog/app.',
         'Web serverda app.env faylini faqat egasi root o‘qishi va o‘zgartirishi mumkin. Ilovani ishga tushiruvchi catalog foydalanuvchisi /opt/jdu-catalog/app ichiga yoza olmaydi.'),
    8: T('SG変更後も踏み台からWebサーバーの8080番で管理画面を開き、公開・非公開の両方の備品を確認できる。',
         'После изменения SG с бастиона по порту 8080 доступна панель управления с опубликованным и скрытым оборудованием.',
         'SG o‘zgargach ham bastiondan Web serverning 8080-porti orqali boshqaruv sahifasida ochiq va yopiq jihozlarni ko‘rish mumkin.'),
}


def step_image(step, lang):
    return [f'![{ALT[step][lang]}](../../assets/{lang}/p5-step-{step}.png)', '']


def draw(s, n):
    """All coordinates are in the shared logical SVG/PNG coordinate system."""
    lang = s.lang

    def t(ja, ru, uz):
        return T(ja, ru, uz)[lang]

    def text(x, y, value, width, size=22, color=INK, center=True):
        while size > 16 and s.draw.textlength(value, font=s.font(size)) / SCALE > width:
            size -= 1
        s.text(x, y, value, size, color, center, width)

    def header(title):
        text(28, 15, f'P5.{n}  {title}', 984, 25, INK, False)

    def server(role):
        return SERVER[role][lang] + '   ' + dict(db=DB, web=WEB, bastion=BST)[role]

    def panel(x, y, w, h, title, color=FRAME, fill=PANEL):
        s.rect(x, y, w, h, fill, color, 2)
        text(x+w/2, y+9, title, w-22, 21, INK)

    def cell(x, y, w, h, lines, color=TEAL, fill='white'):
        s.rect(x, y, w, h, fill, color, 2)
        gap = 34
        for i, line in enumerate(lines):
            cy = y + (h - gap*(len(lines)-1))/2 - 14 + gap*i
            text(x+w/2, cy, line, w-22, 22 if i == 0 else 20, RED if color == RED and i == 0 else INK)

    def link(start, end, y, label, blocked=False):
        """A solid arrow is retained. A dashed arrow and cross mark a blocked operation."""
        color = RED if blocked else TEAL
        mid = (start+end)/2
        if blocked:
            sign = 1 if end > start else -1
            for i in range(0, abs(end-start)-16, 18):
                s.rect(start+sign*i-(11 if sign < 0 else 0), y-1, 11, 2, color, color)
            s.path([(end-sign*16,y),(end,y)], color=color)
            s.rect(mid-16, y-16, 32, 32, 'white', RED, 2, ellipse=True)
            for a in (-1, 1):
                s.parts.append(f'<line x1="{mid-8}" y1="{y-a*8}" x2="{mid+8}" y2="{y+a*8}" stroke="{RED}" stroke-width="4"/>')
                s.draw.line(((mid-8)*SCALE,(y-a*8)*SCALE,(mid+8)*SCALE,(y+a*8)*SCALE),fill=RED,width=4*SCALE)
        else:
            s.path([(start,y),(end,y)], color=color)
        text(mid, y-48 if blocked else y-37, label, abs(end-start)-52, 20, color)

    def lanes(left, right, rows):
        panel(16, 64, 390, 347, left)
        panel(634, 64, 390, 347, right)
        for i, (source, label, dest, stop) in enumerate(rows):
            y = 128+i*143
            cell(33, y, 356, 113, source)
            cell(651, y, 356, 113, dest, RED if stop else TEAL, 'white' if stop else MINT)
            link(389, 651, y+63, label, stop and n == 2)

    def web_frame():
        s.rect(8, 5, 1024, 430, 'white', PUBLIC_EDGE, 3)
        s.rect(11, 8, 1018, 54, PUBLIC, PUBLIC)
        header(server('web') + '    /    jdu-web-infrastructure-student-xxxxx-web')

    if n == 2:
        header(server('db') + '    /    PostgreSQL    /    ' + t('新規ログイン', 'Новые подключения', 'Yangi ulanishlar'))
        lanes(t('DBロール', 'Роли БД', 'DB rollari'), DATABASE, [
            ([SETUP, '04_disable_setup.sql'], 'NOLOGIN',
             ['Cannot login', t('テーブルの所有者のまま', 'Остаётся владельцем таблицы', 'Jadval egasi bo‘lib qoladi')], True),
            ([APP, t('通常運用', 'Работа приложения', 'Odatiy ish')], 'LOGIN',
             [t('アプリから接続できる', 'Приложение подключается', 'Ilova ulana oladi'), 'catalog_item'], False),
        ])
    elif n == 3:
        web_frame()
        panel(30, 79, 414, 328, '/etc/jdu-catalog/')
        panel(643, 79, 367, 328, t('作業後の状態', 'После настройки', 'Ish yakunida'))

        def file_row(y, name, color):
            s.rect(46, y, 382, 54, 'white', color, 2)
            s.rect(62, y+11, 23, 32, 'white', color, 2)
            for dy in (20, 26, 32):
                s.rect(67, y+dy, 13, 1, color, color)
            text(100, y+12, name, 316, 22, color, False)

        file_row(134, 'setup.env', RED)
        file_row(197, 'profiles/practice.setup.env', RED)
        s.rect(428, 160, 36, 2, RED, RED)
        s.rect(428, 223, 36, 2, RED, RED)
        s.rect(462, 160, 2, 65, RED, RED)
        s.path([(463, 192), (660, 192)], color=RED)
        text(557, 151, '2.   rm', 172, 21, RED)
        s.rect(660, 134, 333, 117, 'white', RED, 2)
        # The bin represents removal by rm, not a destination directory.
        s.rect(681, 174, 39, 50, 'white', RED, 3)
        for x in (692, 701, 710):
            s.rect(x, 182, 2, 33, RED, RED)
        s.rect(692, 158, 18, 10, 'white', RED, 3)
        s.rect(675, 166, 51, 4, RED, RED)
        text(857, 159, t('初期設定用', 'Для настройки', 'Sozlash uchun'), 240, 20)
        text(857, 194, t('2ファイルを削除', 'Оба файла удалены', '2 ta fayl o‘chirildi'), 240, 22, RED)
        text(237, 270, t('通常用の設定は残す', 'Сохраните рабочий профиль', 'Ishchi profilni saqlang'), 365, 20, TEAL)
        file_row(313, 'profiles/practice.app.env', TEAL)
        link(428, 660, 340, '5.   activate')
        cell(660, 277, 333, 111, ['app.env', 'jdu-catalog   ·   active'], TEAL, MINT)
    elif n == 4:
        header('Firefox    /    http://web.lab.test/    /    HTTP  ·  TCP 80')
        lanes(server('bastion'), server('web') + '  ·  Nginx', [
            (['/', t('公開ページ', 'Открытая страница', 'Ochiq sahifa')], 'GET  /',
             [t('公開備品の一覧', 'Публичный список', 'Ochiq jihozlar ro‘yxati'), 'Practice keyboard'], False),
            (['/admin/', '/app.env', '/static/app.env'], 'HTTP GET',
             ['/admin/    404 Not Found', t('設定ファイルも表示されない', 'Файлы настроек не видны', 'Sozlama fayllari ko‘rinmaydi')], True),
        ])
    elif n == 5:
        header('AWS  /  VPC  10.20.0.0/16    ·    ' + t('新しい接続の向きとSGのルール',
               'Направления новых подключений и правила SG', 'Yangi ulanishlar yo‘nalishi va SG qoidalari'))
        panel(16, 88, 498, 466, t('公開サブネット', 'Публичная подсеть', 'Ochiq subnet') + '    10.20.1.0/24', PUBLIC_EDGE, PUBLIC)
        panel(526, 88, 498, 466, t('非公開サブネット', 'Приватная подсеть', 'Yopiq subnet') + '    10.20.2.0/24', PRIVATE_EDGE, PRIVATE)
        keep = t('残す', 'Оставить', 'Saqlash')
        remove = t('該当する1行を削除', 'Удалить одну строку', 'Bitta qatorni o‘chirish')
        s.rect(40, 135, 334, 112, MINT, TEAL, 3)
        text(207, 140, 'BastionSg', 308, 21, TEAL)
        cell(53, 170, 308, 66, [server('bastion'), 'Firefox'], FRAME)
        s.path([(104,247),(104,314)], color=TEAL)
        text(126, 251, 'HTTP   TCP 8080', 240, 20, TEAL, False)
        text(126, 279, keep + '   /admin/', 242, 19, TEAL, False)
        cell(563, 158, 425, 123, ['JDU-P5-exercise',
              t('DBからWebへの8080番を遮断', 'Закрыть TCP 8080 с БД к Web', 'DB dan Web ga TCP 8080 ni yoping'),
              t('手順3で受信、手順5で送信を削除', 'Шаг 3 — вход, шаг 5 — выход', '3-qadamda kirish, 5-qadamda chiqish')], RED, 'white')
        for x, role, sg, rule in [(40,'web','WebSg','3. Inbound rules'), (666,'db','DbSg','5. Outbound rules')]:
            s.rect(x, 314, 334, 222, MINT, TEAL, 3)
            text(x+167, 321, sg, 308, 22, TEAL)
            cell(x+13, 356, 308, 82, [server(role), 'Nginx  /  Django' if role == 'web' else 'PostgreSQL'], FRAME)
            cell(x+13, 450, 308, 73, [rule, remove], RED, 'white')
        # Leave the port labels unobscured across the subnet boundary.
        s.rect(376, 356, 288, 188, 'white', 'white')
        link(374,666,404,'SQL   TCP 5432')
        text(520,412,keep,220,19,TEAL)
        link(666,374,493,'HTTP   TCP 8080',True)
        text(520,515,t('遮断', 'Закрыть', 'Bloklash'),232,19,RED)
        text(520,574,t('DBからWebの8080番を確認', 'Проверка с сервера БД на порт 8080 веб-сервера',
                       'DB serverdan Web serverning 8080-portiga ulanishni tekshirish'),960,19)
        text(520,605,'2.   HTTP 403 Forbidden      →      4.   curl: (28)  timeout',960,21,INK)
    elif n == 6:
        web_frame()
        panel(30, 79, 285, 329, t('OSユーザー', 'Пользователи ОС', 'OS foydalanuvchilari'))
        panel(605, 79, 405, 329, t('ファイルとディレクトリ', 'Файл и каталог', 'Fayl va katalog'))

        def account(y, name, role):
            s.rect(46, y, 253, 112, 'white', FRAME, 2)
            s.rect(72, y+32, 21, 21, TEAL, TEAL, ellipse=True)
            s.rect(62, y+58, 41, 22, TEAL, TEAL, ellipse=True)
            text(197, y+20, name, 173, 26)
            text(197, y+62, role, 183, 19)

        account(129, 'root', t('ファイル所有者', 'Владелец файла', 'Fayl egasi'))
        account(270, 'catalog', t('アプリ実行用', 'Запуск приложения', 'Ilovani ishga tushiradi'))

        # File on the first row, application directory on the second.
        s.rect(621, 129, 373, 112, MINT, TEAL, 2)
        s.rect(641, 161, 36, 48, 'white', TEAL, 2)
        for y in (174, 184, 194):
            s.rect(648, y, 22, 2, TEAL, TEAL)
        text(835, 149, '/etc/jdu-catalog/app.env', 289, 22)
        text(835, 191, '-rw-------   (600)   root root', 294, 19)
        link(299, 621, 190, t('読み書き可', 'Чтение и запись', 'O‘qish va yozish'))
        text(460, 201, t('所有者だけ', 'Только владелец', 'Faqat egasi'), 256, 19, TEAL)

        s.rect(621, 270, 373, 112, 'white', FRAME, 2)
        s.rect(637, 305, 22, 18, PUBLIC, INK, 2)
        s.rect(637, 313, 45, 34, PUBLIC, INK, 2)
        text(835, 289, '/opt/jdu-catalog/app', 289, 22)
        text(835, 331, t('find の出力は空', 'Команда find ничего не выводит', 'find hech narsa chiqarmaydi'), 294, 19)
        link(299, 621, 334, t('書き込み不可', 'Запись запрещена', 'Yozish mumkin emas'), True)
    elif n == 8:
        header(t('SG変更後も残す管理用の接続', 'Доступ к панели управления после изменения SG',
                 'SG o‘zgargandan keyin boshqaruv sahifasiga ulanish'))
        panel(16, 68, 390, 210, server('bastion'))
        panel(634, 68, 390, 210, server('web'))
        cell(33, 122, 356, 136, ['Firefox', 'admin.lab.test:8080/admin/', 'practice_admin'])
        cell(651, 122, 356, 136, [t('備品一覧', 'Список оборудования', 'Jihozlar ro‘yxati'),
                                 'Practice keyboard', 'Practice mouse'], TEAL, MINT)
        link(389, 651, 186, 'HTTP  ·  TCP 8080')
        text(520, 201, t('許可', 'Разрешено', 'Ruxsat berilgan'), 208, 20, TEAL)


SG_HEIGHT = 316
SG_STAGES = {
    3: T('WebSgでDBからのTCP 8080の受信許可を削除する。DbSgの送信許可は残る。',
         'Удалите в WebSg разрешение на вход с сервера БД по TCP 8080. Выход через DbSg пока разрешён.',
         'WebSg da DB serverdan TCP 8080 orqali kirish ruxsatini o‘chiring. DbSg da chiqishga hali ruxsat bor.'),
    4: T('DBのcurlによる接続はDbSgを通過し、WebSgで止まる。Nginxに届かずタイムアウトする。',
         'Соединение curl с сервера БД проходит через DbSg, но WebSg блокирует его до Nginx. Время ожидания истекает.',
         'DB serverdan curl orqali ulanish DbSg dan o‘tadi. WebSg uni bloklaydi va Nginx ga yetmasdan kutish vaqti tugaydi.'),
    5: T('DbSgでWebへのTCP 8080の送信許可も削除する。新しい接続はDB側で止まる。',
         'В DbSg удалите разрешение на выход к веб-серверу по TCP 8080. Новые подключения блокируются на стороне БД.',
         'DbSg da Web serverga TCP 8080 orqali chiqish ruxsatini ham o‘chiring. Yangi ulanish DB server tomonida bloklanadi.'),
}


def sg_stem(stage):
    return 'p5-step-5-sg-5-outbound' if stage == 5 else f'p5-step-5-sg-{stage}'


def sg_image(stage, lang):
    return [f'![{SG_STAGES[stage][lang]}](../../assets/{lang}/{sg_stem(stage)}.png)', '']


def draw_sg_stage(s, stage):
    '''Keep Web on the left and DB on the right, as in the P5.5 overview.'''
    def t(ja, ru, uz):
        return T(ja, ru, uz)[s.lang]

    def label(x, y, value, width, size=21, color=INK):
        while size > 16 and s.draw.textlength(value, font=s.font(size)) > width*SCALE:
            size -= 1
        s.text(x, y, value, size, color, True, width)

    title = {
        3: t('Web側の受信許可を削除', 'Удаляем разрешение на вход в WebSg', 'WebSg da kirish ruxsatini o‘chirish'),
        4: t('DBから接続を試す', 'Проверяем подключение с сервера БД', 'DB serverdan ulanishni tekshirish'),
        5: t('DB側の送信許可も削除', 'Удаляем разрешение на выход из DbSg', 'DbSg da chiqish ruxsatini ham o‘chirish'),
    }[stage]
    label(520, 10, f'P5.5   /   {stage}     {title}', 1000, 25)
    # Each SG surrounds its server. The facing edges mark the two rule checks.
    web_edge, db_edge = 394, 646
    for x, role, ip, sg, direction, closed, active in [
            (14, 'web', WEB, 'WebSg', 'Inbound rules', True, stage in (3, 4)),
            (db_edge, 'db', DB, 'DbSg', 'Outbound rules', stage == 5, stage == 5)]:
        edge = RED if active else MUTED if closed else TEAL
        # The final view names both SG boundaries above their outlines.
        top, bottom = (87, 217) if stage == 5 else (56, 250)
        s.rect(x, top, 380, bottom-top, '#fff1ef' if active else PANEL if closed else MINT, edge, 3)
        label(x+190, 53 if stage == 5 else 65, sg + '   /   ' + direction, 352, 22, edge)
        # Leave space for the connection between the server and the SG boundary.
        left = x + (18 if role == 'web' else 56)
        fill, border = (PUBLIC, PUBLIC_EDGE) if role == 'web' else (PRIVATE, PRIVATE_EDGE)
        s.rect(left, 104, 306, 96, fill, border, 2)
        label(left+153, 116, SERVER[role][s.lang]+'   '+ip, 288, 21)
        label(left+153, 156, 'Nginx   /admin/' if role == 'web' else 'Session Manager   /   curl', 288, 20)
        status = (t('許可を削除', 'Удаляем правило', 'Ruxsatni o‘chirish') if active and stage != 4
                  else t('許可なし', 'Нет разрешения', 'Ruxsat yo‘q') if closed
                  else t('許可あり', 'Разрешено', 'Ruxsat bor'))
        if stage == 5:
            peer = 'Source = DbSg' if role == 'web' else 'Destination = WebSg'
            label(x+190, 226, peer + '   ·   ' + status, 370, 19, edge)
        else:
            label(x+190, 211, 'TCP 8080   ·   ' + status, 354, 20, edge)

    label(520, 116, 'TCP 8080', 192, 21)
    stop = db_edge if stage == 5 else web_edge
    if stage == 5:
        for x in range(web_edge+10, db_edge-28, 19):
            s.rect(x, 169, 10, 2, FRAME, FRAME)
    s.path([(db_edge+56, 170), (stop+18, 170)], color=TEAL)
    s.rect(stop-15, 155, 30, 30, 'white', RED, 2, ellipse=True)
    for sign in (-1, 1):
        s.parts.append(f'<line x1="{stop-7}" y1="{170-7*sign}" x2="{stop+7}" y2="{170+7*sign}" stroke="{RED}" stroke-width="4"/>')
        s.draw.line(((stop-7)*SCALE,(170-7*sign)*SCALE,(stop+7)*SCALE,(170+7*sign)*SCALE),fill=RED,width=4*SCALE)
    if stage == 4:
        label(520, 191, 'curl: (28)', 190, 20, RED)
    note = {
        3: 'WebSg   /   JDU-P5-exercise     ·     Source = DbSg',
        4: t('WebSgで遮断。Nginxに届かず、約3秒でタイムアウト',
             'WebSg блокирует соединение до Nginx. Через 3 секунды время ожидания истекает.',
             'WebSg ulanishni bloklaydi. So‘rov Nginx ga yetmaydi. 3 soniyada kutish vaqti tugaydi.'),
        5: 'JDU-P5-exercise     ·     TCP 8080',
    }[stage]
    label(520, 267, note, 999, 22, RED if stage == 4 else INK)


def write_sg_stages(root, scene_class, lang):
    for stage, alt in SG_STAGES.items():
        scene = scene_class(lang, f'P6.5 / {stage}', width=WIDTH, height=SG_HEIGHT)
        draw_sg_stage(scene, stage)
        scene.finish(root/'assets'/lang/sg_stem(stage), alt[lang])


def write_p5_diagrams(root, scene_class, lang):
    write_sg_stages(root, scene_class, lang)
    for step in STEPS:
        scene = scene_class(lang, f'P6.{step}', width=WIDTH, height=HEIGHT[step])
        draw(scene, step)
        scene.finish(root/'assets'/lang/f'p5-step-{step}', ALT[step][lang])
