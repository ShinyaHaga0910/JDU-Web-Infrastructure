"""Focused component diagrams for the eight operations in the last practice."""
from content import T
from diagrams import INK, RED, SCALE, TEAL

STEPS = range(1, 9)
WIDTH = 1040
HEIGHT = {n: 440 for n in STEPS}
HEIGHT[5] = 640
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
    1: T('DBサーバーのpsqlでロール属性とcatalog_itemの操作権限を確認する。',
         'В psql на сервере БД проверьте атрибуты ролей и права на catalog_item.',
         'DB serverdagi psql orqali rollar atributlari va catalog_item huquqlarini tekshiring.'),
    2: T('構築用ロールの新規ログインを止め、アプリ用ロールの接続を残す。',
         'Запретите новый вход роли настройки и сохраните доступ для роли приложения.',
         'Sozlash roli uchun yangi kirishni yoping, ilova roliga kirish huquqini qoldiring.'),
    3: T('Webサーバーで初期設定用の2ファイルを削除し、通常用の設定でアプリを起動する。',
         'На веб-сервере удалите два временных файла и запустите приложение с рабочими настройками.',
         'Web serverdan ikki vaqtinchalik faylni o‘chiring va ilovani odatiy sozlamalar bilan ishga tushiring.'),
    4: T('踏み台のFirefoxからWebの80番へ接続し、公開一覧だけが開くことを確認する。',
         'Из Firefox на бастионе через порт 80 веб-сервера открывается только публичный список.',
         'Bastiondagi Firefox orqali Web serverning 80-portida faqat ochiq ro‘yxat ochiladi.'),
    5: T('DBからWebへのTCP 8080を遮断する。踏み台からWebへのTCP 8080とWebからDBへのTCP 5432は残す。',
         'Закройте TCP 8080 с БД к Web. Сохраните TCP 8080 с бастиона к Web и TCP 5432 с Web к БД.',
         'DB dan Web ga TCP 8080 ni yoping. Bastiondan Web ga TCP 8080 va Web dan DB ga TCP 5432 ni saqlang.'),
    6: T('Webサーバーのapp.envの所有者と、catalogユーザーがアプリを書き換えられないことを確認する。',
         'Проверьте владельца app.env и запрет записи в каталог приложения для пользователя catalog.',
         'Web serverda app.env egasini va catalog foydalanuvchisi ilovani o‘zgartira olmasligini tekshiring.'),
    7: T('WebからDBの5432番への接続をpg_hba.confで認証し、接続後の操作はテーブル権限で制限する。',
         'Подключение с Web к БД на порт 5432 проверяется по pg_hba.conf, затем действуют права на таблицу.',
         'Web dan DB ning 5432-portiga ulanish pg_hba.conf orqali tekshiriladi, keyin jadval huquqlari amal qiladi.'),
    8: T('踏み台のFirefoxで一般ページと管理画面を開き、見える備品と使える操作を比べる。',
         'В Firefox на бастионе сравните видимые позиции и действия на открытой странице и в панели управления.',
         'Bastiondagi Firefox orqali ochiq va boshqaruv sahifalaridagi jihozlar hamda amallarni solishtiring.'),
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
            link(389, 651, y+63, label, stop and n in (2, 6))

    if n == 1:
        header(server('db') + '    /    PostgreSQL    /    ' + DATABASE)
        lanes(t('DBの端末', 'Терминал БД', 'DB terminali') + '  ·  psql',
              t('PostgreSQLで確認する場所', 'Что проверить в PostgreSQL', 'PostgreSQL da tekshiriladi'), [
            ([r'\du catalog_practice_*'], t('ロールの属性', 'Атрибуты ролей', 'Rol atributlari'), [APP, SETUP], False),
            ([r'\dp public.*', APP], t('テーブル権限', 'Права на таблицу', 'Jadval huquqlari'),
             ['public.catalog_item', 'arwd', 'INSERT · SELECT · UPDATE · DELETE'], False),
        ])
    elif n == 2:
        header(server('db') + '    /    PostgreSQL    /    ' + t('新規ログイン', 'Новые подключения', 'Yangi ulanishlar'))
        lanes(t('DBロール', 'Роли БД', 'DB rollari'), DATABASE, [
            ([SETUP, '04_disable_setup.sql'], 'NOLOGIN',
             ['Cannot login', t('テーブルの所有者のまま', 'Остаётся владельцем таблицы', 'Jadval egasi bo‘lib qoladi')], True),
            ([APP, t('通常運用', 'Работа приложения', 'Odatiy ish')], 'LOGIN',
             [t('アプリから接続できる', 'Приложение подключается', 'Ilova ulana oladi'), 'catalog_item'], False),
        ])
    elif n == 3:
        header(server('web') + '    /    /etc/jdu-catalog/')
        lanes(t('設定ファイル', 'Файлы настроек', 'Sozlama fayllari'),
              t('作業後の状態', 'После настройки', 'Ish yakunida'), [
            (['setup.env', 'profiles/practice.setup.env'], t('2つ削除', 'Удалить оба файла', 'Ikkalasini o‘chirish'),
             [t('初期設定は完了', 'Настройка завершена', 'Sozlash tugadi'),
              t('一時ファイルは残さない', 'Временные файлы удалены', 'Vaqtinchalik fayllar o‘chirildi')], True),
            (['profiles/practice.app.env', 'practice'], 'activate',
             ['app.env', 'jdu-catalog   ·   active'], False),
        ])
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
        cell(40, 151, 334, 80, [server('bastion'), 'Firefox   /   BastionSg'])
        s.path([(104,231),(104,314)], color=TEAL)
        text(126, 242, 'HTTP   TCP 8080', 240, 21, TEAL, False)
        text(126, 273, keep + '   /admin/', 242, 19, TEAL, False)
        cell(563, 158, 425, 123, ['JDU-P5-exercise',
              t('DBからWebへの8080番を遮断', 'Закрыть TCP 8080 с БД к Web', 'DB dan Web ga TCP 8080 ni yoping'),
              t('手順3で受信、手順5で送信を削除', 'Шаг 3 — вход, шаг 5 — выход', '3-qadamda kirish, 5-qadamda chiqish')], RED, 'white')
        for x, role, sg, rule in [(40,'web','WebSg','3. Inbound rules'), (666,'db','DbSg','5. Outbound rules')]:
            panel(x,314,334,222,server(role), TEAL, MINT)
            text(x+167,368,sg,300,24)
            text(x+167,404,'Nginx  /  Django' if role=='web' else 'PostgreSQL',300,20)
            cell(x+10,450,314,70,[rule, remove],RED,'white')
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
        header(server('web') + '    /    ' + t('Linuxのファイル権限', 'Права файлов в Linux', 'Linux fayl huquqlari'))
        lanes(t('OSユーザー', 'Пользователь ОС', 'OS foydalanuvchisi'),
              t('Webサーバー内の確認箇所', 'Файлы веб-сервера', 'Web server fayllari'), [
            (['root', 'ls -la'], t('読み書き可', 'Чтение и запись', 'O‘qish va yozish'),
             ['/etc/jdu-catalog/app.env', '-rw-------     600', 'root   root'], False),
            (['catalog', 'find  -writable'], t('書き込み不可', 'Запись запрещена', 'Yozish taqiqlangan'),
             ['/opt/jdu-catalog/app', t('検索結果は空', 'Поиск ничего не выводит', 'Natija bo‘sh')], True),
        ])
    elif n == 7:
        header(server('web') + '    →    TCP 5432    →    ' + server('db'))
        panel(16,64,1008,347, 'PostgreSQL    /    ' + DATABASE)
        cell(38,136,397,238,[
            '1.   pg_hba.conf', '10.20.1.20/32', APP, 'scram-sha-256'], TEAL)
        link(435,605,270,t('認証成功', 'Вход выполнен', 'Kirish mumkin'))
        cell(605,136,397,238,[
            '2.   public.catalog_item', APP, 'arwd', 'INSERT · SELECT · UPDATE · DELETE'], TEAL, MINT)
    elif n == 8:
        header(server('bastion') + '    /    Firefox    →    ' + server('web') + '    /    Django')
        lanes(t('ブラウザーで開くページ', 'Страница в браузере', 'Brauzerdagi sahifa'),
              t('アプリで見える備品と操作', 'Оборудование и действия', 'Jihozlar va amallar'), [
            (['web.lab.test/', t('一般利用者', 'Посетитель', 'Oddiy foydalanuvchi')], 'HTTP  ·  TCP 80',
             ['Practice keyboard', t('公開備品を閲覧', 'Просмотр открытых позиций', 'Ochiq jihozlarni ko‘rish')], False),
            (['admin.lab.test:8080/admin/', 'practice_admin'], 'HTTP  ·  TCP 8080',
             ['Practice keyboard', 'Practice mouse', t('閲覧・追加・変更・削除', 'Просмотр, добавление, правка, удаление', 'Ko‘rish, qo‘shish, o‘zgartirish, o‘chirish')], False),
        ])


def write_p5_diagrams(root, scene_class, lang):
    for step in STEPS:
        scene = scene_class(lang, f'P6.{step}', width=WIDTH, height=HEIGHT[step])
        draw(scene, step)
        scene.finish(root/'assets'/lang/f'p5-step-{step}', ALT[step][lang])
