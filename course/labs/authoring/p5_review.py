"""The five settings students inspect after verifying the public entry in P6."""
from content import T


def p5_access_review(lang):
    c12 = f'https://shinyahaga0910.github.io/JDU-Web-Infrastructure/{lang}-c12.html'
    intro = T(
        f'P6.1〜P6.4で得た結果と、[C12]({c12})の5つの制御を対応させる。ここでは現在の設定を読み、設定を変える場合に使う画面やファイルの場所を確認する。',
        f'Сопоставьте результаты P6.1–P6.4 с пятью уровнями [C12]({c12}). Просмотрите текущие настройки и найдите экран или файл, через который их изменяют.',
        f'P6.1–P6.4 natijalarini [C12]({c12}) dagi beshta himoya qatlami bilan bog‘lang. Joriy sozlamalarni ko‘ring va har bir sozlama qaysi ekran yoki faylda o‘zgartirilishini aniqlang.',
    )[lang]
    return [
        '#### ' + T('C12の5つの制御を確認する', 'Проверить пять уровней защиты из C12', 'C12 dagi beshta himoya qatlamini tekshirish')[lang], '',
        intro, '',
        '**1. ' + T('AWSのSecurity Group（SG）', 'Группы безопасности AWS (SG)', 'AWS Security Group (SG)')[lang] + '**', '',
        T(
            'Labの初回構築でCloudFormationがSGを設定する。AWSコンソールで **EC2 → Instances** を開き、自分のLabの `-bastion`、`-web`、`-db` を順に選ぶ。各インスタンスの **Security** タブで、関連するSGの名前とIDを見る。`WebSg`、`BastionSg`、`DbSg` に対応するSGを見つけたら、WebとDBのSGの **Inbound rules** を開く。変更する場合は権限のある利用者が同じ画面の **Edit inbound rules** を使う。ここでは表示を確認する。',
            'При первоначальном создании Lab группы SG настраивает CloudFormation. В консоли AWS откройте **EC2 → Instances** и по очереди выберите свои инстансы с окончаниями `-bastion`, `-web` и `-db`. На вкладке **Security** запишите имена и ID групп, соответствующих `BastionSg`, `WebSg` и `DbSg`. У групп веб-сервера и БД откройте **Inbound rules**. Для изменения пользователь с соответствующим разрешением выбирает **Edit inbound rules** на том же экране. Здесь достаточно просмотреть правила.',
            'Lab birinchi marta qurilganda CloudFormation SG larni sozlaydi. AWS konsolida **EC2 → Instances** ni oching va Lab ingizdagi `-bastion`, `-web` va `-db` instance larini navbat bilan tanlang. **Security** bo‘limida `BastionSg`, `WebSg` va `DbSg` ga mos guruhlarning nomi va ID sini toping. Web va DB guruhlarining **Inbound rules** bo‘limini oching. Sozlamani o‘zgartirish huquqi bor foydalanuvchi shu ekrandagi **Edit inbound rules** tugmasidan foydalanadi. Bu yerda qoidalarni ko‘ring.',
        )[lang], '',
        T('| 受信側 | ポート | Source（接続元） |',
          '| Получатель | Порт | Source (источник) |',
          '| Qabul qiluvchi | Port | Source (manba) |')[lang],
        '| --- | --- | --- |',
        '| Web | TCP 80 | `0.0.0.0/0` |',
        T('| Web | TCP 8080 | 踏み台のSG ID |', '| Web | TCP 8080 | ID группы бастиона |', '| Web | TCP 8080 | Bastion SG ID si |')[lang],
        T('| DB | TCP 5432 | WebのSG ID |', '| БД | TCP 5432 | ID группы веб-сервера |', '| DB | TCP 5432 | Web SG ID si |')[lang], '',
        '**2. Nginx**', '',
        T(
            'P5.8で有効化したWebサーバーの `/etc/nginx/sites-available/jdu-catalog` が設定の編集先。WebサーバーのSession Managerで下のコマンドを実行し、`listen 80` の設定に `/admin` の要求へ `return 404` を返す行、`8080` の設定に踏み台の内部IP `10.20.1.10` を許可する行があることを確認する。P6.4は公開側のルールが動いていることの確認になる。',
            'Файл настроек `/etc/nginx/sites-available/jdu-catalog` на веб-сервере был включён в P5.8. В Session Manager веб-сервера выполните команду ниже. В секции `listen 80` найдите правило `return 404` для запроса `/admin`. В секции `8080` найдите разрешение для внутреннего IP бастиона `10.20.1.10`. В P6.4 вы проверили, что правило публичного входа срабатывает.',
            'P5.8 da yoqilgan Web serverdagi `/etc/nginx/sites-available/jdu-catalog` sozlama tahrirlanadigan fayl. Web server Session Manager terminalida quyidagi buyruqni bajaring. `listen 80` qismida `/admin` so‘rovi uchun `return 404` qatorini, `8080` qismida esa Bastionning `10.20.1.10` ichki IP manziliga ruxsat beruvchi qatorni toping. P6.4 da ochiq kirish qoidasi ishlashini tekshirdingiz.',
        )[lang], '',
        '```bash', 'sudo cat /etc/nginx/sites-available/jdu-catalog', '```', '',
        '**3. ' + T('OSユーザーとファイル権限', 'Пользователи ОС и права файлов', 'OS user va fayl huquqlari')[lang] + '**', '',
        T(
            'Webサーバーのファイルの所有者・権限は、P5で `chown`・`chmod` や設定作成コマンドで設定した。P6.3の結果で、`app.env` が `-rw-------`、所有者とグループが `root root` であることと、`catalog` で実行した最後の `find` が何も表示しなかったことを確認する。変更する場所は同じWebサーバーの端末。',
            'В P5 вы задали владельцев и права файлов на веб-сервере через `chown`, `chmod` и команды создания конфигурации. По результатам P6.3 убедитесь, что `app.env` имеет права `-rw-------` и владельца с группой `root root`, а последняя команда `find` от `catalog` ничего не вывела. Права меняются в терминале этого же веб-сервера.',
            'P5 da Web serverdagi fayl egasi va huquqlari `chown`, `chmod` va sozlama yaratish buyruqlari bilan belgilangan. P6.3 natijasida `app.env` huquqi `-rw-------`, egasi va guruhi `root root` ekanini, `catalog` bilan bajarilgan oxirgi `find` hech narsa chiqarmaganini tekshiring. Huquqlar shu Web server terminalida o‘zgartiriladi.',
        )[lang], '',
        '**4. PostgreSQL**', '',
        T(
            'P4.3で設定したDBサーバーの `pg_hba.conf` が接続ルールの編集先。DBサーバーのSession Managerで下のコマンドを実行する。コメント記号 `#` のない行に、練習用DB `jdu_catalog_practice`、ロール `catalog_practice_app`、WebサーバーのIP `10.20.1.20/32`、認証方式 `scram-sha-256` が並ぶことを確認する。接続後のSQL権限はP5.6でDBサーバーの `psql` から設定した。`arwd` はP6.1、構築用ロールの `Cannot login` はP6.2の結果で確認する。',
            'Правила подключения меняются в файле `pg_hba.conf`, который вы настроили в P4.3. Выполните команду ниже в Session Manager сервера БД. Найдите строку без `#`, где указаны БД `jdu_catalog_practice`, роль `catalog_practice_app`, IP веб-сервера `10.20.1.20/32` и метод `scram-sha-256`. Права на SQL после подключения вы задали в P5.6 через `psql` сервера БД. Проверьте `arwd` по выводу P6.1 и `Cannot login` у роли настройки по выводу P6.2.',
            'Ulanish qoidalari P4.3 da sozlangan DB serverdagi `pg_hba.conf` faylida tahrirlanadi. DB server Session Manager terminalida quyidagi buyruqni bajaring. `#` bilan boshlanmagan qatorda `jdu_catalog_practice` DB si, `catalog_practice_app` roli, Web serverning `10.20.1.20/32` IP manzili va `scram-sha-256` usuli borligini tekshiring. Ulanishdan keyingi SQL huquqlari P5.6 da DB serverdagi `psql` orqali berilgan. `arwd` ni P6.1 natijasidan, sozlash rolining `Cannot login` holatini P6.2 natijasidan tekshiring.',
        )[lang], '',
        '```bash', 'sudo grep -n catalog_practice_app /etc/postgresql/16/main/pg_hba.conf', '```', '',
        '**5. ' + T('備品管理アプリ', 'Приложение учёта оборудования', 'Jihozlarni boshqarish ilovasi')[lang] + '**', '',
        T(
            '通常の利用者には公開備品だけが見える。踏み台のFirefoxで `http://admin.lab.test:8080/admin/` を開き、P5.5で作った `practice_admin` でログインする。P5.9で登録した公開・非公開の備品が両方見えることと、一覧に追加ボタンがあり、備品名から変更画面を開くと削除ボタンがあることを確かめる。管理者の操作権限はP5.5の管理者作成コマンドが設定し、備品を公開するかは管理画面の **公開する** で変更できる。',
            'Обычный посетитель видит только опубликованные позиции. В Firefox на бастионе откройте `http://admin.lab.test:8080/admin/` и войдите как `practice_admin`, созданный в P5.5. Убедитесь, что видны опубликованная и скрытая позиции из P5.9 и кнопка добавления. Нажмите название позиции, чтобы открыть форму редактирования и найти кнопку удаления. Права администратора задаёт команда создания в P5.5. Публичность позиции меняется флажком в форме редактирования.',
            'Oddiy foydalanuvchi faqat ochiq jihozlarni ko‘radi. Bastiondagi Firefox da `http://admin.lab.test:8080/admin/` ni oching va P5.5 da yaratilgan `practice_admin` bilan kiring. P5.9 da qo‘shilgan ochiq va yopiq jihozlar hamda qo‘shish tugmasi ko‘rinishini tekshiring. Jihoz nomini bosib, tahrirlash sahifasida o‘chirish tugmasini toping. Administrator huquqlarini P5.5 dagi administrator yaratish buyrug‘i belgilagan. Jihozning ochiqligi tahrirlash formasidagi belgi orqali o‘zgartiriladi.',
        )[lang], '',
    ]
