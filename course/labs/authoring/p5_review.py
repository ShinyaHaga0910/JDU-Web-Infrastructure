"""P5 and M5 activities for the five access controls introduced in C12."""
from content import T
from p5_diagrams import step_image

P5_GRADING_HEADING = 'P6.9'

def p5_access_review(lang, execution_environment):
    action = T('操作', 'Действия', 'Amallar')[lang]
    result = T('期待する結果と読み方', 'Ожидаемый результат и его смысл', 'Kutilgan natija va ma’nosi')[lang]
    probe = ['```bash', 'curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/', '```', '']

    def step(number, title):
        return [f'##### {number}. {title[lang]}', '', f'**{action}**', '']

    def expected(text):
        return [f'**{result}**', '', text[lang], '']

    return [
        '#### P6.5 ' + T('セキュリティグループで不要な通信を禁止する',
                         'Заблокируйте ненужное соединение с помощью групп безопасности',
                         'Security Group orqali keraksiz ulanishni bloklang')[lang], '',
        *execution_environment(('db', 'web'), lang),
        T(
            '両方のサーバーのセキュリティグループ（SG）はEC2の画面で操作する。Session Managerでコマンドを実行するのは **DBサーバーだけ**。',
            'Группы безопасности (SG) обоих серверов настраивайте в консоли EC2. Команды в Session Manager выполняйте **только на сервере БД**.',
            'Ikkala serverning Security Group (SG) sozlamalarini EC2 oynasida o‘zgartirasiz. Session Manager orqali buyruqlarni **faqat DB serverda** bajarasiz.',
        )[lang], '',
        T(
            '管理者は踏み台サーバーのFirefoxからWebサーバーの管理画面（TCP 8080）を開く。DBサーバーの役割は、Webサーバーから届く備品の検索や登録の要求に応えることだ。DBサーバーから管理画面を開く必要はない。',
            'Администратор открывает панель управления веб-сервера (TCP 8080) в Firefox на бастионе. Сервер БД обрабатывает запросы веб-сервера на поиск и добавление оборудования. Ему не нужно подключаться к панели управления.',
            'Administrator Web serverdagi boshqaruv sahifasini (TCP 8080) Bastion serverdagi Firefox orqali ochadi. DB server Web serverdan kelgan jihozlarni qidirish va qo‘shish so‘rovlariga javob beradi. DB serverdan boshqaruv sahifasiga ulanish kerak emas.',
        )[lang], '',
        T(
            'そこで、**DBサーバーからWebサーバーの8080番への接続**を許可するSGのルールを削除する。対象は、説明欄が `JDU-P5-exercise` の送信ルールと受信ルールの2つだ。',
            'Поэтому удалите два правила групп безопасности (SG), разрешающие **подключение с сервера БД к порту 8080 веб-сервера**. У исходящего и входящего правил в описании указано `JDU-P5-exercise`.',
            'Shuning uchun **DB serverdan Web serverning 8080 portiga ulanishga** ruxsat beruvchi ikkita Security Group (SG) qoidasini o‘chiring. Chiqish va kirish qoidalarining ikkalasida ham tavsif `JDU-P5-exercise` deb yozilgan.',
        )[lang], '',
        *step_image(5, lang),
        *step(1, T('EC2でDBサーバーの送信ルールを確認する',
                   'Найдите исходящее правило сервера БД в EC2',
                   'EC2 oynasida DB serverning chiqish qoidasini tekshiring')),
        T(
            '**EC2 → Instances** で自分のDBサーバー（`-db`）を選ぶ。**Security** タブの **Security groups** 欄で、括弧内の名前に **DbSg** を含むリンクをクリックすると、DBサーバーのセキュリティグループの設定画面が開く。',
            'В **EC2 → Instances** выберите свой сервер БД (`-db`). На вкладке **Security** в разделе **Security groups** нажмите ссылку, в названии которой в скобках есть **DbSg**. Откроется страница настроек группы безопасности сервера БД.',
            '**EC2 → Instances** da o‘z DB serveringizni (`-db`) tanlang. **Security** varag‘idagi **Security groups** bo‘limida qavs ichidagi nomida **DbSg** bo‘lgan havolani bosing. DB serverning Security Group sozlamalari sahifasi ochiladi.',
        )[lang], '',
        '![{}](../../assets/shared/p5-db-security-groups.png)'.format(T(
            'DBサーバーのSecurity groups欄。赤枠のDbSgを含むリンクを開く。',
            'Раздел Security groups сервера БД. Откройте ссылку с выделенным красной рамкой DbSg.',
            'DB serverning Security groups bo‘limi. Qizil ramkada DbSg ko‘rsatilgan havolani oching.',
        )[lang]), '',
        T(
            'Session Manager用の `BootstrapSg` はそのままにする。**Inbound rules** は受信、**Outbound rules** は送信のルールを表示する。DBサーバーから送る通信を調べるため、**Outbound rules** をクリックする。',
            'Оставьте `BootstrapSg` для Session Manager без изменений. На вкладке **Inbound rules** показаны входящие правила, на **Outbound rules** — исходящие. Нажмите **Outbound rules**, чтобы найти соединение, которое открывает сервер БД.',
            'Session Manager uchun ishlatiladigan `BootstrapSg` ni o‘zgartirmang. **Inbound rules** varag‘ida kirish, **Outbound rules** varag‘ida chiqish qoidalari ko‘rsatiladi. DB serverdan boshlanadigan ulanishni topish uchun **Outbound rules** ni bosing.',
        )[lang], '',
        *expected(T(
            '**Description** が `JDU-P5-exercise`、**Port range** が `8080`、**Destination** がWebサーバーのSG（`WebSg`）の行がある。宛先の名前が省略されていたら、**Description** とポート番号を目印にする。この行は手順5まで残す。',
            'Найдите строку с `JDU-P5-exercise` в **Description**, `8080` в **Port range** и `WebSg` в **Destination**. Если название группы назначения обрезано, ориентируйтесь на **Description** и номер порта. Оставьте её до шага 5.',
            '**Description** ustunida `JDU-P5-exercise`, **Port range** ustunida `8080`, **Destination** ustunida esa nomida `WebSg` bo‘lgan guruh ko‘rinadi. Guruh nomi qisqartirilgan bo‘lsa, **Description** va port raqamiga qarang. Uni 5-qadamgacha saqlang.',
        )),
        '![{}](../../assets/shared/p5-db-outbound-rules.png)'.format(T(
            'DbSgの受信・送信タブと、送信ルールのJDU-P5-exerciseを赤枠で示した画面例。',
            'Вкладки входящих и исходящих правил DbSg и описание JDU-P5-exercise выделены красными рамками.',
            'DbSg kirish va chiqish qoidalari varaqlari hamda JDU-P5-exercise tavsifi qizil ramkalar bilan ajratilgan.',
        )[lang]), '',
        *step(2, T('DBサーバーの端末で、削除前の応答を確認する',
                   'Проверьте ответ до удаления правила в терминале сервера БД',
                   'Qoidani o‘chirishdan oldin DB server terminalida javobni tekshiring')),
        T(
            'SGが通信を許可している間に、DBサーバーからのリクエストがWebサーバーのNginxまで届くかを確かめる。',
            'Пока SG разрешают соединение, проверьте, доходит ли запрос с сервера БД до Nginx на веб-сервере.',
            'SG ulanishga ruxsat berib turganda, DB serverdan yuborilgan so‘rov Web serverdagi Nginx ga yetib borishini tekshiring.',
        )[lang], '',
        T(
            '**EC2 → Instances** でDBサーバー（`-db`）を選び、**Connect → Session Manager → Connect** を押す。開いた端末で次のコマンドを実行し、手順4で使うため端末を開いたままにする。',
            'В **EC2 → Instances** выберите сервер БД (`-db`) и нажмите **Connect → Session Manager → Connect**. Выполните команду в открывшемся терминале. Оставьте его открытым для шага 4.',
            '**EC2 → Instances** da DB serverni (`-db`) tanlang va **Connect → Session Manager → Connect** ni bosing. Ochilgan terminalda quyidagi buyruqni bajaring. Terminalni 4-qadam uchun ochiq qoldiring.',
        )[lang], '',
        *probe,
        *expected(T(
            '先頭に **`HTTP/1.1 403 Forbidden`** と表示されれば、削除前の確認は成功だ。SGが通信を許可しているため、リクエストはWebサーバーの8080番に届く。Nginxは管理画面へのアクセスを踏み台サーバー（`10.20.1.10`）からだけ許可している。今回はDBサーバーからアクセスしたので、**Nginxがアクセスを拒否し、403を返した**。',
            'Если в первой строке указано **`HTTP/1.1 403 Forbidden`**, проверка до удаления прошла успешно. SG разрешают соединение, поэтому запрос доходит до порта 8080 веб-сервера. Nginx разрешает доступ к панели управления только с бастиона (`10.20.1.10`). Запрос пришёл с сервера БД, поэтому **Nginx отказал в доступе и вернул 403**.',
            'Birinchi qatorda **`HTTP/1.1 403 Forbidden`** chiqsa, qoida o‘chirilishidan oldingi tekshiruv muvaffaqiyatli o‘tdi. SG ulanishga ruxsat bergani uchun so‘rov Web serverning 8080 portiga yetib boradi. Nginx boshqaruv sahifasiga faqat Bastion serverdan (`10.20.1.10`) kirishga ruxsat beradi. So‘rov DB serverdan kelgani uchun **Nginx kirishni rad etdi va 403 javobini qaytardi**.',
        )),
        *step(3, T('EC2でWebサーバーの受信ルールを削除する',
                   'Удалите входящее правило веб-сервера в EC2',
                   'EC2 oynasida Web serverning kirish qoidasini o‘chiring')),
        T(
            'EC2の画面に戻り、**Instances** でWebサーバー（`-web`）を選ぶ。**Security → Security groups** で名前に **WebSg** を含むリンクをクリックし、**Inbound rules → Edit inbound rules** を開く。',
            'Вернитесь в консоль EC2. В разделе **Instances** выберите веб-сервер (`-web`). В **Security → Security groups** нажмите ссылку с **WebSg** в названии и откройте **Inbound rules → Edit inbound rules**.',
            'EC2 oynasiga qayting va **Instances** bo‘limida Web serverni (`-web`) tanlang. **Security → Security groups** bo‘limida nomida **WebSg** bo‘lgan havolani bosing. **Inbound rules → Edit inbound rules** ni oching.',
        )[lang], '',
        T(
            '**Description** が `JDU-P5-exercise`、**Source** が `DbSg`、ポートが TCP 8080 の行にある **Delete** を押し、**Save rules** で保存する。',
            'Нажмите **Delete** только в строке с описанием `JDU-P5-exercise` в **Description**, группой `DbSg` в **Source** и портом TCP 8080. Нажмите **Save rules**.',
            'Faqat **Description** ustunida `JDU-P5-exercise`, **Source** ustunida `DbSg` va porti TCP 8080 bo‘lgan qatorda **Delete** ni bosing. **Save rules** bilan saqlang.',
        )[lang], '',
        *expected(T(
            '`WebSg` の **Inbound rules** から `JDU-P5-exercise` の行が消える。同じTCP 8080でも、踏み台サーバー（`BastionSg`）からの受信を許可する行は残っている。',
            'На вкладке **Inbound rules** группы `WebSg` исчезнет строка `JDU-P5-exercise`. Правило для бастиона (`BastionSg`) на том же порту TCP 8080 останется.',
            '`WebSg` guruhining **Inbound rules** varag‘idan `JDU-P5-exercise` qatori yo‘qoladi. Xuddi shu TCP 8080 portiga Bastion serverdan (`BastionSg`) ulanishga ruxsat beruvchi qoida qoladi.',
        )),
        *step(4, T('DBサーバーの端末で、削除後の結果を比べる',
                   'Сравните результаты после удаления правила в терминале сервера БД',
                   'Qoida o‘chirilgach, DB server terminalida natijalarni solishtiring')),
        T(
            '手順2で開いたDBサーバーのSession Managerに戻り、同じコマンドをもう一度実行する。',
            'Вернитесь в терминал Session Manager сервера БД, открытый на шаге 2, и повторите ту же команду.',
            '2-qadamda ochgan DB serverning Session Manager terminaliga qayting va o‘sha buyruqni yana bajaring.',
        )[lang], '',
        *probe,
        *expected(T(
            '約3秒後に **`curl: (28)`** と表示され、接続がタイムアウトする。今度はWebサーバーのSGがネットワークの段階で接続を止める。リクエストがNginxまで届かないため、手順2のような403も返ってこない。',
            'Примерно через 3 секунды появится **`curl: (28)`**. Время ожидания соединения истекло. Теперь SG веб-сервера блокирует соединение на сетевом уровне. Запрос не доходит до Nginx, поэтому ответа 403, как на шаге 2, уже нет.',
            'Taxminan 3 soniyadan keyin **`curl: (28)`** chiqadi. Ulanishni kutish vaqti tugaydi. Endi Web serverning SG si ulanishni tarmoq darajasida to‘xtatadi. So‘rov Nginx ga yetib bormaydi, shu sababli 2-qadamdagi 403 javobi ham kelmaydi.',
        )),
        *step(5, T('EC2でDBサーバーの送信ルールを削除する',
                   'Удалите исходящее правило сервера БД в EC2',
                   'EC2 oynasida DB serverning chiqish qoidasini o‘chiring')),
        T(
            'EC2の画面に戻り、手順1と同じようにDBサーバーの `DbSg` を開く。**Outbound rules → Edit outbound rules** を押す。**Description** が `JDU-P5-exercise`、**Destination** が `WebSg`、ポートが TCP 8080 の行にある **Delete** を押し、**Save rules** で保存する。',
            'Вернитесь в консоль EC2 и откройте `DbSg` сервера БД, как на шаге 1. Выберите **Outbound rules → Edit outbound rules**. Нажмите **Delete** только в строке с описанием `JDU-P5-exercise` в **Description**, группой `WebSg` в **Destination** и портом TCP 8080. Нажмите **Save rules**.',
            'EC2 oynasiga qayting va 1-qadamdagi kabi DB serverning `DbSg` guruhini oching. **Outbound rules → Edit outbound rules** ni tanlang. Faqat **Description** ustunida `JDU-P5-exercise`, **Destination** ustunida `WebSg` va porti TCP 8080 bo‘lgan qatorda **Delete** ni bosing. **Save rules** bilan saqlang.',
        )[lang], '',
        *expected(T(
            '`DbSg` の **Outbound rules** からも `JDU-P5-exercise` の行が消える。これでDBサーバーの送信側とWebサーバーの受信側の両方から、不要な許可を削除できた。',
            'Строка `JDU-P5-exercise` исчезнет и из **Outbound rules** группы `DbSg`. Лишнее разрешение удалено с обеих сторон — на выходе с сервера БД и на входе веб-сервера.',
            '`DbSg` guruhining **Outbound rules** varag‘idan ham `JDU-P5-exercise` qatori yo‘qoladi. Endi DB serverdagi chiqish va Web serverdagi kirish uchun keraksiz ruxsatlar olib tashlandi.',
        )),
        T(
            '**うまくいかないとき**',
            '**Если не получилось**',
            '**Ishlamasa**',
        )[lang], '',
        T(
            '初めての作業で対象の行が見つからないときや、手順2でタイムアウトするときは、ほかの行を削除せず教師に知らせる。手順4でまだ403が返るときは、数秒待って再試行し、手順3の保存を確認する。すでに両方のルールを削除した場合は、手順4でタイムアウトを確認すればよい。',
            'Если при первом выполнении вы не нашли нужную строку или на шаге 2 истекло время ожидания, оставьте остальные правила без изменений и сообщите преподавателю. Если на шаге 4 по-прежнему приходит 403, подождите несколько секунд, повторите проверку и убедитесь, что сохранили изменения на шаге 3. Если вы уже удалили оба правила, достаточно проверить тайм-аут на шаге 4.',
            'Mashqni birinchi marta bajarayotganda kerakli qator topilmasa yoki 2-qadamda kutish vaqti tugasa, boshqa qoidalarni o‘chirmang va o‘qituvchiga xabar bering. 4-qadamda hali ham 403 qaytsa, bir necha soniya kutib qayta tekshiring va 3-qadamdagi o‘zgarishlar saqlanganini tekshiring. Ikkala qoidani avval o‘chirgan bo‘lsangiz, 4-qadamda kutish vaqti tugashini tekshirish kifoya.',
        )[lang], '',
        '#### P6.6 ' + T('秘密情報を保存したファイルの権限を確認する',
                         'Проверьте права доступа к файлу с паролем',
                         'Parol saqlangan faylga kirish huquqlarini tekshiring')[lang], '',
        *execution_environment(('web_ssm',), lang),
        *step_image(6, lang),
        T(
            'P6.3で確認したアプリの設定ファイル `app.env` の権限をもう一度調べる。Webサーバーの端末で次の2行を実行する。',
            'Ещё раз проверьте права доступа к файлу рабочих настроек `app.env` из P6.3. Выполните обе команды в терминале веб-сервера.',
            'P6.3 da ko‘rgan `app.env` sozlamalar fayliga kirish huquqlarini yana tekshiring. Web server terminalida quyidagi ikkita buyruqni bajaring.',
        )[lang], '',
        '```bash', 'sudo ls -la /etc/jdu-catalog/app.env',
        'sudo -u catalog find /opt/jdu-catalog/app -writable -print', '```', '',
        T(
            '1行目の結果が `-rw-------` で始まり、所有者とグループが `root root` なら、所有者の `root` だけがファイルを読み書きできる。2行目で何も表示されなければ、アプリを動かす `catalog` ユーザーが書き込めるファイルやディレクトリはアプリの中にない。',
            'В первой строке вывода найдите `-rw-------` и `root root`. Только владелец `root` может читать и изменять файл. Если вторая команда ничего не выводит, у пользователя приложения `catalog` нет прав на запись ни в один файл или каталог в дереве приложения.',
            'Birinchi buyruq natijasi `-rw-------` bilan boshlansa va fayl egasi hamda guruhi `root root` bo‘lsa, faylni faqat egasi `root` o‘qishi va o‘zgartirishi mumkin. Ikkinchi buyruq hech narsa chiqarmasa, ilova ishga tushadigan `catalog` foydalanuvchisi ilova katalogidagi hech bir fayl yoki katalogga yoza olmaydi.',
        )[lang], '',
        '#### P6.7 ' + T('PostgreSQLの接続ルールとロールの権限を確認する',
                         'Проверьте правила подключения и права ролей в PostgreSQL',
                         'PostgreSQL ulanish qoidalari va rollarning huquqlarini tekshiring')[lang], '',
        *execution_environment(('db_ssm',), lang),
        *step_image(7, lang),
        T(
            'P4.3で設定したDBサーバーの `pg_hba.conf` が接続ルールの編集先。DBサーバーのSession Managerで下のコマンドを実行する。コメント記号 `#` のない行に、練習用DB `jdu_catalog_practice`、ロール `catalog_practice_app`、WebサーバーのIP `10.20.1.20/32`、認証方式 `scram-sha-256` が並ぶことを確認する。接続後のSQL権限はP5.6でDBサーバーの `psql` から設定した。`arwd` はP6.1、構築用ロールの `Cannot login` はP6.2の結果で確認する。',
            'Правила подключения меняются в файле `pg_hba.conf`, который вы настроили в P4.3. Выполните команду ниже в Session Manager сервера БД. Найдите строку без `#`, где указаны БД `jdu_catalog_practice`, роль `catalog_practice_app`, IP веб-сервера `10.20.1.20/32` и метод `scram-sha-256`. Права на SQL после подключения вы задали в P5.6 через `psql` сервера БД. Проверьте `arwd` по выводу P6.1 и `Cannot login` у роли настройки по выводу P6.2.',
            'Ulanish qoidalari P4.3 da sozlangan DB serverdagi `pg_hba.conf` faylida tahrirlanadi. DB server Session Manager terminalida quyidagi buyruqni bajaring. `#` bilan boshlanmagan qatorda `jdu_catalog_practice` DB si, `catalog_practice_app` roli, Web serverning `10.20.1.20/32` IP manzili va `scram-sha-256` usuli borligini tekshiring. Ulanishdan keyingi SQL huquqlari P5.6 da DB serverdagi `psql` orqali berilgan. `arwd` ni P6.1 natijasidan, sozlash rolining `Cannot login` holatini P6.2 natijasidan tekshiring.',
        )[lang], '',
        '```bash', 'sudo grep -n catalog_practice_app /etc/postgresql/16/main/pg_hba.conf', '```', '',
        '#### P6.8 ' + T('備品管理アプリの公開設定と管理者の権限を確認する',
                         'Проверьте настройки публикации и права администратора в приложении учёта оборудования',
                         'Jihozlarni boshqarish ilovasida e’lon qilish sozlamalari va administrator huquqlarini tekshiring')[lang], '',
        *execution_environment(('gui',), lang),
        *step_image(8, lang),
        T(
            '踏み台のFirefoxで `http://web.lab.test/` を開き、公開備品だけが表示されることを確認する。次に `http://admin.lab.test:8080/admin/` を開き、P5.5で作った `practice_admin` でログインする。P5.9で登録した公開・非公開の備品が両方見えることと、一覧に追加ボタンがあり、備品名から変更画面を開くと削除ボタンがあることを確かめる。管理者の操作権限はP5.5の管理者作成コマンドが設定し、備品を公開するかは管理画面の **公開する** で変更できる。',
            'В Firefox на бастионе откройте `http://web.lab.test/` и убедитесь, что видны только опубликованные позиции. Затем откройте `http://admin.lab.test:8080/admin/` и войдите как `practice_admin`, созданный в P5.5. Убедитесь, что видны опубликованная и скрытая позиции из P5.9 и кнопка добавления. Нажмите название позиции, чтобы открыть форму редактирования и найти кнопку удаления. Права администратора задаёт команда создания в P5.5. Публичность позиции меняется флажком в форме редактирования.',
            'Bastiondagi Firefox da `http://web.lab.test/` ni oching va faqat ochiq jihozlar ko‘rinishini tekshiring. Keyin `http://admin.lab.test:8080/admin/` ni oching va P5.5 da yaratilgan `practice_admin` bilan kiring. P5.9 da qo‘shilgan ochiq va yopiq jihozlar hamda qo‘shish tugmasi ko‘rinishini tekshiring. Jihoz nomini bosib, tahrirlash sahifasida o‘chirish tugmasini toping. Administrator huquqlarini P5.5 dagi administrator yaratish buyrug‘i belgilagan. Jihozning ochiqligi tahrirlash formasidagi belgi orqali o‘zgartiriladi.',
        )[lang], '',
    ]


def m5_sg_requirements(lang):
    return [
        '#### ' + T('踏み台からDBへの不要な通信を閉じる',
                      'Закройте лишний доступ с бастиона к БД',
                      'Bastiondan DB ga keraksiz ulanishni yoping')[lang], '',
        T(
            'P6.5で練習した方法を使い、自分のAWSコンソールで `JDU-M5-exercise` の2本を見つける。**踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）のSession ManagerでDBのTCP 5432への接続を確認し、該当する受信・送信ルールを削除する。新しい接続が拒否されることと、WebからDBに接続した備品一覧が引き続き表示されることを確かめる。P6で削除したルールも閉じた状態にする。',
            'Примените способ из P6.5 и найдите в своей консоли AWS два правила `JDU-M5-exercise`. В Session Manager **бастиона** (jdu-web-infrastructure-student-xxxxx-**bastion**) проверьте TCP-соединение с БД на порту 5432. Удалите соответствующие входящее и исходящее правила. Убедитесь, что новое соединение отклоняется, а список оборудования по-прежнему загружается через БД с веб-сервера. Сохраните закрытым также доступ, убранный в P6.',
            'P6.5 dagi usulni qo‘llang va o‘z AWS konsolingizda `JDU-M5-exercise` nomli ikkita qoidani toping. **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**) Session Manager terminalida DB ning TCP 5432 portiga ulanishni tekshiring. Tegishli kirish va chiqish qoidalarini o‘chiring. Yangi ulanish o‘tmasligini va Web server DB orqali jihozlar ro‘yxatini avvalgidek ko‘rsatishini tekshiring. P6 da yopilgan ulanish ham yopiq qolsin.',
        )[lang], '',
        T(
            '採点では、演習用ルールが削除され、正規の通信に必要なルールが残っていることも確認する。',
            'При проверке также учитывается, удалены ли временные правила и сохранены ли правила для штатных соединений.',
            'Baholashda vaqtinchalik qoidalar o‘chirilgani va normal ulanishlar uchun kerakli qoidalar saqlangani ham tekshiriladi.',
        )[lang], '',
    ]
