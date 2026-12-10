"""Component diagrams for the student-facing P4 steps."""
from content import T

WEB = T('Webサーバー','Web-сервер','Web server')
DB = T('DBサーバー','Сервер БД','DB server')
PC = T('自分のPC','Ваш компьютер','O‘z kompyuteringiz')
BASTION = T('踏み台サーバー','Бастион','Bastion server')
LOCAL = T('サーバー内','На том же сервере','Shu server ichida')
PSQL = 'psql / ssm-user'
PRACTICE = 'jdu_catalog_practice'
APP_ROLE = 'catalog_practice_app'
SETUP_ROLE = 'catalog_practice_setup'
WIDTH = 1040


def flow(title, cards, links):
    return title, cards, links


P4_STEP_DIAGRAMS = {
    1: (T('名前解決とパッケージの準備','Проверка DNS и подготовка пакетов','DNS va paketlarni tayyorlash'), (
        flow(T('端末で接続先の名前を調べる','Проверить имена серверов','Server nomlarini tekshirish'),
             ((WEB,'getent / ssm-user'), (T('内部DNSサーバー','Внутренний DNS-сервер','Ichki DNS server'),'db.lab.test / admin.lab.test')),
             ('DNS / UDP, TCP 53',)),
        flow(T('配布サーバーからPython用のツールを入れる','Установить инструменты Python с сервера пакетов','Python vositalarini paket serveridan o‘rnatish'),
             ((WEB,'sudo apt-get'), (T('配布サーバー','Сервер пакетов','Paket serveri'),'python3-venv / python3-pip')),
             ('APT / HTTP / TCP 80',)),
        flow(T('提供されたアプリとwheelを確認して展開する','Проверить и распаковать приложение и wheel','Berilgan ilova va wheel fayllarini tekshirib ochish'),
             ((WEB,'offline_assets.py'),(T('展開先（Web内）','Каталог распаковки на Web','Web serverdagi ochish joyi'),'lesson-resources-r1/app','lesson-resources-r1/wheels')),
             (LOCAL,)),
    )),
    2: (T('アプリの配置と専用Python環境','Размещение приложения и окружение Python','Ilovani joylash va Python muhiti'), (
        flow(T('Web端末でアプリファイルをコピー','Скопировать файлы из терминала Web','Web terminalida ilova fayllarini nusxalash'),
             ((WEB,'lesson-resources-r1/app'),(T('アプリの配置先','Каталог приложения','Ilova katalogi'),'/opt/jdu-catalog/app')),
             ('sudo cp',)),
        flow(T('専用venvを作り、取得済みwheelから依存パッケージを入れる','Создать venv и установить зависимости из готовых wheel','venv yaratib, tayyor wheel fayllaridan paketlarni o‘rnatish'),
             ((WEB,'ssm-user / sudo'), ('Python venv','/opt/jdu-catalog/venv'),('pip','lesson-resources-r1/wheels')),
             ('python3 -m venv','--no-index',)),
    )),
    3: (T('実行ユーザーと静的ファイルの置き場','Пользователь службы и каталог статических файлов','Xizmat foydalanuvchisi va statik fayllar katalogi'), (
        flow(T('Web端末で専用OSユーザーを作る','Создать пользователя ОС в терминале Web','Web terminalida alohida OS foydalanuvchisini yaratish'),
             ((WEB,'sudo useradd'), ('OS: catalog','/usr/sbin/nologin')),
             (LOCAL,)),
        flow(T('静的ファイルの置き場を作り、catalogが書き込めるようにする','Создать каталог статики и разрешить запись пользователю catalog','Statik fayllar katalogini yaratib, catalog ga yozish huquqini berish'),
             ((WEB,'sudo mkdir / chown'),(T('静的ファイルの置き場','Каталог статических файлов','Statik fayllar katalogi'),'/var/lib/jdu-catalog/static','catalog:catalog / 0755')),
             (LOCAL,)),
    )),
    4: (T('通常運用で使うDB接続設定','Настройки подключения для обычной работы','Odatiy ish uchun DB ulanish sozlamalari'), (
        flow(T('P3で設定した通常用ロールのパスワードをWeb端末から入力','Ввести с Web пароль рабочей роли, заданный в P3','P3 da belgilangan odatiy rol parolini Web terminalida kiritish'),
             ((WEB,APP_ROLE),('configuration.py','create-runtime / practice'),(T('保存したプロファイル','Сохранённый профиль','Saqlangan profil'),'profiles/practice.app.env')),
             (T('非表示入力','Скрытый ввод','Yashirin kiritish'), LOCAL)),
        flow(T('次回起動で使う設定を選び、所有者と権限を表示する','Выбрать настройки для запуска и вывести владельца и права','Start uchun sozlamani tanlab, egasi va huquqlarini ko‘rsatish'),
             (('configuration.py','activate / check'), ('app.env','/etc/jdu-catalog/'), ('sudo ls -la','-rw------- / root root')),
             (LOCAL,T('権限と所有者','Права и владелец','Huquq va egasi'))),
    )),
    5: (T('初期設定用ファイルとDBの準備','Временные настройки и подготовка базы данных','Vaqtinchalik sozlama va DBni tayyorlash'), (
        flow(T('Web端末で構築用パスワードを入力して一時設定を作る','Ввести в Web пароль роли настройки и создать временный файл','Web terminalida sozlash roli parolini kiritib, vaqtinchalik fayl yaratish'),
             ((WEB,SETUP_ROLE), ('configuration.py','create-setup'), (T('一時設定（Web内）','Временный файл на Web','Vaqtinchalik sozlama'),'setup.env / root / 0600')),
             (T('非表示入力','Скрытый ввод','Yashirin kiritish'), LOCAL)),
        flow(T('設定をrootで読み、catalogとしてDjangoの操作を実行する','Прочитать файл от root и выполнить операции Django от catalog','Faylni root sifatida o‘qib, Django amallarini catalog sifatida bajarish'),
             (('manage_secure.py','--phase setup / root'), ('Django / OS: catalog','migrate / seed_catalog','create_lab_admin'), (DB,PRACTICE,'practice_admin')),
             (T('OSユーザーを切替','Смена пользователя ОС','OS foydalanuvchisini almashtirish'),'PostgreSQL / TCP 5432')),
    )),
    6: (T('通常用DBロールへテーブル権限を付与','Права рабочей роли на таблицы','Odatiy DB roliga jadval huquqlarini berish'), (
        flow(T('DB端末で練習用の権限設定SQLを表示する','Вывести SQL выдачи прав в терминале сервера БД','Huquq berish SQLini DB terminalida ko‘rsatish'),
             ((DB,'profile_sql.py --profile practice'), ('03_runtime_grants.sql',PRACTICE,APP_ROLE)),
             (T('端末に表示','Вывод в терминал','Terminalga chiqarish'),)),
        flow(T('同じSQLをpsqlへ渡し、PostgreSQLに適用する','Передать тот же SQL в psql для применения в PostgreSQL','Shu SQLni psql orqali PostgreSQLga qo‘llash'),
             (('profile_sql.py','--profile practice'), ('psql / OS: postgres','-d '+PRACTICE), ('PostgreSQL / catalog_item',APP_ROLE,'SELECT / INSERT / UPDATE')),
             ('pipe / |',LOCAL)),
    )),
    7: (T('CSSなどの収集とサービス起動','Сбор статических файлов и запуск службы','Statik fayllarni yig‘ish va xizmatni ishga tushirish'), (
        flow(T('Web端末で配信用ディレクトリに静的ファイルを集める','Собрать статику из терминала Web','Web terminalida statik fayllarni tarqatish katalogiga yig‘ish'),
             ((WEB,'manage_secure.py','--phase runtime collectstatic'),(T('Nginxが配信する場所','Каталог для выдачи через Nginx','Nginx tarqatadigan katalog'),'/var/lib/jdu-catalog/static')),
             (LOCAL,)),
        flow(T('systemdへサービス定義を読み込ませ、アプリを起動','Загрузить описание службы в systemd и запустить приложение','Xizmat ta’rifini systemd ga yuklab, ilovani ishga tushirish'),
             (('systemctl / ssm-user','jdu-catalog.service'), ('systemd','enable --now'), ('Gunicorn / Django','OS: catalog','127.0.0.1:8000')),
             ('daemon-reload',LOCAL)),
    )),
    8: (T('Nginxの公開入口と管理入口','Публичный и административный входы Nginx','Nginx ochiq va boshqaruv kirishlari'), (
        flow(T('Web端末で設定を有効にして読み込ませる','Включить и загрузить настройки из терминала Web','Web terminalida sozlamani yoqib yuklash'),
             ((WEB,'nano / nginx -t'), ('Nginx','/etc/nginx/sites-enabled/jdu-catalog')),
             ('systemctl reload nginx',)),
        flow(T('一般利用者向けの入口','Вход для обычных посетителей','Oddiy foydalanuvchilar kirishi'),
             ((T('一般利用者','Посетитель','Foydalanuvchi'), 'HTTP'),('Nginx / Web','/practice.txt / /mission.txt'),('Gunicorn / Django','127.0.0.1:8000','/')),
             ('HTTP / TCP 80','/ → TCP 8000')),
        flow(T('踏み台から使う管理入口','Административный вход с бастиона','Bastiondan boshqaruv kirishi'),
             ((BASTION,'Firefox'), ('Nginx / Web','admin.lab.test'), ('Gunicorn / Django','127.0.0.1:8000','/admin/')),
             ('HTTP / TCP 8080','HTTP / TCP 8000')),
    )),
    9: (T('管理画面から備品を追加する経路','Добавление записей из панели управления','Boshqaruv sahifasidan jihoz qo‘shish'), (
        flow(T('踏み台のFirefoxから管理画面で2件を登録する','Внести две записи в Firefox на бастионе','Bastiondagi Firefox orqali ikkita yozuv kiritish'),
             ((BASTION,'Firefox / practice_admin'), ('Nginx → Django / Web','admin.lab.test /admin/'), (DB,PRACTICE,'catalog_item')),
             ('HTTP / TCP 8080','PostgreSQL / TCP 5432')),
        flow(T('公開一覧に出る備品を確認する','Проверить видимые записи в публичном списке','Ochiq ro‘yxatdagi jihozni tekshirish'),
             ((T('ブラウザ','Браузер','Brauzer'),'HTTP'), ('Nginx → Django / Web','P5-PUBLIC-001')),
             ('HTTP / TCP 80',)),
    )),
    10: (T('登録した2件をSQLで確認する経路','Проверка двух записей через SQL','Ikkita yozuvni SQL bilan tekshirish'), (
        flow(T('Web端末から通常用ロールで接続し、SELECTを送る','Подключиться с Web под рабочей ролью и выполнить SELECT','Web terminalidan odatiy rol bilan ulanib, SELECT yuborish'),
             ((WEB,PSQL,APP_ROLE), (DB,'db.lab.test / '+PRACTICE,'catalog_item')),
             ('PostgreSQL / TCP 5432',)),
        flow(T('結果がWeb端末へ返る','Результат возвращается в терминал Web','Natija Web terminaliga qaytadi'),
             (('PostgreSQL','P5-PUBLIC-001 / 4 / t','P5-PRIVATE-001 / 2 / f'), (WEB,'psql / SELECT')),
             ('PostgreSQL / TCP 5432',)),
    )),
    11: (T('採点ページで接続とアプリの動作を確認','Проверка подключения и приложения на странице оценок','Baholash sahifasida ulanish va ilovani tekshirish'), (
        flow(T('自分のPCから機能・権限を含めて確認する','Запустить проверку функций и прав со своего компьютера','O‘z kompyuteringizdan funksiya va huquqlarni tekshirish'),
             ((PC,T('ブラウザ','Браузер','Brauzer')), (T('採点ページ','Страница оценок','Baholash sahifasi'),'P4 / practice_admin')),
             ('HTTPS / TCP 443',)),
        flow(T('管理画面で確認用の備品を追加し、数量の変更を確かめる','Добавить тестовую запись через админку и проверить изменение количества','Boshqaruv sahifasida sinov yozuvini qo‘shib, soni o‘zgarishini tekshirish'),
             ((T('採点処理','Процесс проверки','Baholash jarayoni'), 'practice_admin'), ('Web / Django','/admin/'), (DB,PRACTICE,'catalog_item')),
             (T('操作の確認','Проверка действий','Amallarni tekshirish'),'PostgreSQL / TCP 5432')),
    )),
}


def diagram_height(step):
    return 62 + len(P4_STEP_DIAGRAMS[step][1]) * 152 + 10


def diagram_alt(step, lang):
    title, rows = P4_STEP_DIAGRAMS[step]
    parts = [title[lang], *(row[0][lang] for row in rows)]
    return '。'.join(parts) + '。' if lang == 'ja' else '. '.join(parts) + '.'


def draw_catalog_step(scene, step):
    def local(value):
        return value[scene.lang] if isinstance(value, dict) else value

    title, rows = P4_STEP_DIAGRAMS[step]
    scene.text(28, 15, f'P4.{step}  {local(title)}', 25, max_width=984)
    for index, (heading, cards, links) in enumerate(rows):
        y = 58 + index * 152
        scene.rect(24, y, 992, 143, fill='#eff5f8', stroke='#b4c7d2')
        scene.text(40, y+6, local(heading), 19, max_width=955)
        width = 278 if len(cards) == 3 else 345
        gap = (960 - width * len(cards)) // (len(cards) - 1)
        for col, (name, *lines) in enumerate(cards):
            x = 40 + col * (width + gap)
            scene.rect(x, y+52, width, 82, fill='white', stroke='#126e70', width=2)
            scene.text(x+width/2, y+58, local(name), 19, center=True, max_width=width-16)
            for line, text in enumerate(lines):
                scene.text(x+width/2, y+86+line*24, local(text), 15, center=True, max_width=width-16)
            if col < len(links):
                mid = x + width + gap/2
                scene.path([(x+width, y+94), (x+width+gap, y+94)])
                scene.text(mid, y+34, local(links[col]), 15, color='#126e70', center=True, max_width=300)
