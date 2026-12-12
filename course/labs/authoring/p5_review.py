"""P5 and M5 activities for the five access controls introduced in C12."""
from content import T

P5_GRADING_HEADING = 'P6.10'

def p5_access_review(lang):
    c12 = f'https://shinyahaga0910.github.io/JDU-Web-Infrastructure/{lang}-c12.html'
    intro = T(
        f'[C12]({c12})の5つの制御のうち、まずAWSのSecurity Group（SG）を変更し、通信がどう変わるか確認する。',
        f'Начните с групп безопасности AWS (SG), одного из пяти уровней из [C12]({c12}). Измените правила и проверьте, как изменилось соединение.',
        f'[C12]({c12}) dagi beshta himoya qatlamidan avval AWS Security Group (SG) ni ko‘rib chiqing. Qoidalarni o‘zgartirib, ulanish qanday o‘zgarishini tekshiring.',
    )[lang]
    return [
        '#### P6.5 ' + T('Security GroupでDBからWebの管理ポートへの通信を閉じる',
                         'Закрыть доступ с сервера БД к порту администрирования веб-сервера в SG',
                         'Security Group orqali DB dan Web boshqaruv portiga ulanishni yoping')[lang], '',
        intro, '',
        T(
            '使う場所は **自分のPCのAWSコンソール** と **DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）のSession Manager。Labの初回構築または [v1.2.6への更新](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/development/STUDENT-UPDATE.md) で入った一時ルール `JDU-P5-exercise` を探し、DBからWebのTCP 8080への通信を閉じる。',
            'Работайте в **консоли AWS на своём ПК** и в Session Manager **сервера БД** (jdu-web-infrastructure-student-xxxxx-**db**). Найдите временные правила `JDU-P5-exercise`, добавленные при создании Lab или [обновлении до v1.2.6](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/development/STUDENT-UPDATE.md). Закройте соединения с сервера БД к TCP 8080 веб-сервера.',
            'O‘z **kompyuteringizdagi AWS konsoli** va **DB server** (jdu-web-infrastructure-student-xxxxx-**db**) Session Manager terminalidan foydalaning. Lab yaratilganda yoki [v1.2.6 ga yangilanganda](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/development/STUDENT-UPDATE.md) qo‘shilgan `JDU-P5-exercise` vaqtinchalik qoidalarini toping. DB serverdan Web serverning TCP 8080 portiga ulanishni yoping.',
        )[lang], '',
        T(
            '1. **EC2 → Instances** で自分の `-web` と `-db` を選び、各 **Security** タブで `WebSg` と `DbSg` に対応するSG IDを控える。Webの **Inbound rules** に「TCP 8080・SourceはDBのSG」、DBの **Outbound rules** に「TCP 8080・DestinationはWebのSG」があることを確認する。両方の説明欄が `JDU-P5-exercise` であることも確かめる。',
            '1. В **EC2 → Instances** откройте свои `-web` и `-db`. На вкладке **Security** запишите ID групп `WebSg` и `DbSg`. В **Inbound rules** веб-сервера найдите TCP 8080 с группой БД в поле **Source**. В **Outbound rules** сервера БД найдите TCP 8080 с группой Web в поле **Destination**. Описание обоих правил — `JDU-P5-exercise`.',
            '1. **EC2 → Instances** da o‘z `-web` va `-db` serverlaringizni oching. Har birining **Security** bo‘limida `WebSg` va `DbSg` ID sini yozib oling. Web serverning **Inbound rules** bo‘limida TCP 8080 va **Source** sifatida DB SG ni toping. DB serverning **Outbound rules** bo‘limida TCP 8080 va **Destination** sifatida Web SG ni toping. Ikkala qoida tavsifi `JDU-P5-exercise` bo‘lishi kerak.',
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
            '3. WebのSGで **Edit inbound rules** を開き、手順1で特定した演習用の受信ルールだけを **Delete** し、**Save rules** を押す。DBから同じコマンドを再実行する。約3秒後に `curl: (28)` と接続のタイムアウトが表示されれば、SGで通信を止められている。まだHTTP応答が返る場合は、数秒後にもう一度試す。',
            '3. В группе Web выберите **Edit inbound rules**, нажмите **Delete** только у входящего правила из шага 1 и сохраните через **Save rules**. Повторите команду на сервере БД. Строка `curl: (28)` и тайм-аут подключения примерно через три секунды показывают, что SG блокирует соединение. Если HTTP-ответ ещё приходит, повторите проверку через несколько секунд.',
            '3. Web SG da **Edit inbound rules** ni oching, faqat 1-qadamdagi kirish qoidasini **Delete** qiling va **Save rules** ni bosing. DB serverda o‘sha buyruqni qayta bajaring. Taxminan 3 soniyadan keyin `curl: (28)` va ulanish vaqti tugagani chiqsa, SG ulanishni to‘xtatgan. HTTP javobi hali kelayotgan bo‘lsa, bir necha soniyadan keyin yana tekshiring.',
        )[lang], '',
        T(
            '4. DBのSGで **Edit outbound rules** を開き、手順1で特定した演習用の送信ルールだけを **Delete** して **Save rules** を押す。踏み台からWebへの8080番と、WebからDBへの5432番は残す。`JDU-M5-exercise` は後の課題で扱う。',
            '4. В группе БД выберите **Edit outbound rules**, нажмите **Delete** только у исходящего правила из шага 1 и сохраните через **Save rules**. Оставьте TCP 8080 с бастиона к Web и TCP 5432 с Web к БД. Правила `JDU-M5-exercise` понадобятся в следующем задании.',
            '4. DB SG da **Edit outbound rules** ni oching, faqat 1-qadamdagi chiqish qoidasini **Delete** qiling va **Save rules** ni bosing. Bastiondan Web ga TCP 8080 va Web dan DB ga TCP 5432 ruxsatlarini qoldiring. `JDU-M5-exercise` qoidalari keyingi topshiriqda ishlatiladi.',
        )[lang], '',
        T(
            'すでに演習用ルールを削除済みなら、両方の画面にルールがなく、接続がタイムアウトすることを確認する。削除前にタイムアウトする場合は、演習用ルール2本と、踏み台から管理画面が開くことを確認する。',
            'Если оба правила уже удалены, проверьте их отсутствие в консоли и тайм-аут подключения. Если тайм-аут возникает до удаления, проверьте оба временных правила и доступность панели управления с бастиона.',
            'Agar ikkala qoida allaqachon o‘chirilgan bo‘lsa, konsolda ular yo‘qligini va ulanish vaqti tugashini tekshiring. O‘chirishdan oldin ulanish vaqti tugasa, ikkala vaqtinchalik qoidani va Bastiondan boshqaruv sahifasiga kirishni tekshiring.',
        )[lang], '',
        '#### P6.6 Nginx', '',
        T(
            'P5.8で有効化したWebサーバーの `/etc/nginx/sites-available/jdu-catalog` が設定の編集先。WebサーバーのSession Managerで下のコマンドを実行し、`listen 80` の設定に `/admin` の要求へ `return 404` を返す行、`8080` の設定に踏み台の内部IP `10.20.1.10` を許可する行があることを確認する。P6.4は公開側のルールが動いていることの確認になる。',
            'Файл настроек `/etc/nginx/sites-available/jdu-catalog` на веб-сервере был включён в P5.8. В Session Manager веб-сервера выполните команду ниже. В секции `listen 80` найдите правило `return 404` для запроса `/admin`. В секции `8080` найдите разрешение для внутреннего IP бастиона `10.20.1.10`. В P6.4 вы проверили, что правило публичного входа срабатывает.',
            'P5.8 da yoqilgan Web serverdagi `/etc/nginx/sites-available/jdu-catalog` sozlama tahrirlanadigan fayl. Web server Session Manager terminalida quyidagi buyruqni bajaring. `listen 80` qismida `/admin` so‘rovi uchun `return 404` qatorini, `8080` qismida esa Bastionning `10.20.1.10` ichki IP manziliga ruxsat beruvchi qatorni toping. P6.4 da ochiq kirish qoidasi ishlashini tekshirdingiz.',
        )[lang], '',
        '```bash', 'sudo cat /etc/nginx/sites-available/jdu-catalog', '```', '',
        '#### P6.7 ' + T('OSユーザーとファイル権限', 'Пользователи ОС и права файлов', 'OS user va fayl huquqlari')[lang], '',
        T(
            'Webサーバーのファイルの所有者・権限は、P5で `chown`・`chmod` や設定作成コマンドで設定した。P6.3の結果で、`app.env` が `-rw-------`、所有者とグループが `root root` であることと、`catalog` で実行した最後の `find` が何も表示しなかったことを確認する。変更する場所は同じWebサーバーの端末。',
            'В P5 вы задали владельцев и права файлов на веб-сервере через `chown`, `chmod` и команды создания конфигурации. По результатам P6.3 убедитесь, что `app.env` имеет права `-rw-------` и владельца с группой `root root`, а последняя команда `find` от `catalog` ничего не вывела. Права меняются в терминале этого же веб-сервера.',
            'P5 da Web serverdagi fayl egasi va huquqlari `chown`, `chmod` va sozlama yaratish buyruqlari bilan belgilangan. P6.3 natijasida `app.env` huquqi `-rw-------`, egasi va guruhi `root root` ekanini, `catalog` bilan bajarilgan oxirgi `find` hech narsa chiqarmaganini tekshiring. Huquqlar shu Web server terminalida o‘zgartiriladi.',
        )[lang], '',
        '#### P6.8 PostgreSQL', '',
        T(
            'P4.3で設定したDBサーバーの `pg_hba.conf` が接続ルールの編集先。DBサーバーのSession Managerで下のコマンドを実行する。コメント記号 `#` のない行に、練習用DB `jdu_catalog_practice`、ロール `catalog_practice_app`、WebサーバーのIP `10.20.1.20/32`、認証方式 `scram-sha-256` が並ぶことを確認する。接続後のSQL権限はP5.6でDBサーバーの `psql` から設定した。`arwd` はP6.1、構築用ロールの `Cannot login` はP6.2の結果で確認する。',
            'Правила подключения меняются в файле `pg_hba.conf`, который вы настроили в P4.3. Выполните команду ниже в Session Manager сервера БД. Найдите строку без `#`, где указаны БД `jdu_catalog_practice`, роль `catalog_practice_app`, IP веб-сервера `10.20.1.20/32` и метод `scram-sha-256`. Права на SQL после подключения вы задали в P5.6 через `psql` сервера БД. Проверьте `arwd` по выводу P6.1 и `Cannot login` у роли настройки по выводу P6.2.',
            'Ulanish qoidalari P4.3 da sozlangan DB serverdagi `pg_hba.conf` faylida tahrirlanadi. DB server Session Manager terminalida quyidagi buyruqni bajaring. `#` bilan boshlanmagan qatorda `jdu_catalog_practice` DB si, `catalog_practice_app` roli, Web serverning `10.20.1.20/32` IP manzili va `scram-sha-256` usuli borligini tekshiring. Ulanishdan keyingi SQL huquqlari P5.6 da DB serverdagi `psql` orqali berilgan. `arwd` ni P6.1 natijasidan, sozlash rolining `Cannot login` holatini P6.2 natijasidan tekshiring.',
        )[lang], '',
        '```bash', 'sudo grep -n catalog_practice_app /etc/postgresql/16/main/pg_hba.conf', '```', '',
        '#### P6.9 ' + T('備品管理アプリ', 'Приложение учёта оборудования', 'Jihozlarni boshqarish ilovasi')[lang], '',
        T(
            '通常の利用者には公開備品だけが見える。踏み台のFirefoxで `http://admin.lab.test:8080/admin/` を開き、P5.5で作った `practice_admin` でログインする。P5.9で登録した公開・非公開の備品が両方見えることと、一覧に追加ボタンがあり、備品名から変更画面を開くと削除ボタンがあることを確かめる。管理者の操作権限はP5.5の管理者作成コマンドが設定し、備品を公開するかは管理画面の **公開する** で変更できる。',
            'Обычный посетитель видит только опубликованные позиции. В Firefox на бастионе откройте `http://admin.lab.test:8080/admin/` и войдите как `practice_admin`, созданный в P5.5. Убедитесь, что видны опубликованная и скрытая позиции из P5.9 и кнопка добавления. Нажмите название позиции, чтобы открыть форму редактирования и найти кнопку удаления. Права администратора задаёт команда создания в P5.5. Публичность позиции меняется флажком в форме редактирования.',
            'Oddiy foydalanuvchi faqat ochiq jihozlarni ko‘radi. Bastiondagi Firefox da `http://admin.lab.test:8080/admin/` ni oching va P5.5 da yaratilgan `practice_admin` bilan kiring. P5.9 da qo‘shilgan ochiq va yopiq jihozlar hamda qo‘shish tugmasi ko‘rinishini tekshiring. Jihoz nomini bosib, tahrirlash sahifasida o‘chirish tugmasini toping. Administrator huquqlarini P5.5 dagi administrator yaratish buyrug‘i belgilagan. Jihozning ochiqligi tahrirlash formasidagi belgi orqali o‘zgartiriladi.',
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
