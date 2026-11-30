"""PostgreSQL editor instructions and real before/after screenshots for P3."""
from content import T

SCREENSHOTS = (
    'postgresql-connection-before', 'postgresql-connection-after',
    'postgresql-authentication-before', 'postgresql-authentication-after',
    'postgresql-hba-before', 'postgresql-hba-after',
)


def photo(name, caption, lang):
    return [f'![{caption[lang]}](../../assets/shared/{name}.png)', '', caption[lang], '']


def postgres_editor(step_id, source, lang):
    name = 'postgresql.conf' if step_id == 'P4.2' else 'pg_hba.conf'
    path = f'/etc/postgresql/16/main/{name}'
    out = ['```bash', '# 1. ' + T(
        '設定を間違えたときに戻せるよう、元ファイルのバックアップを作る。既存のバックアップは上書きしない。',
        'Создать резервную копию для возврата при ошибке; существующую копию не перезаписывать.',
        'Xato bo‘lsa tiklash uchun backup yarating; mavjud backup ustiga yozmang.')[lang],
        f'sudo cp -an {path} {path}.before-p4', '# 2. ' + T(
        f'待受とパスワードの設定を変更するため、{name}をnanoで開く。' if step_id == 'P4.2' else f'接続元と認証方式を設定するため、{name}をnanoで開く。',
        f'Открыть {name} в nano для настройки адреса, порта и паролей.' if step_id == 'P4.2' else f'Открыть {name} в nano для настройки источников и аутентификации.',
        f'Manzil, port va parol sozlamalari uchun {name} ni nano da oching.' if step_id == 'P4.2' else f'Manba va authentication sozlamalari uchun {name} ni nano da oching.')[lang],
        f'sudo nano {path}', '```', '']
    if step_id == 'P4.2':
        out += [T(
            '同じファイルの二つの場所を編集する。まず、下の3項目を確認する。行頭の `#` はコメントなので、設定として有効にする行では外す。既存の行を修正し、同じ項目を重複して追加しない。',
            'Измените два раздела одного файла. Ниже три нужных параметра. Начальный `#` означает комментарий: уберите его у включаемого параметра. Исправляйте существующие строки, не добавляя дубликатов.',
            'Bitta faylning ikki bo‘limini tahrirlang. Quyida kerakli uchta parametr bor. Qator boshidagi `#` comment hisoblanadi: parametrni yoqish uchun uni olib tashlang. Mavjud qatorlarni o‘zgartiring, takroriy parametr qo‘shmang.')[lang], '',
            T('**nanoに入力する内容**', '**Текст для ввода в nano**', '**nano da kiritiladigan matn**')[lang],
            '', '```text', source, '```', '',
            T('**1. Connection Settingsの下で、listen_addressesとportを設定する**',
              '**1. Под Connection Settings задайте listen_addresses и port**',
              '**1. Connection Settings ostida listen_addresses va port ni sozlang**')[lang], '',
            T('nanoの Ctrl+W で `Connection Settings` を検索する。その下の `#listen_addresses = \'localhost\'` を `listen_addresses = \'10.20.2.20\'` に変更する。`port = 5432` は同じ場所にあり、値は5432のままにする。行頭に `#` がある場合だけ外す。',
              'Найдите `Connection Settings` через Ctrl+W. Под ним замените `#listen_addresses = \'localhost\'` на `listen_addresses = \'10.20.2.20\'`. Параметр `port = 5432` находится рядом: оставьте 5432, убрав начальный `#`, если он есть.',
              'Ctrl+W bilan `Connection Settings` ni qidiring. Ostidagi `#listen_addresses = \'localhost\'` ni `listen_addresses = \'10.20.2.20\'` ga almashtiring. Yaqindagi `port = 5432` qiymatini 5432 holida qoldiring; boshida `#` bo‘lsa olib tashlang.')[lang], '']
        out += photo(SCREENSHOTS[0], T('変更前：Connection Settingsの下にある待受IPとポート。', 'До изменения: адрес и порт под Connection Settings.', 'Oldin: Connection Settings ostidagi manzil va port.'), lang)
        out += photo(SCREENSHOTS[1], T('変更後：listen_addressesをDBサーバーの内部IPへ変更し、portは5432とする。', 'После: listen_addresses — внутренний IP DB-сервера, port — 5432.', 'Keyin: listen_addresses — DB serverning ichki IP manzili, port — 5432.'), lang)
        out += [T('**2. Authenticationの下で、password_encryptionを設定する**',
                  '**2. Под Authentication задайте password_encryption**',
                  '**2. Authentication ostida password_encryption ni sozlang**')[lang], '',
                T('Ctrl+W で `password_encryption` を検索する。`# - Authentication -` というコメントの下にある行頭の `#` を外し、`password_encryption = \'scram-sha-256\'` とする。これは、今後設定するパスワード情報の保存方式を指定する。',
                  'Найдите `password_encryption` через Ctrl+W. Под комментарием `# - Authentication -` уберите начальный `#`, чтобы получить `password_encryption = \'scram-sha-256\'`. Это способ хранения сведений о задаваемых далее паролях.',
                  'Ctrl+W bilan `password_encryption` ni qidiring. `# - Authentication -` comment ostidagi boshlang‘ich `#` ni olib, `password_encryption = \'scram-sha-256\'` qiling. Bu keyin belgilanadigan parol ma’lumotlarini saqlash usulidir.')[lang], '']
        out += photo(SCREENSHOTS[2], T('変更前：Authenticationの下でpassword_encryptionがコメントになっている。', 'До: password_encryption под Authentication закомментирован.', 'Oldin: Authentication ostida password_encryption comment qilingan.'), lang)
        out += photo(SCREENSHOTS[3], T('変更後：行頭の#を外し、scram-sha-256を有効にする。', 'После: начальный # удалён, scram-sha-256 включён.', 'Keyin: qator boshidagi # olib tashlangan, scram-sha-256 yoqilgan.'), lang)
    else:
        out += [T(
            'Ctrl+W で `Database administrative login` を検索する。その直下の `local all postgres peer` を残し、通常の接続ルールを下の8行の順にそろえる。コメント行は残してよい。初期設定の127.0.0.1/32、::1/128、および `replication` を指定する接続ルールは削除し、下に別の許可ルールを残さない。',
            'Найдите `Database administrative login` через Ctrl+W. Сохраните строку `local all postgres peer` сразу под ним и приведите правила к восьми строкам ниже в указанном порядке. Комментарии можно оставить. Удалите начальные правила для 127.0.0.1/32, ::1/128 и `replication`; других разрешающих правил ниже не оставляйте.',
            'Ctrl+W bilan `Database administrative login` ni qidiring. Ostidagi `local all postgres peer` ni saqlang va qoidalarni quyidagi sakkiz qator tartibiga keltiring. Comment qatorlari qolishi mumkin. Boshlang‘ich 127.0.0.1/32, ::1/128 va `replication` qoidalarini o‘chiring; pastda boshqa ruxsat qoidalarini qoldirmang.')[lang], '']
        out += photo(SCREENSHOTS[4], T('変更前：Database administrative login以下に、localとhostの初期ルールがある。', 'До: под Database administrative login находятся начальные правила local и host.', 'Oldin: Database administrative login ostida local va host boshlang‘ich qoidalari bor.'), lang)
        out += [T('**nanoに入力する内容**', '**Текст для ввода в nano**', '**nano da kiritiladigan matn**')[lang], '', '```text', source, '```', '']
        out += photo(SCREENSHOTS[5], T(
            '変更後：管理用のlocalが1行、拒否するlocalが1行、許可するhostが4行、拒否するhostが2行の計8行。認証方式はscram-sha-256で、初期設定のreplication用3行も削除している。',
            'После: одна строка local для администрирования, одна запрещающая local, четыре разрешающие host и две запрещающие host — всего восемь. Метод — scram-sha-256; три начальные строки replication удалены.',
            'Keyin: boshqaruv uchun bitta local, bitta rad etuvchi local, to‘rtta ruxsat beruvchi host va ikkita rad etuvchi host — jami sakkiz qator. Usul — scram-sha-256; boshlang‘ich uchta replication qatori ham o‘chirilgan.'), lang)
        out += [T('**上から順に、接続の条件と照合する**', '**Как правила проверяются сверху вниз**', '**Qoidalar yuqoridan pastga qanday tekshiriladi**')[lang], '',
            T('PostgreSQLは、接続方法・DB名・DBロール・送信元が最初に一致した行を使う。認証に失敗しても、下の行でやり直さない。ここでは、次の接続を例に読む。',
              'PostgreSQL использует первую строку, подходящую по способу соединения, БД, роли и источнику. При неудачной аутентификации нижние строки не пробуются. Рассмотрим примеры.',
              'PostgreSQL ulanish usuli, DB, rol va manbaga birinchi mos kelgan qatorni ishlatadi. Authentication xato bo‘lsa pastdagi qatorda qayta urinmaydi. Quyidagi misollarni ko‘rib chiqing.')[lang], '',
            T('1. **DBサーバー内の管理接続。** `sudo -u postgres psql` を実行すると、同じサーバー内のpsqlからUnixソケットで接続するため `local` が対象になる。最初の行はDBロールpostgresを指定する接続に一致する。`peer` はOSから得たユーザー名とDBロール名を照合する方式で、この例ではOSユーザーpostgresをDBロールpostgresとして認証する。',
              '1. **Администрирование внутри DB-сервера.** `sudo -u postgres psql` подключается через Unix-сокет, поэтому подходит тип `local`. Первая строка соответствует роли БД postgres. Метод `peer` сверяет полученное от ОС имя пользователя с ролью БД: здесь пользователь ОС postgres проходит как роль БД postgres.',
              '1. **DB server ichidagi boshqaruv ulanishi.** `sudo -u postgres psql` shu serverdagi Unix socket orqali ulanadi, shuning uchun `local` tekshiriladi. Birinchi qator DB roli postgres ga mos. `peer` OS dan olingan user nomini DB roli bilan solishtiradi: bu misolda OS user postgres DB roli postgres sifatida tekshiriladi.')[lang], '',
            T('2. **ほかのDBロールによるサーバー内の接続。** 例えば同じDBサーバー内から `catalog_practice_app` でUnixソケット接続すると、最初のpostgres限定の行には一致せず、次の `local all all reject` で拒否される。先に一致したpostgresの管理接続が、この行で再び拒否されることはない。',
              '2. **Локальное соединение с другой ролью БД.** Например, Unix-сокет с ролью `catalog_practice_app` не подходит первой строке для postgres. Следующая строка `local all all reject` его отклоняет. Соединение postgres, уже совпавшее с первой строкой, повторно не проверяется.',
              '2. **Boshqa DB roli bilan server ichidagi ulanish.** Masalan, `catalog_practice_app` bilan Unix socket ulanishi birinchi postgres qatoriga mos kelmaydi va keyingi `local all all reject` da rad etiladi. Birinchi qatorga mos kelgan postgres ulanishi qayta tekshirilmaydi.')[lang], '',
            T('3. **Webサーバーからの接続。** `host` はTCP/IPの接続を表す。今回のWebサーバーからの通信も、インターネットからではなくVPC内のTCP接続である。送信元が `10.20.1.20`、DBが `jdu_catalog_practice`、ロールが `catalog_practice_app` なら、対応するhost行でSCRAMのパスワード認証を行う。ほかの3行も、それぞれ記載されたDBとロールの組み合わせを扱う。',
              '3. **Соединение от Web-сервера.** `host` означает TCP/IP. Здесь это соединение внутри VPC, а не из Интернета. Источник `10.20.1.20`, БД `jdu_catalog_practice` и роль `catalog_practice_app` выбирают соответствующую строку host с проверкой пароля SCRAM. Ещё три строки задают свои пары БД и ролей.',
              '3. **Web serverdan ulanish.** `host` TCP/IP ulanishini bildiradi. Bu mashqda Internetdan emas, VPC ichidan TCP ulanishi keladi. Manba `10.20.1.20`, DB `jdu_catalog_practice` va rol `catalog_practice_app` bo‘lsa, mos host qatorida SCRAM parol authentication bajariladi. Qolgan uchta qatorda ham o‘z DB va rol juftliklari berilgan.')[lang], '',
            T('4. **許可した組み合わせ以外のTCP接続。** 例えば踏み台サーバー `10.20.1.10` からの接続は、許可した4行の送信元と一致しない。末尾の `host all all 0.0.0.0/0 reject` でIPv4接続を拒否する。最後の `::/0` はIPv6接続を拒否する。`host` には同じサーバー内のTCP接続も含まれ、localとの違いは接続方式にある。',
              '4. **Остальные TCP-соединения.** Например, источник bastion `10.20.1.10` не подходит четырём разрешающим строкам. Строка `host all all 0.0.0.0/0 reject` отклоняет остальные IPv4-соединения, последняя `::/0` — IPv6. Тип `host` также включает TCP с того же сервера: отличие от local состоит в способе соединения.',
              '4. **Ruxsat berilgan juftliklardan boshqa TCP ulanishlari.** Masalan, bastion `10.20.1.10` manbasi to‘rtta ruxsat qatoriga mos kelmaydi. `host all all 0.0.0.0/0 reject` qolgan IPv4 ulanishlarini, oxirgi `::/0` esa IPv6 ulanishlarini rad etadi. Shu serverning o‘zidan kelgan TCP ham `host` bo‘ladi; local dan farqi ulanish usulidadir.')[lang], '',
            T('認証方式の綴りは **`scram-sha-256`**。`scream-sha-256` と書くと認証方式が不明となり、PostgreSQLを起動できない。',
              'Правильное написание — **`scram-sha-256`**. При `scream-sha-256` метод не распознаётся и PostgreSQL не запускается.',
              'To‘g‘ri yozilishi — **`scram-sha-256`**. `scream-sha-256` yozilsa usul tanilmaydi va PostgreSQL ishga tushmaydi.')[lang], '']
    return out + [T('編集後は Ctrl+O → Enter で保存し、Ctrl+X でnanoを閉じる。',
                    'Сохраните через Ctrl+O → Enter и закройте nano через Ctrl+X.',
                    'Ctrl+O → Enter bilan saqlang, Ctrl+X bilan nano ni yoping.')[lang], '']
