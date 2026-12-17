# 学生Labのアップデート v1.2.7

M3の項目4で、所有者と `catalog_app` の `public` スキーマ使用権限（`USAGE`）を確認します。v1.2.6からの更新では学生の採点Lambdaだけを更新します。

**v1.2.5以前から更新する場合**

P5・M5のSecurity Group演習用に、自分のLab内に2つの一時的なTCP経路を準備します。P5.5でDBからWebの8080番、M5で踏み台からDBの5432番を閉じます。各課題の中で、演習用の受信・送信ルールを削除してください。すでにP5・M5を終えた人も、更新後にこの2つの経路を閉じ、P5・M5を確認し直します。

採点の途中でページを閉じたときは、同じ課題の同じ確認ボタンをもう一度押してください。前回の採点が実行中なら進捗画面が開き、確認が終了していれば結果を回収します。この機能は、教師側の採点ポータルを更新した後に利用できます。

採点を途中で閉じるなどして処理が完了しなかった場合は、開始から25分が過ぎたあと、課題の確認をもう一度実行できます。前の採点が未完了なら、次の確認操作でその採点を終了し、保存済みの成績を保持します。v1.2.3から更新する場合、更新対象は学生側の採点Lambdaです。

備品管理アプリの公開一覧・ログイン・管理画面の上部で、日本語・ロシア語・ウズベク語を選べます。更新が完了したら、開いているアプリのページを再読み込みします。

備品の編集画面に **削除** が加わります。更新時には、構築済みの練習用・課題用DBでアプリ管理者と通常用DBロールに必要な削除権限を追加します。更新処理では備品を削除しません。前の結果が保存されている場合も、変更された権限はP5・M5で確認し直せます。

P4.5・M4で、備品管理画面のパスワードは4文字以上で設定でき、このLabのDBパスワードと同じ値も使えます。`create_lab_admin` がパスワード入力後に止まった場合は、更新後にそのコマンドを再実行します。DjangoのDB接続にも4文字以上のDBパスワードを使用できます。P4.5の `check` が `ImproperlyConfigured` で止まった場合、更新後はその `check` から再開します。採点サイトには、連携済みLabの現在のバージョンと配布中の最新版が表示されます。

すでにLabを構築した人は、Learner Labを開始し、**学生用AWSのCloudShell（us-east-1）** を開きます。WebサーバーのSSM端末とは別の画面です。

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" student-update &&
  bash "$setup" student-check
```

複数のLabが表示されたら、採点サイトと連携しているLabを選びます。`Complete: v1.2.7` が表示されたら、採点サイトの課題一覧を再読み込みします。Lab、パスワード、備品の登録内容、成績はそのまま使えます。新しくLabを作る人は通常の初回構築手順を使います。

授業で全員が更新する場合は、上のコマンドに続けて、同じCloudShellで以下を実行します。URLは教師から案内されたものに置き換えます。

```bash
bash "$setup" student-check --portal-url '教師から案内された採点URL'
```

表示されたリンクをブラウザで開き、学内Googleアカウントでログインします。教師側の一覧には、連携済みLabの学内メールアドレスと成績が表示されます。すでにログインしている場合は、課題一覧を開くと未保存のメールアドレスが補完されます。**初回登録**が表示された場合は、画面のコマンドを学生用CloudShellで実行し、出力された `jdu-link1.` から始まる連携コードを同じ画面に貼り付けて送信します。

課題一覧の **学生の演習環境のバージョン** で、現在の版とGitHubで配布中の最新版を確認できます。

## Русский

В пункте 4 задания M3 проверяются владелец и право `USAGE` роли `catalog_app` на схему `public`. При переходе с v1.2.6 обновляется только функция Lambda для проверки заданий.

**При обновлении с v1.2.5 или более ранней версии**

Обновление подготавливает два временных TCP-соединения внутри вашего Lab для практики с группами безопасности. В P5.5 закройте соединение с БД к порту 8080 веб-сервера. В M5 закройте соединение с бастиона к порту 5432 сервера БД. В каждом задании удалите временные входящее и исходящее правила. Если оба задания уже выполнены, закройте эти соединения после обновления и повторите проверку P5 и M5.

Если вы закрыли страницу во время проверки, нажмите ту же кнопку проверки в том же задании. Если проверка ещё выполняется, откроется экран её хода. Если проверка завершилась, портал получит её результат. Эта функция доступна после обновления портала преподавателем.

Если проверка не завершилась, например после закрытия страницы, запустите её снова через 25 минут после начала. Следующий запрос завершит предыдущую незавершённую проверку. Сохранённые оценки сохраняются. При обновлении с v1.2.3 обновляется функция Lambda для проверки в студенческом Lab.

Публичный список, экран входа и панель управления теперь доступны на японском, русском и узбекском. После обновления перезагрузите открытую страницу и выберите язык вверху.

На экране изменения записи появится кнопка **Удалить**. Обновление добавляет права удаления администратору приложения и рабочей роли БД в уже настроенных профилях. Записи оборудования при обновлении сохраняются. Новые права можно повторно проверить в P5 и M5.

После обновления v1.2.3 в P4.5 и M4 пароль для панели управления может содержать от четырёх символов и совпадать с паролем БД этого Lab. Если `create_lab_admin` завершилась ошибкой после ввода пароля, повторите эту команду после обновления. Django также принимает пароли БД длиной от четырёх символов в P4.5 и M4. Если команда `check` в P4.5 завершилась с ошибкой `ImproperlyConfigured`, повторите её после обновления. На странице заданий видны установленная и актуальная версии Lab.

Если Lab уже создан, запустите Learner Lab и выполните команду из блока выше в **AWS CloudShell студента (us-east-1)**. При наличии нескольких Lab выберите тот, который связан со страницей оценок. После `Complete: v1.2.7` обновите страницу заданий. Существующие данные, пароли и оценки сохраняются. Для новой среды используйте обычную первоначальную установку.

После обновления можно выполнить `bash "$setup" student-check --lang ru --portal-url 'Адрес портала от преподавателя'` в том же CloudShell. Подставьте адрес, полученный от преподавателя. Откройте выведенную ссылку и войдите в университетский аккаунт Google. Если аккаунт уже привязан к Lab, при открытии списка заданий недостающий адрес электронной почты появится у преподавателя рядом с оценкой. Если открылась страница **Первичная регистрация**, выполните её команду в студенческом CloudShell и отправьте код `jdu-link1.` с этой же страницы.

В разделе **Версия учебной среды студента** показаны установленная версия и актуальная версия, опубликованная на GitHub.

## O‘zbekcha

M3 topshirig‘ining 4-bandida sxema egasi va `catalog_app` rolining `public` sxemasidan foydalanish huquqi (`USAGE`) tekshiriladi. v1.2.6 dan yangilaganda faqat baholash uchun Lambda funksiyasi yangilanadi.

**v1.2.5 yoki undan oldingi versiyadan yangilaganda**

Yangilanish Security Group mashqi uchun Lab ichida ikkita vaqtinchalik TCP ulanish yo‘lini tayyorlaydi. P5.5 da DB dan Web serverning 8080 portiga ulanishni yoping. M5 da Bastiondan DB serverning 5432 portiga ulanishni yoping. Har bir topshiriqda tegishli vaqtinchalik kirish va chiqish qoidalarini o‘chiring. Ikkala topshiriq avval bajarilgan bo‘lsa, yangilashdan keyin bu yo‘llarni yoping va P5 hamda M5 ni qayta tekshiring.

Agar tekshiruv paytida sahifani yopgan bo‘lsangiz, o‘sha topshiriqdagi xuddi shu tekshirish tugmasini yana bosing. Tekshiruv davom etayotgan bo‘lsa, uning holati ko‘rsatiladi. Tekshiruv tugagan bo‘lsa, portal natijani oladi. Bu imkoniyat o‘qituvchi portalni yangilagandan so‘ng ishlaydi.

Agar tekshiruv tugallanmasa, masalan, sahifa yopilgan bo‘lsa, tekshiruv boshlanganidan 25 daqiqa o‘tgach uni qayta boshlang. Keyingi so‘rov oldingi tugallanmagan tekshiruvni yakunlaydi. Saqlangan ballar o‘zgarishsiz qoladi. v1.2.3 dan yangilanganda talaba Lab muhitidagi baholash uchun Lambda funksiyasi yangilanadi.

Ochiq ro‘yxat, kirish va boshqaruv sahifalarida yapon, rus yoki o‘zbek tilini tanlash mumkin. Yangilagach, ilova sahifasini qayta yuklang va yuqoridan tilni tanlang.

Jihozni tahrirlash oynasida **O‘chirish** tugmasi paydo bo‘ladi. Yangilash sozlangan profillarda ilova administratori va ishchi DB roliga o‘chirish huquqini qo‘shadi. Jihoz yozuvlari saqlanadi. Yangi huquqlarni P5 va M5 da qayta tekshirish mumkin.

v1.2.3 dan boshlab P4.5 va M4 da boshqaruv sahifasi uchun kamida to‘rt belgili parol qo‘yish mumkin. Bu Labning DB paroli bilan bir xil bo‘lishi mumkin. Parol kiritilgandan keyin `create_lab_admin` buyrug‘i to‘xtagan bo‘lsa, uni yangilashdan keyin qayta bajaring. Django ham P4.5 va M4 da kamida to‘rt belgili DB parollarini qabul qiladi. P4.5 dagi `check` buyrug‘i `ImproperlyConfigured` bilan to‘xtagan bo‘lsa, yangilashdan keyin shu buyruqni qayta bajaring. Topshiriqlar sahifasida Labning o‘rnatilgan va so‘nggi versiyalari ko‘rsatiladi.

Lab oldin yaratilgan bo‘lsa, Learner Labni ishga tushiring va yuqoridagi buyruqni **talabaning AWS CloudShell muhitida (us-east-1)** bajaring. Bir nechta Lab bo‘lsa, baholash sahifasiga bog‘langanini tanlang. `Complete: v1.2.7` chiqqach, topshiriqlar sahifasini yangilang. Mavjud ma’lumotlar, parollar va ballar saqlanadi. Yangi Lab uchun dastlabki o‘rnatish tartibidan foydalaning.

Yangilagandan so‘ng o‘sha CloudShell’da `bash "$setup" student-check --lang uz --portal-url 'O‘qituvchi bergan portal manzili'` buyrug‘ini bajarish mumkin. O‘qituvchi bergan manzilni kiriting. Chiqqan havolani oching va universitet Google hisobingiz bilan kiring. Hisob Lab muhitiga bog‘langan bo‘lsa, topshiriqlar ro‘yxatini ochganingizda o‘qituvchi ball yonida avval saqlanmagan e-pochta manzilingizni ko‘radi. **Birinchi ro‘yxatdan o‘tish** sahifasi ochilsa, undagi buyruqni talaba CloudShell’ida bajaring va `jdu-link1.` bilan boshlanuvchi kodni o‘sha sahifada yuboring.

**Talabaning amaliy mashg‘ulotlar muhiti versiyasi** bo‘limida o‘rnatilgan va GitHub’da e’lon qilingan so‘nggi versiya ko‘rsatiladi.
