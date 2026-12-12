"""P5 and M5 activities for the five access controls introduced in C12."""
from content import T

P5_GRADING_HEADING = 'P6.9'

def p5_access_review(lang, execution_environment):
    return [
        '#### P6.5 ' + T('セキュリティグループで不要な通信を禁止する',
                         'Заблокируйте ненужное соединение с помощью групп безопасности',
                         'Security Group orqali keraksiz ulanishni bloklang')[lang], '',
        *execution_environment(('db',), lang),
        T(
            '管理者は踏み台サーバーのFirefoxからWebサーバーの管理画面（TCP 8080）を開く。DBサーバーの役割は、Webサーバーから届く備品の検索や登録の要求に応えることだ。DBサーバーから管理画面を開く必要はない。',
            'Администратор открывает панель управления веб-сервера (TCP 8080) в Firefox на бастионе. Сервер БД обрабатывает запросы веб-сервера на поиск и добавление оборудования. Ему не нужно подключаться к панели управления.',
            'Administrator Web serverdagi boshqaruv sahifasini (TCP 8080) Bastion serverdagi Firefox orqali ochadi. DB server Web serverdan kelgan jihozlarni qidirish va qo‘shish so‘rovlariga javob beradi. DB serverdan boshqaruv sahifasiga ulanish kerak emas.',
        )[lang], '',
        T(
            'そこで、**DBサーバーからWebサーバーの8080番への接続**を許可するセキュリティグループ（SG）のルールを削除する。対象は、説明欄が `JDU-P5-exercise` の送信ルールと受信ルールの2つだ。',
            'Поэтому удалите два правила групп безопасности (SG), разрешающие **подключение с сервера БД к порту 8080 веб-сервера**. У исходящего и входящего правил в описании указано `JDU-P5-exercise`.',
            'Shuning uchun **DB serverdan Web serverning 8080 portiga ulanishga** ruxsat beruvchi ikkita Security Group (SG) qoidasini o‘chiring. Chiqish va kirish qoidalarining ikkalasida ham tavsif `JDU-P5-exercise` deb yozilgan.',
        )[lang], '',
        T(
            '1. **EC2 → Instances** で自分のDBサーバー（`-db`）を選ぶ。**Security** タブの **Security groups** 欄で、括弧内の名前に **DbSg** を含むリンクをクリックすると、DBサーバーのセキュリティグループの設定画面が開く。',
            '1. В **EC2 → Instances** выберите свой сервер БД (`-db`). На вкладке **Security** в разделе **Security groups** нажмите ссылку, в названии которой в скобках есть **DbSg**. Откроется страница настроек группы безопасности сервера БД.',
            '1. **EC2 → Instances** da o‘z DB serveringizni (`-db`) tanlang. **Security** varag‘idagi **Security groups** bo‘limida qavs ichidagi nomida **DbSg** bo‘lgan havolani bosing. DB serverning Security Group sozlamalari sahifasi ochiladi.',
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
        '![{}](../../assets/shared/p5-db-outbound-rules.png)'.format(T(
            'DbSgの受信・送信タブと、送信ルールのJDU-P5-exerciseを赤枠で示した画面例。',
            'Вкладки входящих и исходящих правил DbSg и описание JDU-P5-exercise выделены красными рамками.',
            'DbSg kirish va chiqish qoidalari varaqlari hamda JDU-P5-exercise tavsifi qizil ramkalar bilan ajratilgan.',
        )[lang]), '',
        T(
            '**P6で削除する行**は、`DbSg` の **Outbound rules** で **Port range** が `8080`、**Description** が `JDU-P5-exercise` の行だ。今は場所だけを確認する。',
            '**Строка для удаления в P6** находится на вкладке **Outbound rules** группы `DbSg`. В поле **Port range** указано `8080`, в **Description** — `JDU-P5-exercise`. Пока только найдите эту строку.',
            '**P6 da o‘chiriladigan qator** `DbSg` guruhining **Outbound rules** varag‘ida joylashgan. **Port range** ustunida `8080`, **Description** ustunida `JDU-P5-exercise` yozilgan. Hozircha faqat shu qatorni toping.',
        )[lang], '',
        T(
            '**M6まで残す行**も見ておこう。次の画面例で選択しているのは、`DbSg` の **Inbound rules** にある `JDU-M5-exercise`（TCP 5432）。P6ではこの行を削除しない。',
            '**Сохраните следующее правило до M6.** На снимке ниже на вкладке **Inbound rules** группы `DbSg` выбрана строка `JDU-M5-exercise` (TCP 5432). В P6 её не удаляйте.',
            '**Keyingi qatorni M6 gacha saqlang.** Quyidagi rasmda `DbSg` guruhining **Inbound rules** varag‘idagi `JDU-M5-exercise` (TCP 5432) qatori tanlangan. P6 da bu qatorni o‘chirmang.',
        )[lang], '',
        '![{}](../../assets/shared/p5-db-inbound-m5.png)'.format(T(
            'DbSgの受信ルールで選択した行。赤枠のJDU-M5-exerciseはM6まで残す。',
            'Выбранное входящее правило DbSg с описанием JDU-M5-exercise в красной рамке оставьте до M6.',
            'DbSg guruhida tanlangan kirish qoidasining JDU-M5-exercise tavsifi qizil ramkada. Bu qoidani M6 gacha saqlang.',
        )[lang]), '',
        T(
            '次に、**EC2 → Instances** でWebサーバー（`-web`）を選び、同じように **WebSg** を含むリンクをクリックする。**Inbound rules** を開き、DBサーバーからの受信ルールを探す。下の2行の **Description** がどちらも `JDU-P5-exercise` であることを確認し、手順3と4で削除する。',
            'Затем в **EC2 → Instances** выберите веб-сервер (`-web`) и так же нажмите ссылку с **WebSg**. На вкладке **Inbound rules** найдите входящее правило для сервера БД. Проверьте, что у обеих строк из таблицы в поле **Description** указано `JDU-P5-exercise`. Удалите их на шагах 3 и 4.',
            'Keyin **EC2 → Instances** da Web serverni (`-web`) tanlab, xuddi shu tarzda nomida **WebSg** bo‘lgan havolani bosing. **Inbound rules** varag‘ida DB serverdan keladigan trafik uchun kirish qoidasini toping. Jadvaldagi ikkala qatorda ham **Description** ustunida `JDU-P5-exercise` yozilganini tekshiring. Bu qatorlarni 3- va 4-qadamlarda o‘chiring.',
        )[lang], '',
        T('| 開くSG | ルールの一覧 | 照合する値 |',
          '| Группа | Вкладка | Что проверить |',
          '| SG | Bo‘lim | Tekshiriladigan qiymatlar |')[lang],
        '| --- | --- | --- |',
        '| `WebSg` | Inbound rules | TCP 8080 · Source = `DbSg` |',
        '| `DbSg` | Outbound rules | TCP 8080 · Destination = `WebSg` |', '',
        T(
            '初めての作業で該当する行が見つからないときは、ほかの行を削除せず、教師にLabの更新状況を確認してもらう。',
            'Если вы выполняете упражнение впервые и не видите нужных строк, оставьте остальные правила без изменений и попросите преподавателя проверить версию Lab.',
            'Mashqni birinchi marta bajarayotganda kerakli qatorlar topilmasa, boshqa qoidalarni o‘chirmang. O‘qituvchidan Lab yangilanganini tekshirishni so‘rang.',
        )[lang], '',
        T(
            '2. **EC2 → Instances** でDBサーバーを選び、**Connect → Session Manager → Connect** を押す。開いた端末で次を実行する。',
            '2. В **EC2 → Instances** выберите сервер БД и откройте **Connect → Session Manager → Connect**. Выполните команду в открывшемся терминале.',
            '2. **EC2 → Instances** da DB serverni tanlang va **Connect → Session Manager → Connect** tugmalarini bosing. Ochilgan terminalda quyidagi buyruqni bajaring.',
        )[lang], '',
        '```bash',
        'curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/',
        '```', '',
        T(
            '削除前は `HTTP/1.1 403 Forbidden` が返る。DBサーバーからの通信がWebサーバーの8080番に届き、Nginxが管理画面へのアクセスを拒否している。',
            'До удаления правила появится `HTTP/1.1 403 Forbidden`. Запрос с сервера БД дошёл до порта 8080 веб-сервера, а Nginx запретил доступ к панели управления.',
            'Qoidani o‘chirishdan oldin `HTTP/1.1 403 Forbidden` javobi keladi. DB serverdan so‘rov Web serverning 8080 portiga yetib bordi va Nginx boshqaruv sahifasiga kirishni rad etdi.',
        )[lang], '',
        T(
            '3. `WebSg` で **Edit inbound rules** を開き、手順1で特定した演習用の受信ルールだけを **Delete** し、**Save rules** を押す。DBから同じコマンドを再実行する。約3秒後に `curl: (28)` と接続のタイムアウトが表示されれば、SGで通信を止められている。まだHTTP応答が返る場合は、数秒後にもう一度試す。',
            '3. В группе `WebSg` выберите **Edit inbound rules**, нажмите **Delete** только у входящего правила из шага 1 и сохраните через **Save rules**. Повторите команду на сервере БД. Строка `curl: (28)` и тайм-аут подключения примерно через три секунды показывают, что SG блокирует соединение. Если HTTP-ответ ещё приходит, повторите проверку через несколько секунд.',
            '3. `WebSg` da **Edit inbound rules** ni oching, faqat 1-qadamdagi kirish qoidasini **Delete** qiling va **Save rules** ni bosing. DB serverda o‘sha buyruqni qayta bajaring. Taxminan 3 soniyadan keyin `curl: (28)` va ulanish vaqti tugagani chiqsa, SG ulanishni to‘xtatgan. HTTP javobi hali kelayotgan bo‘lsa, bir necha soniyadan keyin yana tekshiring.',
        )[lang], '',
        T(
            '4. `DbSg` で **Edit outbound rules** を開き、手順1で特定した演習用の送信ルールだけを **Delete** して **Save rules** を押す。踏み台からWebへの8080番と、WebからDBへの5432番は残す。`JDU-M5-exercise` は後の課題で扱う。',
            '4. В группе `DbSg` выберите **Edit outbound rules**, нажмите **Delete** только у исходящего правила из шага 1 и сохраните через **Save rules**. Оставьте TCP 8080 с бастиона к Web и TCP 5432 с Web к БД. Правила `JDU-M5-exercise` понадобятся в следующем задании.',
            '4. `DbSg` da **Edit outbound rules** ni oching, faqat 1-qadamdagi chiqish qoidasini **Delete** qiling va **Save rules** ni bosing. Bastiondan Web ga TCP 8080 va Web dan DB ga TCP 5432 ruxsatlarini qoldiring. `JDU-M5-exercise` qoidalari keyingi topshiriqda ishlatiladi.',
        )[lang], '',
        T(
            'すでに演習用ルールを削除済みなら、両方の画面にルールがなく、接続がタイムアウトすることを確認する。削除前にタイムアウトする場合は、演習用ルール2本と、踏み台から管理画面が開くことを確認する。',
            'Если оба правила уже удалены, проверьте их отсутствие в консоли и тайм-аут подключения. Если тайм-аут возникает до удаления, проверьте оба временных правила и доступность панели управления с бастиона.',
            'Agar ikkala qoida allaqachon o‘chirilgan bo‘lsa, konsolda ular yo‘qligini va ulanish vaqti tugashini tekshiring. O‘chirishdan oldin ulanish vaqti tugasa, ikkala vaqtinchalik qoidani va Bastiondan boshqaruv sahifasiga kirishni tekshiring.',
        )[lang], '',
        '#### P6.6 ' + T('秘密情報を保存したファイルの権限を確認する',
                         'Проверьте права доступа к файлу с паролем',
                         'Parol saqlangan faylga kirish huquqlarini tekshiring')[lang], '',
        *execution_environment(('web_ssm',), lang),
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
