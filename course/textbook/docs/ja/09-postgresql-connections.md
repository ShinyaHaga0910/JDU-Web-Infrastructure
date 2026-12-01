# 第9章 DBのセキュリティ設定

<!-- jdu:top:start -->
**日本語** · [O‘zbekcha](../uz/09-postgresql-connections.md) · [Русский](../ru/09-postgresql-connections.md)
<!-- jdu:top:end -->

## この章で分かること

備品管理アプリは、WebサーバーからDBサーバーへ接続し、備品を読むSQLや、追加・変更するSQLを送る。その接続を誰に許し、どのデータにどの操作を許すかを決める必要がある。

本章では、PostgreSQL 16を使ってDBのセキュリティ設定を学ぶ。まず保護する対象であるDB・スキーマ・表を区別し、次にOSユーザーとDBロール、所有者と操作権限を理解する。そのうえで、Webサーバーからの接続を許可する設定ファイルと、設定の反映・接続確認を説明する。

## 9.1 PostgreSQLが管理するDB・スキーマ・表

### 権限を設定する対象を、内側へ順に見る

**DBサーバー**は、Ubuntu OSが動くコンピューターである。その中で、DBMSの**PostgreSQL**がプロセスとして動き、クライアントから届いたSQLを処理する。

PostgreSQLは、一つ以上の**データベース**を管理する。今回の構成では、練習用の`jdu_catalog_practice`と、課題用の`jdu_catalog`を使う。接続する際にDB名を指定し、そのDBのデータを操作する。

DBの中には、表などの名前を整理する**スキーマ**がある。スキーマは、複数の表などをまとめる区画である。例えば、`public`というスキーマの中に、備品の`catalog_item`表を置ける。一つ一つの表には、C8で学んだ行と列があり、データが記録される。[DB・スキーマ・表の関係](https://www.postgresql.org/docs/16/ddl-schemas.html)

![DBサーバーのUbuntu OS内で動くPostgreSQLが練習用と課題用のDBを管理し、それぞれのDB内のpublicスキーマに備品表と管理操作の記録表を置く関係。](../../assets/figures/ch09-fig01-objects.png)

**図9-1 DBサーバー、PostgreSQL、DB、スキーマ、表の関係。** 表まで用意した後の構成を示し、主な2表を描いている。`public.catalog_item`は「publicスキーマ内のcatalog_item表」という指定である。publicは区画の名前で、ネットワークの公開範囲は9.4以降の設定で扱う。

DBへの接続、スキーマの利用、表の読み取りは、それぞれ設定する対象が異なる。9.3では、この三つの枠に対応する権限を説明する。表の所有者や権限を指定するときも、どのDBの、どのスキーマにある、どの表なのかを見分ける必要がある。

### 演習で表示される16/mainの意味

PostgreSQLでは、一組のデータベース群と、それらに共通するDBロールなどを管理する単位を**データベースクラスター**という。図9-1の二つのDBは、同じ管理単位に含まれる。

今回のUbuntu OS上では、バージョン16のPostgreSQLの管理単位に`main`という名前が付く。`pg_lsclusters`では、バージョンが16、名前がmainであること、ポート、稼働状態、データの保存先を確認する。`16/main`はこの組を表す。

このPostgreSQLをOS上で起動・停止するサービス名が`postgresql@16-main`である。サービスや設定ファイルの場所に16とmainが出てくるのは、このPostgreSQLを指定するためである。

## 9.2 OSユーザーとDBユーザーを分けて考える

### 1. Ubuntu OSが管理するOSユーザー

OSユーザーは、サーバーにあるファイルやプロセスを、どの権限で操作するかを決めるための利用者である。DBサーバーの設定ファイルの編集や、サービスの再起動もOS上の操作になる。

| OSユーザー | このサーバーでの使い方 |
| --- | --- |
| `ssm-user` | Session Managerの端末で作業し、許可された管理操作ではsudoを使う |
| `root` | 設定ファイルの編集やサービス管理など、OSの広い管理権限を持つ |
| `postgres` | PostgreSQLのプロセスを動かし、データファイルなどを扱うためのOSユーザー |

### 2. PostgreSQLが管理するDBロール

**DBロール**は、PostgreSQLの中で接続やデータ操作の権限を管理する単位である。接続できる属性を持つロールを、DBユーザーとして利用する。DBロールは同じPostgreSQLの管理単位で共有され、各DBで何を許可するかを別に設定する。[DBロール](https://www.postgresql.org/docs/16/database-roles.html)

| DBロール | PostgreSQLの中での使い方 |
| --- | --- |
| `postgres` | DBやロールの作成、権限の設定などを行うDBの管理ロール |
| `catalog_practice_app` | 練習用DBへ接続する際に使うアプリ用ロール |
| `catalog_app` | 課題用DBへ接続する際に使うアプリ用ロール |

![同じDBサーバーのUbuntu OSが管理するOSユーザーと、PostgreSQLが管理するDBロールを別の枠に示し、OSユーザーpostgresの権限でPostgreSQLのプロセスが動く関係。](../../assets/figures/ch09-fig02-identities.png)

**図9-2 OSユーザーとDBロールの管理場所。** OSのpostgresとDBロールのpostgresは、名前が同じでも別々の利用者である。前者はOSのファイルやプロセスの権限、後者はPostgreSQL内の権限に使う。

例えば、WebサーバーでOSユーザー`ssm-user`がpsqlを起動し、`-U catalog_practice_app`を指定して接続できる。この場合、SQLの実行者として扱われるのは、DBロールのcatalog_practice_appである。WebサーバーのOSユーザーを、DBサーバーにも同じ名前で作る必要はない。

### LOGINとSUPERUSERは、ロールに設定する属性

`LOGIN`と`SUPERUSER`は、DBロールの性質を指定する**属性**の名前である。これらの名前のユーザーが用意されているという意味ではない。[ロールの属性](https://www.postgresql.org/docs/16/role-attributes.html)

- **LOGIN / NOLOGIN：** そのロール名を使ってDBへ直接接続できるかを決める。LOGINであっても、実際に接続するには認証や接続先DBの条件を満たす必要がある。
- **SUPERUSER / NOSUPERUSER：** PostgreSQL内で、ログインの可否を除く権限チェックを迂回できる管理者にするかを決める。アプリ用ロールにはNOSUPERUSERを使い、必要な操作だけを許可する。

例えば、ロールを作るSQLの次の部分は、この二つの属性を指定している。

```sql
CREATE ROLE catalog_practice_app LOGIN NOSUPERUSER;
```

これは「catalog_practice_appという名前のロールを作り、その名前で接続できるようにする。ただしDBのスーパーユーザーにはしない」という意味である。

`CREATE ROLE`でこの二つの属性を省略すると、既定はNOLOGINとNOSUPERUSERになる。`CREATE USER`という書き方ではLOGINが含まれる。ロール名と属性を分けて読むことが大切である。

なお、備品管理アプリの画面でログインする利用者も、DBロールとは別である。アプリの利用者が画面を操作すると、アプリが自分に設定されたDBロールを使ってDBへ接続する。

## 9.3 DBロールを所有者にすることと、操作を許可すること

### 所有者は、DBの中の対象ごとに決める

DB、スキーマ、表などには、**所有者となるDBロール**を登録する。所有者は、その対象の構造の変更や削除などを行える管理主体である。通常は、その対象を作ったDBロールが所有者になる。[所有者と操作権限](https://www.postgresql.org/docs/16/ddl-priv.html)

これはOSのファイルの所有者とは別の仕組みである。DB・スキーマ・表にはそれぞれ所有者があり、例えば、DBの所有者と、その中の表の所有者を別のDBロールにすることもできる。

今回の練習では、DBとpublicスキーマの所有者に`catalog_practice_setup`というDBロールを使う。後半で用意する表もこのロールで準備する。一方、アプリが接続するときは`catalog_practice_app`を使い、必要な操作の権限を与える。

### Webアプリは、設定されたDBロールとして接続する

Webサーバー上のアプリには、DBの接続先、DB名、DBロール名、パスワードなどを設定する。PostgreSQLは、そのDBロールの資格で接続を認証し、送られたSQLの操作権限を確認する。

Webアプリのプロセスを動かすOSユーザーと、このDBロールは別である。今回のアプリはWebサーバー上のOSユーザー`catalog`で動くが、DBサーバーへの接続ではアプリ用のDBロールを指定する。通信を受け付けるために、DBサーバー上で接続元のOSユーザーへ切り替える仕組みではない。

![WebサーバーのOSユーザーcatalogで動くアプリがDBロールcatalog_practice_appとして接続し、PostgreSQLがそのロールへ許可された操作を確認する。表の所有者catalog_practice_setupは別のDBロールとして示す。](../../assets/figures/ch09-fig03-owner-privileges.png)

**図9-3 アプリの実行者、DB接続の実行者、表の所有者。** DB側でSQLの権限を確認するのは、接続に使ったDBロールである。表の所有者になることと、その表を読む許可を得ることを分けて考える。

### 所有者以外のロールにも、必要な操作を許可できる

**GRANT**は権限を与え、**REVOKE**は与えた権限を取り除くSQLである。所有者以外にも、表を読む、行を追加する、行を変更するといった操作を許可できる。

DBへ接続して表を読む場合、次の三つの対象を区別する。

- **DBへのCONNECT：** 指定のデータベースへ接続する許可。
- **スキーマへのUSAGE：** そのスキーマ内にある表などを参照して利用するための許可。
- **表へのSELECT：** その表のデータを読み取る許可。

**説明用SQL：図9-1の備品表が準備された状態で、読み取りに必要な権限を与える。**

```sql
GRANT CONNECT ON DATABASE jdu_catalog_practice TO catalog_practice_app;
GRANT USAGE ON SCHEMA public TO catalog_practice_app;
GRANT SELECT ON TABLE public.catalog_item TO catalog_practice_app;
```

最初はDB、次はスキーマ、最後は表を指定している。この許可により表を読むことができても、catalog_practice_appが表の所有者へ変わるわけではない。備品の追加や変更を行う機能には、INSERTやUPDATEなど、その操作に対応する権限も必要になる。[GRANTの対象と権限](https://www.postgresql.org/docs/16/sql-grant.html)

GRANTを実行しても、付与済みのほかの権限はそのまま残る。読み取りだけに制限したい場合は、既存の許可も確認してREVOKEで整理する。アプリの機能に必要な権限の具体的な設計は、第12章で扱う。

## 9.4 Webサーバーからの接続とSQLを、どこで制限するか

接続先を名前で指定すると、Webサーバーは内部DNSからDBサーバーのIPアドレス`10.20.2.20`を取得する。練習では`practice-db.lab.test`、課題では`db.lab.test`という名前を使う。その後、TCPでDBサーバーの5432番ポートへ接続する。

この通信では、制御する場所ごとに設定が分かれている。図9-4の①〜④に対応させて見ていこう。

![AWSのSG、DBサーバー内のPostgreSQLの待受、HBAによる認証、DB・スキーマ・表の権限という四つの制御点を、WebサーバーからDBサーバーへの構成図に矢印付き吹き出しで示す。](../../assets/figures/ch09-fig04-security.png)

**図9-4 セキュリティ設定が働く場所。** 吹き出しの矢印は、その設定が制御する境界や対象を指す。①はAWS、②〜④はDBサーバーのPostgreSQL側で制御する。

### ① SGで、サーバー間の通信を制限する

DBサーバーに関連付けたSG（AWSのSecurity Group）で、WebサーバーからDBサーバーの5432番ポートへの通信を許可する。これはAWS側のネットワーク設定である。どのDBロールでSQLを実行するかの判断は、PostgreSQL側で行う。

### ② PostgreSQLが接続を受け付けるIP・ポートを決める

PostgreSQL自身が、`10.20.2.20`の5432番ポートで接続を待ち受ける。`listen_addresses`はDBサーバー自身の待受IP、`port`は待受ポートを決める。接続してくるWebサーバーのIPは、次の③で扱う。[待受設定](https://www.postgresql.org/docs/16/runtime-config-connection.html)

### ③ 接続元・DB・DBロールを照合して認証する

PostgreSQLは、送信元のIP、接続したいDB名、指定されたDBロールなどを`pg_hba.conf`のルールと照合する。一致したルールに従い、パスワード認証などを行う。ルールで許されない接続や、認証に失敗した接続を拒否する。

### ④ DB・スキーマ・表の操作権限を確認する

PostgreSQLは、接続するDBへのCONNECT権限や、SQLで使うスキーマ・表の権限も確認する。パスワードが正しくても、必要な表のSELECT権限がなければ、その表を読むSQLは実行できない。

①の設定はAWSで、②・③は次節のPostgreSQL設定ファイルで、④は9.3のGRANT・REVOKEなどのSQLで扱う。これらを組み合わせ、Webサーバーから必要なDBへ接続し、必要な操作だけを実行できるようにする。

## 9.5 PostgreSQLの設定ファイルへ記載し、反映する

9.4では制御する場所を説明した。ここでは、そのうち②の待受と③の認証を、どのファイルへ書き、どう反映するかを説明する。

設定ファイルはDBサーバー内に保存する。内容を読み、その内容に従って動くのは**PostgreSQL**である。OS上の管理コマンドは、ファイルの編集やPostgreSQLの再起動などに使う。

| 設定ファイル | 決めること | 図9-4との対応 |
| --- | --- | --- |
| `postgresql.conf` | PostgreSQLが動作する際の設定。今回扱うのは待受IP、ポート、パスワード情報の保存方式など | ②の待受 |
| `pg_hba.conf` | 接続方法、送信元、DB、DBロールに応じた許可・認証方式 | ③の接続条件と認証 |

### PostgreSQLの待受をpostgresql.confに書く

今回のファイルは`/etc/postgresql/16/main/postgresql.conf`である。例えば、次の設定を使う。

```text
listen_addresses = '10.20.2.20'
port = 5432
password_encryption = 'scram-sha-256'
```

上の二行は、DBサーバーの内部IPと、そこで受け付けるポートを指定する。最後の行は、新しく設定するパスワード情報の保存方式を指定する。以前のパスワード情報が、この一行の変更だけで自動的に書き換わるわけではない。

### 接続条件と認証方式をpg_hba.confに書く

今回のファイルは`/etc/postgresql/16/main/pg_hba.conf`である。HBAは**Host-Based Authentication**の略で、接続してきた相手の認証を扱う。

次は、P3で使うルールのうち、Webサーバーからアプリ用ロールで接続する一行である。

```text
host jdu_catalog_practice catalog_practice_app 10.20.1.20/32 scram-sha-256
```

左から、次のように読む。

- `host`：TCP/IPによる接続を扱う。
- `jdu_catalog_practice`：接続先として許すDB名。
- `catalog_practice_app`：接続に使うDBロール名。
- `10.20.1.20/32`：送信元として許すWebサーバー一台のIP。
- `scram-sha-256`：この接続で使うパスワード認証方式。

`listen_addresses`の`10.20.2.20`はDBサーバー自身のIPであり、HBAの`10.20.1.20/32`は接続してくるWebサーバーのIPである。どちらのサーバーの値を設定しているのかを区別しよう。

HBAは上から読み、**最初に接続条件が一致した行**を使う。その行で認証が失敗すると、そこで接続を拒否する。下の別の行で認証を試し直す方式ではない。どの行にも一致しなければ接続を拒否し、認証方式に`reject`を指定した行も、その条件に合う接続を拒否する。[HBAの照合](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)

DBサーバー内で行う管理接続には、次のような行も使う。

```text
local all postgres peer
```

`local`は、同じDBサーバー内のUnixソケットによる接続を扱う。`peer`は、OSから取得した利用者名を照合する認証方式である。この例では、OSユーザーpostgresで起動したpsqlから、DBロールpostgresとして接続する。OSとDBの同名の利用者を対応させられるのは、この認証ルールを選んでいるためである。WebサーバーからのTCP接続には、先ほどのhost行とパスワード認証を使う。[peer認証](https://www.postgresql.org/docs/16/auth-peer.html)

### ファイルを保存した後、PostgreSQLに読み直させる

ファイルを編集して保存することと、動作中のPostgreSQLが設定を読み直すことは別の操作である。`listen_addresses`と`port`は、PostgreSQLの再起動で反映する。

**実行場所：DBサーバーのOS端末。**

```bash
sudo systemctl restart postgresql@16-main
systemctl is-active postgresql@16-main
```

最初の行で、Ubuntu OSのsystemdを通じてPostgreSQLを再起動する。起動したPostgreSQLが設定ファイルを読み、変更した待受などを使う。次の行で、起動状態が`active`であることを確認する。

HBAだけを変更した場合は、サービスを停止せず`sudo systemctl reload postgresql@16-main`で再読込する方法もある。P3では待受設定も変更するため、両方のファイルを保存した後に再起動する。[設定の読込と再起動が必要な項目](https://www.postgresql.org/docs/16/config-setting.html)

### 接続先とDBロールを、Webサーバーから確認する

反映後はWebサーバー側でpsqlを起動し、設定した接続先・DB・DBロールで接続できるかを確かめる。

**実行場所：WebサーバーのOS端末。**

```bash
psql -h practice-db.lab.test -p 5432 \
  -U catalog_practice_app -d jdu_catalog_practice -W
```

`-h`は接続先、`-p`はポート、`-U`はDBロール、`-d`はDB名を指定する。`-W`はパスワード入力を求めるオプションである。入力したパスワードの文字は、画面に表示されない。

**実行場所：接続後のpsql内。**

```sql
SELECT current_database(), current_user;
```

**表示例：練習用DBとロールで接続した場合。**

```text
   current_database   |     current_user
----------------------+----------------------
 jdu_catalog_practice | catalog_practice_app
(1 row)
```

この結果は、SQLを実行しているDB名とDBロールを示す。OSのユーザー名や、備品管理アプリの画面にログインした利用者名とは区別する。課題用ではDB名を`jdu_catalog`、DBロールを`catalog_app`に対応させる。

## 章末問題

### 問1

publicスキーマとcatalog_item表は、どのような関係か。

### 問2

OSユーザーpostgresとDBロールpostgresは、何を管理するための利用者か。

### 問3

LOGINとSUPERUSERはユーザー名か。LOGINがあるアプリ用ロールに、SUPERUSERも付ける必要があるか。

### 問4

備品の表をアプリから読みたい。アプリ用のDBロールを、その表の所有者にしなければならないか。

### 問5

listen_addressesの10.20.2.20と、HBAの10.20.1.20/32は、それぞれどのサーバーのIPか。これらのファイルを読み、接続を制御するソフトウェアは何か。

### 問6

HBAで最初に一致した行のパスワード認証に失敗した。下の行で認証をやり直すか。また、認証に成功すれば、すべての表をUPDATEできるか。

## 章末解答

### 問1

スキーマは表などの名前を整理する区画であり、catalog_itemはpublicスキーマ内に置く表である。public.catalog_itemでその表を指定する。

### 問2

OSユーザーはUbuntu OSのファイルやプロセスの権限に使う。DBロールはPostgreSQL内のDBや表などへの権限に使う。名前が同じでも別に管理される。

### 問3

いずれもDBロールへ設定する属性である。LOGINはそのロール名で直接接続するための属性であり、SUPERUSERを付ける必要はない。アプリ用ロールはNOSUPERUSERとし、必要な操作の権限を個別に与える。

### 問4

所有者にする必要はない。接続先DBへのCONNECT、スキーマへのUSAGE、対象表へのSELECTなど、必要な権限を与えられる。表を読む権限と、構造変更なども行える所有者の権限は異なる。

### 問5

10.20.2.20は待ち受けるDBサーバー自身のIP、10.20.1.20/32は接続してくるWebサーバー一台のIPである。これらの設定を読むのはPostgreSQLであり、OS上の管理コマンドで再起動などを行って読み直させる。

### 問6

下の行で試し直すことはしない。認証に成功しても、各表で実行できる操作はDBロールに与えられた権限に従う。必要なUPDATE権限がなければ更新できない。

<!-- jdu:bottom:start -->
## 前後の教材

← [前のページ（C8）](08-databases-and-sql.md) · **C9** · [次のページ（P3）](../../../labs/docs/ja/p3.md) →

## 目次に戻る

[目次に戻る](../../../labs/README.md#教科書と演習を進める順番)
<!-- jdu:bottom:end -->

## 参考資料

確認日：2026-11-30。設定例はP3/M3と提供アプリの設定・SQLに照合した。表の構成図と権限の例は、後半で表まで準備された状態も含めて説明している。出力例は説明用であり、この改訂で取得した実機出力ではない。

- [DB・スキーマ・表](https://www.postgresql.org/docs/16/ddl-schemas.html)
- [DBロール](https://www.postgresql.org/docs/16/database-roles.html)
- [ロールの属性](https://www.postgresql.org/docs/16/role-attributes.html)
- [所有者と権限](https://www.postgresql.org/docs/16/ddl-priv.html)
- [GRANT](https://www.postgresql.org/docs/16/sql-grant.html)
- [待受設定](https://www.postgresql.org/docs/16/runtime-config-connection.html)
- [HBA](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)
- [peer認証](https://www.postgresql.org/docs/16/auth-peer.html)
- [設定の読込](https://www.postgresql.org/docs/16/config-setting.html)
- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [練習P3](../../../labs/docs/ja/p3.md)
