"""P5 and M5 activities for the five access controls introduced in C12."""
from content import T
from p5_diagrams import sg_image, step_image

P5_GRADING_HEADING = 'P6.9'

def p5_access_review(lang, execution_environment):
    action = T('操作', 'Действия', 'Amallar')[lang]
    result = T('期待する結果と読み方', 'Ожидаемый результат и его смысл', 'Kutilgan natija va ma’nosi')[lang]
    probe = ['```bash', 'curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/', '```', '']

    def step(number, title):
        return [f'##### {number}. {title[lang]}', '', f'**{action}**', '']

    def screen(name, caption):
        return [f'![{caption[lang]}](../../assets/shared/p5-{name}.jpg)', '']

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
            '**EC2 → Instances** で名前の末尾が `-db` の行を探し、**Instance ID** をクリックする。詳細画面で **Security** タブを開く。',
            'В **EC2 → Instances** найдите строку с именем, которое заканчивается на `-db`. Нажмите **Instance ID** и откройте вкладку **Security**.',
            '**EC2 → Instances** da nomi `-db` bilan tugaydigan qatorni toping. **Instance ID** ni bosing va **Security** varag‘ini oching.',
        )[lang], '',
        '![{}](../../assets/shared/p5-db-instance.jpg)'.format(T(
            'DBインスタンスの詳細画面。下部のSecurityタブを開く。',
            'Страница инстанса БД. Внизу выделена вкладка Security.',
            'DB instansi sahifasi. Pastda Security varag‘i ajratilgan.',
        )[lang]), '',
        T(
            '下にスクロールし、**Security details** の **Security groups** 欄を見る。',
            'Прокрутите вниз до поля **Security groups** в разделе **Security details**.',
            'Pastga siljiting va **Security details** bo‘limidan **Security groups** maydonini toping.',
        )[lang], '',
        '![{}](../../assets/shared/p5-db-security.jpg)'.format(T(
            'Securityタブの全体画面。左下のSecurity groups欄を次の図で拡大する。',
            'Вкладка Security. Поле Security groups слева внизу показано крупнее на следующем снимке.',
            'Security varag‘i. Pastki chapdagi Security groups maydoni keyingi rasmda kattalashtirilgan.',
        )[lang]), '',
        T(
            '**拡大図 · Security groups**　括弧内の名前に **DbSg** を含むリンクをクリックすると、SGの設定画面が開く。`BootstrapSg` はそのままにする。',
            '**Крупный план · Security groups** Нажмите ссылку с **DbSg** в названии в скобках. Откроются настройки группы безопасности. Оставьте `BootstrapSg` без изменений.',
            '**Kattalashtirilgan ko‘rinish · Security groups** Qavs ichidagi nomida **DbSg** bor havolani bosing. SG sozlamalari ochiladi. `BootstrapSg` ni o‘zgartirmang.',
        )[lang], '',
        '![{}](../../assets/shared/p5-db-security-groups.png)'.format(T(
            'Security groups欄の拡大図。DbSgを含むリンクを選ぶ。',
            'Поле Security groups крупным планом. Выберите ссылку с DbSg.',
            'Security groups maydoni kattalashtirilgan. DbSg havolasini tanlang.',
        )[lang]), '',
        T(
            '**DbSgの設定画面**　**Details** の下にある **Inbound rules** は受信、**Outbound rules** は送信のルールを表示する。**Outbound rules** をクリックする。',
            '**Настройки DbSg** Под блоком **Details** находятся вкладки **Inbound rules** для входящих правил и **Outbound rules** для исходящих. Нажмите **Outbound rules**.',
            '**DbSg sozlamalari** **Details** ostida **Inbound rules** kirish qoidalarini, **Outbound rules** chiqish qoidalarini ko‘rsatadi. **Outbound rules** ni bosing.',
        )[lang], '',
        '![{}](../../assets/shared/p5-db-sg.jpg)'.format(T(
            'DbSgの設定画面全体。Detailsの下に受信・送信のタブが並ぶ。',
            'Общий вид DbSg. Вкладки входящих и исходящих правил находятся под Details.',
            'DbSg sahifasining umumiy ko‘rinishi. Kirish va chiqish varaqlari Details ostida.',
        )[lang]), '',
        T('**拡大図 · Outbound rules**', '**Крупный план · Outbound rules**',
          '**Kattalashtirilgan ko‘rinish · Outbound rules**')[lang], '',
        '![{}](../../assets/shared/p5-db-outbound-rules.jpg)'.format(T(
            '送信ルールの拡大図。8080とJDU-P5-exerciseを同じ行で確認する。',
            'Исходящие правила крупным планом. Найдите 8080 и JDU-P5-exercise в одной строке.',
            'Chiqish qoidalari kattalashtirilgan. 8080 va JDU-P5-exercise bir qatorda.',
        )[lang]), '',
        *expected(T(
            '**Description** が `JDU-P5-exercise`、**Port range** が `8080`、**Destination** がWebサーバーのSG（`WebSg`）の行がある。宛先の名前が省略されていたら、**Description** とポート番号を目印にする。この行は手順5まで残す。',
            'Найдите строку с `JDU-P5-exercise` в **Description**, `8080` в **Port range** и `WebSg` в **Destination**. Если название группы назначения обрезано, ориентируйтесь на **Description** и номер порта. Оставьте её до шага 5.',
            '**Description** ustunida `JDU-P5-exercise`, **Port range** ustunida `8080`, **Destination** ustunida esa nomida `WebSg` bo‘lgan guruh ko‘rinadi. Guruh nomi qisqartirilgan bo‘lsa, **Description** va port raqamiga qarang. Uni 5-qadamgacha saqlang.',
        )),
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
        *sg_image(3, lang),
        T(
            '**EC2 → Instances** に戻る。**Name** の末尾が `-web` の行で、**Instance ID** をクリックする。',
            'Вернитесь в **EC2 → Instances**. В строке, где **Name** оканчивается на `-web`, нажмите **Instance ID**.',
            '**EC2 → Instances** ga qayting. **Name** ustunida nomi `-web` bilan tugaydigan qatorni toping va shu qatordagi **Instance ID** ni bosing.',
        )[lang], '',
        *screen('web-list', T(
            'Webサーバーの名前の末尾とインスタンスID',
            'Окончание имени и идентификатор веб-сервера',
            'Web server nomining oxiri va instansiya ID raqami',
        )),
        T(
            '下にスクロールして **Security** タブを開く。**Security groups** で名前に **WebSg** を含むリンクをクリックする。',
            'Прокрутите страницу вниз и откройте вкладку **Security**. В разделе **Security groups** нажмите ссылку с **WebSg** в названии.',
            'Pastga aylantirib, **Security** varag‘ini oching. **Security groups** bo‘limida nomida **WebSg** bo‘lgan havolani bosing.',
        )[lang], '',
        *screen('web-groups', T(
            'SecurityタブとWebSgのリンク',
            'Вкладка Security и ссылка на WebSg',
            'Security varag‘i va WebSg havolasi',
        )),
        T(
            '**Inbound rules** の表を右にスクロールする。TCP `8080` のうち、**Source** が `DbSg` のID、**Description** が `JDU-P5-exercise` の行を確認し、**Edit inbound rules** を押す。',
            'На вкладке **Inbound rules** прокрутите таблицу вправо. Среди правил для TCP `8080` найдите строку с идентификатором `DbSg` в **Source** и `JDU-P5-exercise` в **Description**. Нажмите **Edit inbound rules**.',
            '**Inbound rules** varag‘ida jadvalni o‘ngga suring. TCP `8080` qoidalari orasidan **Source** ustunida `DbSg` ID raqami, **Description** ustunida `JDU-P5-exercise` yozilgan qatorni toping. **Edit inbound rules** ni bosing.',
        )[lang], '',
        *screen('web-source', T(
            'DBからの受信ルールとEdit inbound rulesボタン',
            'Входящее правило для сервера БД и кнопка Edit inbound rules',
            'DB serverdan kirish qoidasi va Edit inbound rules tugmasi',
        )),
        T(
            '編集画面で **Description** が `JDU-P5-exercise` のルールを探し、そのルールだけ **Delete** を押し、画面下の **Save rules** で保存する。',
            'На странице редактирования найдите правило с `JDU-P5-exercise` в поле **Description**. Нажмите **Delete** только у этого правила, затем **Save rules** внизу страницы.',
            'Tahrirlash oynasida **Description** maydonida `JDU-P5-exercise` yozilgan qoidani toping. Faqat shu qoida uchun **Delete** ni, so‘ng sahifa pastidagi **Save rules** ni bosing.',
        )[lang], '',
        *screen('web-delete', T(
            'JDU-P5-exerciseのポート、送信元、説明欄とDeleteボタン',
            'Порт, источник, описание и кнопка Delete для JDU-P5-exercise',
            'JDU-P5-exercise qoidasi uchun port, manba, tavsif va Delete tugmasi',
        )),
        *expected(T(
            '画面上部に緑色の完了メッセージが出る。`WebSg` の **Inbound rules** から `JDU-P5-exercise` の行が消える。同じTCP 8080でも、踏み台サーバー（`BastionSg`）からの受信を許可する行は残っている。',
            'Вверху появится зелёное сообщение об успешном сохранении. На вкладке **Inbound rules** группы `WebSg` исчезнет строка `JDU-P5-exercise`. Правило для бастиона (`BastionSg`) на том же порту TCP 8080 останется.',
            'Sahifaning yuqorisida o‘zgarishlar saqlangani haqida yashil xabar chiqadi. `WebSg` guruhining **Inbound rules** varag‘idan `JDU-P5-exercise` qatori yo‘qoladi. Xuddi shu TCP 8080 portiga Bastion serverdan (`BastionSg`) ulanishga ruxsat beruvchi qoida qoladi.',
        )),
        *screen('web-result', T(
            '保存後のWebSg。TCP 8080の受信は踏み台からの1行だけが残る。',
            'WebSg после сохранения. Для TCP 8080 осталось только правило для бастиона.',
            'Saqlangan WebSg qoidalari. TCP 8080 uchun faqat Bastion serverdan kirish qoidasi qoldi.',
        )),
        *step(4, T('DBサーバーの端末で、削除後の結果を比べる',
                   'Сравните результаты после удаления правила в терминале сервера БД',
                   'Qoida o‘chirilgach, DB server terminalida natijalarni solishtiring')),
        *sg_image(4, lang),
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
        *sg_image(5, lang),
        T(
            'EC2に戻り、手順1と同じようにDBサーバーの **DbSg** を開く。**Outbound rules** タブで **Edit outbound rules** を押す。',
            'Вернитесь в EC2 и откройте **DbSg** сервера БД, как на шаге 1. На вкладке **Outbound rules** нажмите **Edit outbound rules**.',
            'EC2 oynasiga qayting va 1-qadamdagi kabi DB serverning **DbSg** guruhini oching. **Outbound rules** varag‘ida **Edit outbound rules** ni bosing.',
        )[lang], '',
        *screen('egress-rules', T(
            'DbSgの送信ルール一覧。WebSg宛ての8080番と編集ボタン。',
            'Исходящие правила DbSg. Порт 8080 для WebSg и кнопка редактирования.',
            'DbSg chiqish qoidalari. WebSg uchun 8080-port va tahrirlash tugmasi.',
        )),
        T(
            '**Description** が `JDU-P5-exercise` のルールを探す。**Destination** が `WebSg` のID、**Port range** が `8080` であることを確認し、このルールの **Delete** を押す。',
            'Найдите правило с `JDU-P5-exercise` в поле **Description**. Проверьте идентификатор `WebSg` в **Destination** и порт `8080` в **Port range**. Нажмите **Delete** у этого правила.',
            '**Description** maydonida `JDU-P5-exercise` yozilgan qoidani toping. **Destination** maydonida `WebSg` ID raqami, **Port range** maydonida `8080` ko‘rsatilganini tekshiring. Shu qoida uchun **Delete** ni bosing.',
        )[lang], '',
        *screen('egress-delete', T(
            'WebSg宛ての送信ルールと、そのルールのDeleteボタン。',
            'Исходящее правило для WebSg и кнопка Delete для этого правила.',
            'WebSg ga chiqish qoidasi va shu qoida uchun Delete tugmasi.',
        )),
        T('画面下の **Save rules** を押す。', 'Внизу страницы нажмите **Save rules**.',
          'Sahifa pastidagi **Save rules** ni bosing.')[lang], '',
        *screen('egress-save', T(
            '送信ルールの変更を保存するSave rulesボタン。',
            'Кнопка Save rules для сохранения изменений.',
            'O‘zgarishlarni saqlash uchun Save rules tugmasi.',
        )),
        *expected(T(
            '`DbSg` の **Outbound rules** からも `JDU-P5-exercise` の行が消える。これでDBサーバーの送信側とWebサーバーの受信側の両方から、不要な許可を削除できた。',
            'Строка `JDU-P5-exercise` исчезнет и из **Outbound rules** группы `DbSg`. Лишнее разрешение удалено с обеих сторон — на выходе с сервера БД и на входе веб-сервера.',
            '`DbSg` guruhining **Outbound rules** varag‘idan ham `JDU-P5-exercise` qatori yo‘qoladi. Endi DB serverdagi chiqish va Web serverdagi kirish uchun keraksiz ruxsatlar olib tashlandi.',
        )),
        *screen('egress-result', T(
            '保存完了の通知と、JDU-P5-exerciseが消えたDbSgの送信ルール一覧。',
            'Сообщение об успешном сохранении. В списке исходящих правил DbSg больше нет JDU-P5-exercise.',
            'Saqlash tugagani haqidagi xabar. DbSg chiqish qoidalari ro‘yxatida JDU-P5-exercise endi yo‘q.',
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
        T(
            'P4.3で設定したDBサーバーの `pg_hba.conf` が接続ルールの編集先。DBサーバーのSession Managerで下のコマンドを実行する。コメント記号 `#` のない行に、練習用DB `jdu_catalog_practice`、ロール `catalog_practice_app`、WebサーバーのIP `10.20.1.20/32`、認証方式 `scram-sha-256` が並ぶことを確認する。接続後のSQL権限はP5.6でDBサーバーの `psql` から設定した。`arwd` はP6.1、構築用ロールの `Cannot login` はP6.2の結果で確認する。',
            'Правила подключения меняются в файле `pg_hba.conf`, который вы настроили в P4.3. Выполните команду ниже в Session Manager сервера БД. Найдите строку без `#`, где указаны БД `jdu_catalog_practice`, роль `catalog_practice_app`, IP веб-сервера `10.20.1.20/32` и метод `scram-sha-256`. Права на SQL после подключения вы задали в P5.6 через `psql` сервера БД. Проверьте `arwd` по выводу P6.1 и `Cannot login` у роли настройки по выводу P6.2.',
            'Ulanish qoidalari P4.3 da sozlangan DB serverdagi `pg_hba.conf` faylida tahrirlanadi. DB server Session Manager terminalida quyidagi buyruqni bajaring. `#` bilan boshlanmagan qatorda `jdu_catalog_practice` DB si, `catalog_practice_app` roli, Web serverning `10.20.1.20/32` IP manzili va `scram-sha-256` usuli borligini tekshiring. Ulanishdan keyingi SQL huquqlari P5.6 da DB serverdagi `psql` orqali berilgan. `arwd` ni P6.1 natijasidan, sozlash rolining `Cannot login` holatini P6.2 natijasidan tekshiring.',
        )[lang], '',
        '```bash', 'sudo grep -n catalog_practice_app /etc/postgresql/16/main/pg_hba.conf', '```', '',
        '#### P6.8 ' + T('SG変更後も踏み台から管理画面を使えることを確認する',
                         'Проверьте доступ к панели управления с бастиона после изменения SG',
                         'SG o‘zgargach, bastiondan boshqaruv sahifasiga kirishni tekshiring')[lang], '',
        *execution_environment(('gui',), lang),
        *step_image(8, lang),
        T(
            'P6.5で残した踏み台からの接続を確かめる。踏み台のFirefoxで `http://admin.lab.test:8080/admin/` を開き、P5.5で作った `practice_admin` でログインする。**備品** を開く。',
            'Проверьте доступ с бастиона, который вы сохранили в P6.5. В Firefox на бастионе откройте `http://admin.lab.test:8080/admin/` и войдите как `practice_admin` из P5.5. Откройте список оборудования.',
            'P6.5 da saqlab qolgan bastion ulanishini tekshiring. Bastiondagi Firefox da `http://admin.lab.test:8080/admin/` sahifasini oching va P5.5 da yaratgan `practice_admin` hisobingiz bilan kiring. Jihozlar ro‘yxatini oching.',
        )[lang], '',
        T(
            '一覧に公開の `Practice keyboard` と非公開の `Practice mouse` の両方があり、**追加** ボタンが表示される。備品コードをクリックして変更画面を開き、**削除** ボタンがあることを確認する。ボタンは押さずに一覧へ戻る。',
            'В списке видны опубликованная позиция `Practice keyboard`, скрытая позиция `Practice mouse` и кнопка добавления. Нажмите код позиции и найдите в форме редактирования кнопку удаления. Вернитесь к списку, не нажимая её.',
            'Ro‘yxatda ochiq `Practice keyboard`, yopiq `Practice mouse` va qo‘shish tugmasi ko‘rinadi. Jihoz kodini bosib, tahrirlash sahifasida o‘chirish tugmasini toping. Tugmani bosmasdan ro‘yxatga qayting.',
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
