# 学生Labのアップデート v1.2.2

備品管理アプリの公開一覧・ログイン・管理画面の上部で、日本語・ロシア語・ウズベク語を選べます。更新が完了したら、開いているアプリのページを再読み込みします。

P4.5・M4で、備品管理画面のパスワードは4文字以上で設定でき、このLabのDBパスワードと同じ値も使えます。`create_lab_admin` がパスワード入力後に止まった場合は、更新後にそのコマンドを再実行します。DjangoのDB接続にも4文字以上のDBパスワードを使用できます。P4.5の `check` が `ImproperlyConfigured` で止まった場合、更新後はその `check` から再開します。採点サイトには、連携済みLabの現在のバージョンと配布中の最新版が表示されます。

すでにLabを構築した人は、Learner Labを開始し、**学生用AWSのCloudShell（us-east-1）** を開きます。WebサーバーのSSM端末とは別の画面です。

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/tags/v1.2.2/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" student-update
```

複数のLabが表示されたら、採点サイトと連携しているLabを選びます。`Complete: v1.2.2` が表示されたら、採点サイトの課題一覧を再読み込みします。Lab、パスワード、備品の登録内容、成績はそのまま使えます。新しくLabを作る人は通常の初回構築手順を使います。

既存Labで教師の一覧にメールアドレスがまだ出ていない場合は、採点サイトからいったんログアウトし、連携済みの学内Googleアカウントで入り直します。

## Русский

Публичный список, экран входа и панель управления теперь доступны на японском, русском и узбекском. После обновления перезагрузите открытую страницу и выберите язык вверху.

После обновления v1.2.2 в P4.5 и M4 пароль для панели управления может содержать от четырёх символов и совпадать с паролем БД этого Lab. Если `create_lab_admin` завершилась ошибкой после ввода пароля, повторите эту команду после обновления. Django также принимает пароли БД длиной от четырёх символов в P4.5 и M4. Если команда `check` в P4.5 завершилась с ошибкой `ImproperlyConfigured`, повторите её после обновления. На странице заданий видны установленная и актуальная версии Lab.

Если Lab уже создан, запустите Learner Lab и выполните команду из блока выше в **AWS CloudShell студента (us-east-1)**. При наличии нескольких Lab выберите тот, который связан со страницей оценок. После `Complete: v1.2.2` обновите страницу заданий. Существующие данные, пароли и оценки сохраняются. Для новой среды используйте обычную первоначальную установку.

Если преподаватель ещё не видит ваш адрес, выйдите со страницы оценок и войдите снова под тем же связанным университетским аккаунтом Google.

## O‘zbekcha

Ochiq ro‘yxat, kirish va boshqaruv sahifalarida yapon, rus yoki o‘zbek tilini tanlash mumkin. Yangilagach, ilova sahifasini qayta yuklang va yuqoridan tilni tanlang.

v1.2.2 dan boshlab P4.5 va M4 da boshqaruv sahifasi uchun kamida to‘rt belgili parol qo‘yish mumkin. Bu Labning DB paroli bilan bir xil bo‘lishi mumkin. Parol kiritilgandan keyin `create_lab_admin` buyrug‘i to‘xtagan bo‘lsa, uni yangilashdan keyin qayta bajaring. Django ham P4.5 va M4 da kamida to‘rt belgili DB parollarini qabul qiladi. P4.5 dagi `check` buyrug‘i `ImproperlyConfigured` bilan to‘xtagan bo‘lsa, yangilashdan keyin shu buyruqni qayta bajaring. Topshiriqlar sahifasida Labning o‘rnatilgan va so‘nggi versiyalari ko‘rsatiladi.

Lab oldin yaratilgan bo‘lsa, Learner Labni ishga tushiring va yuqoridagi buyruqni **talabaning AWS CloudShell muhitida (us-east-1)** bajaring. Bir nechta Lab bo‘lsa, baholash sahifasiga bog‘langanini tanlang. `Complete: v1.2.2` chiqqach, topshiriqlar sahifasini yangilang. Mavjud ma’lumotlar, parollar va ballar saqlanadi. Yangi Lab uchun dastlabki o‘rnatish tartibidan foydalaning.

O‘qituvchi e-pochtangizni hali ko‘rmasa, baholash sahifasidan chiqib, bog‘langan universitet Google hisobi bilan qayta kiring.
