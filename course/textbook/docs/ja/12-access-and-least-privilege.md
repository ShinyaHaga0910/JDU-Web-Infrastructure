# 第12章 公開範囲と最小権限

<!-- jdu:top:start -->
**日本語** · [O‘zbekcha](https://shinyahaga0910.github.io/JDU-Web-Infrastructure/uz-c12.html) · [Русский](https://shinyahaga0910.github.io/JDU-Web-Infrastructure/ru-c12.html)
<!-- jdu:top:end -->

## この章で分かること

備品管理アプリには、一般利用者が公開一覧を見る入口と、管理者が備品を閲覧・追加・変更・削除する入口がある。この使い分けを成立させるには、通信を許す範囲、アプリを動かすOSユーザー、DBで許す操作、管理画面で許す機能を、それぞれの場所で設定する必要がある。

権限が不足すれば、必要な機能が動かない。一方、必要以上の権限があると、不具合や攻撃によって不正な操作をされた場合に、被害が広がるおそれがある。本章では、何を許可し、どこで制限するかを、備品管理アプリの構成に沿って説明する。

## 12.1 アクセス制御を入れる場所

利用者PCからDBの備品データまでの間には、異なる役割のソフトウェアやサーバーがある。**多層防御**とは、ネットワーク、OS、アプリなど複数の層に制御を置き、一つの制御を通過しても次の層で操作を制限できるようにする考え方である。各層で、用途に必要な通信や操作だけを許す**最小権限**を適用することが、セキュリティの基本となる。

| 制御する場所 | 主に決めること |
| --- | --- |
| AWSのネットワーク（12.3） | どの接続元から、どのEC2の何番ポートへ通信を許すか |
| Webサーバー内のNginx（12.4） | 受け付ける入口とURL、アプリへ転送するリクエストを決める |
| OS（12.5） | どのOSユーザーがプロセスを動かし、ファイルを読み書きできるか |
| DBMS（PostgreSQL）（12.6） | 接続を認証し、DBロールごとに表などの操作を許可する |
| 備品管理アプリ（12.7） | 誰がログインし、備品の閲覧・追加・変更・削除をできるか |

![クライアントPC、AWS内のゲートウェイとVPC、踏み台・Web・DBサーバーを配置し、SG、Nginx、OS、アプリ、DBMSで制限する境界を、注釈から伸びる矢印の先端で示す。](../../assets/figures/ch12-fig01-boundaries.png)

**図12-1 通信経路と、アクセス制御を入れる場所。** Web利用とDB接続に関係する部分を示す。紫の枠はEC2に関連付けたSG（AWSのSecurity Group）である。紫の破線矢印は、注釈から制御する境界へ向かい、先端がその位置を示す。SGの注釈はSGの枠へ、Nginx・OS・アプリ・DBMSの注釈は、それぞれの受付や実行するプロセスの境界へ向けている。青・緑・茶の実線矢印は、利用する通信を示す。

SGは、関連付けたEC2へ届く通信や、そこから出る通信を制御する。例えば、Webサーバーの8080番ポートへの通信は踏み台サーバーからだけ許し、DBサーバーの5432番ポートへの通信はWebサーバーからだけ許す。[AWSのSecurity Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

通信が届いた後は、Nginxが入口とURLを判断し、アプリが利用者の認証や操作権限を判断する。DBへSQLが届けば、PostgreSQLがDBロールに許された操作かを判断する。

## 12.2 権限の設計について

権限を設計するときは、まず「誰が、何のために、どの操作を行うか」を決める。今回の一般利用者には公開された備品一覧を見てもらい、アプリの管理担当者には備品の閲覧・追加・変更・削除をしてもらう。ほかの利用者の権限は、このアプリの外で管理する。

次に、その機能を実現するために必要な権限を選ぶ。例えば、一覧を作るアプリには備品を読むSELECT、備品の追加にはINSERT、数量や保管場所の変更にはUPDATE、備品の削除にはDELETEが必要である。

権限が強いほど、不具合や不正な操作が起きたときに影響する範囲が広がる。

このように、必要な機能が成立する範囲で、権限を必要最低限に絞る考え方を**最小権限**という。用途と許可する操作を一組にして考える。

## 12.3 ネットワークで通信を必要最小限にする

AWSでは、**サブネットの経路**で通信がどこへ届くかを決め、**Security Group（SG）**で各EC2がどの通信を受信・送信できるかを決める。例えば、DBサーバーは非公開サブネットに置き、同じVPC内でもPostgreSQLへの接続元をWebサーバーに絞る。

### ① Security Groupで接続元・宛先・ポートを絞る

SGのルールには、TCPやUDP、ポート、接続元または宛先を指定する。外部からのRDPでは許可する回線のIP範囲（CIDR）を指定し、VPC内の通信では接続先・接続元のSGを指定する。例えばDB側のTCP 5432の受信はSG-Webだけを許し、Web側のTCP 5432の送信先もSG-DBに絞る。許可済みの通信への応答は、SGの**ステートフル**な動作で戻る。

| 用途 | 接続元 → 接続先 | 許可する通信 |
| --- | --- | --- |
| 公開ページの閲覧 | インターネット → Web | HTTP、TCP 80。外部IPv4から受信（`0.0.0.0/0`） |
| 踏み台へのリモート接続 | 許可された回線 → 踏み台 | RDP、TCP 3389。指定の送信元CIDRだけ |
| サーバーの内部管理 | 踏み台 → Web・DNS・DB・配布 | SSH、TCP 22。接続先ではSG-Bastionから受信 |
| 管理画面の利用 | 踏み台 → Web | HTTP、TCP 8080。Web側はSG-Bastionから受信 |
| 内部名の名前解決 | 踏み台・Web → DNS | DNS、UDP/TCP 53 |
| PostgreSQLへの接続 | Web → DB | TCP 5432。DB側はSG-Webから受信 |
| 授業用ファイルの取得 | 踏み台・Web・DNS・DB → 配布 | HTTP、TCP 80。配布サーバーへの内部通信 |
| Session Manager | 全5台のSSM Agent → SSMのVPCエンドポイント | HTTPS、TCP 443。各EC2からエンドポイントへ接続を開始 |
| 指定された採点先への通信 | 踏み台 → 指定の外部IPv4 | HTTPS、TCP 443。宛先は指定の1アドレス（`/32`） |

DB接続を一例に取り上げる。

![AWS VPC内のWeb EC2からDB EC2へTCP 5432で接続する。吹き出しは送信元と宛先のSGを指す。](../../assets/figures/ch12-fig02-security-groups.png)

**図12-2** DB接続の例。吹き出しをたどると、Web側の送信ルールとDB側の受信ルールを、適用されるSGに対応づけて読める。

### ② 公開サブネットと非公開サブネットで経路を分ける

今回のLabでは、AWSのVPC内に公開・非公開のサブネットを定義し、それぞれにIPアドレス範囲とルートテーブルを設定する。公開側のルートテーブルにはInternet Gatewayへの経路を置く。非公開側のDNS・DB・配布サーバーへはVPC内の経路で通信する。

| 配置 | 今回のEC2 | ルートとアドレス |
| --- | --- | --- |
| 公開サブネット `10.20.1.0/24` | 踏み台・Web | ルート表にInternet Gatewayへの既定経路があり、2台には公開IPv4がある。外部から届くポートは各SGで絞る |
| 非公開サブネット `10.20.2.0/24` | DNS・DB・配布 | 公開IPv4を割り当てず、Internet Gatewayへの直接の経路を持たせない。VPC内の必要な通信を使う |

![公開サブネットのWebと踏み台だけがInternet Gateway経由の入口を持ち、非公開サブネットにはDNS、DB、配布を配置する。](../../assets/figures/ch12-fig03-subnet-routes.png)

**図12-3** 外部からのHTTP 80とRDP 3389は公開側へ届く。DNS、DB、配布にはVPC内の接続先として届く。

図の例では、外部のPCからWebの公開IPv4へHTTP 80で接続する。同じWebの管理用8080番は、SGで接続元を踏み台に絞る。非公開側のDBへは、VPC内でWebからTCP 5432で接続する。 [AWSのサブネット](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

## 12.4 Nginxの入口とGunicornへのヘッダー

Nginxはインターネット上の利用者PCから、公開用のTCP 80でHTTPを受け取る。公開一覧 `/` の要求はGunicornへ転送する。同じ入口で `/admin/` が要求された場合、**Nginxはそこでリクエストを止め、Gunicornへ転送せずに `404 Not Found`（ページが見つかりません）をブラウザへ直接返す**。公開用の入口で管理画面を見せないための設定である。

管理画面を開くには、AWSの公開サブネット内にある踏み台のブラウザを使う。NginxはWebサーバーの内部IPv4 `10.20.1.20:8080` で、踏み台の内部IPv4 `10.20.1.10` からのアクセスを受け付ける。

![外部の利用者PCはInternet Gateway経由でNginxの80番へ接続する。公開一覧はGunicornへ進み、管理画面の要求にはNginxが404を返す。AWS内の踏み台からは内部の8080番で管理画面へ進む。](../../assets/figures/ch12-fig04-nginx-entry.png)

**図12-4** 青は公開一覧への経路、赤は公開側で管理画面の要求を止めて404を返す経路、緑はAWS内の踏み台から管理画面を開く経路を示す。

| Nginxが受け取るリクエスト | Nginxの処理 | Gunicornへのヘッダー |
| --- | --- | --- |
| 公開用80番で `/` を開く | Gunicornへ転送 | `X-JDU-Entry: public` |
| 公開用80番で `/admin/` を開く | Nginxが404を返して終了 | 転送なし |
| 踏み台から管理用8080番で `/admin/` を開く | Gunicornへ転送 | `X-JDU-Entry: admin` |

**HTTPヘッダー**は、リクエストに付ける情報である。Nginxは転送するとき、`proxy_set_header` で `X-JDU-Entry` の値を入口に合わせて設定する。Gunicornは同じWebサーバー内の `127.0.0.1:8000` で受け取る。Djangoは管理用URLに対して、転送元が `127.0.0.1` で、ヘッダーが `X-JDU-Entry: admin` であることを確認する。 [Nginxの設定](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header) · [404 Not Found](https://developer.mozilla.org/ja/docs/Web/HTTP/Reference/Status/404)

## 12.5 WebサーバーのOSユーザーとファイル権限

Webサーバーを一例に、人が作業するログイン用ユーザーと、Nginxや備品管理アプリを動かすサービス用ユーザーを見ていく。

| OSユーザー | 種類 | 今回の役割 |
| --- | --- | --- |
| `ssm-user` | 人が操作する | Session Managerの端末で作業し、管理操作が必要なときは`sudo`を使う |
| `ubuntu` | 人が操作する | 踏み台から内部SSHで入る場合に使う |
| `root` | OSの管理用 | `sudo`による設定変更、コードや設定の所有、systemdの管理側の処理 |
| `www-data` | Nginxのサービス用 | NginxのワーカーとしてHTTPを処理し、配信用のCSSなどを読む |
| `catalog` | アプリのサービス用 | GunicornでDjangoを動かす。`/usr/sbin/nologin`を設定して対話ログインを行わない |

モードの末尾3桁は、**所有者・所有グループ・その他のユーザー**の順の権限を表す。ファイルの `6` は読取り・書込み、`4` は読取りだけ、`0` はどちらも不可を表す。ディレクトリの `7` は一覧表示・項目の作成や削除・中への移動、`5` は一覧表示・中への移動を許可する。

| Webサーバー上の場所 | 所有者・モード | 所有者の権限 | グループ・その他のユーザーの権限（sudoなし） |
| --- | --- | --- | --- |
| アプリコード `/opt/jdu-catalog/app` | `root:root` / ディレクトリ `0755` | `root` は一覧表示・移動・項目の作成や削除ができる | `catalog` などは一覧表示・移動ができる。項目の作成・削除は不可 |
| 静的ファイル `/var/lib/jdu-catalog/static` | `catalog:catalog` / ディレクトリ `0755` | `catalog` は一覧表示・移動・CSSなどの配置や削除ができる | `www-data` などは一覧表示・移動ができる。項目の作成・削除は不可 |
| 秘密設定 `/etc/jdu-catalog/app.env` | `root:root` / ファイル `0600` | `root` は読取り・書込みができる | `catalog`、`www-data`、`ssm-user` などは読取りも書込みも不可 |
| Nginxのサイト設定・`jdu-catalog.service` | `root:root` / ファイル `0644` | `root` は読取り・書込みができる | `catalog`、`www-data`、`ssm-user` などは読取り可・書込み不可 |

`www-data` は静的ファイルのディレクトリをたどり、読取り可能なCSSなどを配信する。中のファイルを読み書きできるかは、各ファイルのモードで決まる。アプリを起動するときには、systemdが `root` の権限で `app.env` を読み、値を環境変数として `catalog` のプロセスに渡す。 [systemdの実行環境](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

## 12.6 PostgreSQLの接続認証と操作権限

ここからは、DBサーバー上のPostgreSQLの設定を説明する。PostgreSQLは、接続元やDB名、DBロールをHBA設定と照合し、指定された方式で認証する。接続後は、そのロールに許された範囲でSQLを実行する。接続時の設定は第9章、ここでは主に接続後の操作権限を扱う。

![WebからのTCP 5432の接続をpg_hba.confとSCRAMで認証し、接続後はDBロールとGRANTに従ってSQLを判定する。](../../assets/figures/ch12-fig05-postgresql.png)

**図12-5** PostgreSQLは接続時に接続元・DB名・ロール・パスワードを確認し、接続後にロールが使える操作を判定する。

Web上のアプリがDB接続に使う**DBロール**は、課題用DB `jdu_catalog` では `catalog_app`、練習用DB `jdu_catalog_practice` では `catalog_practice_app` である。次の表は、この2つのロールがそれぞれのDBの各テーブルで実行できるSQL操作を示す。

| DBのテーブル | `catalog_app`・`catalog_practice_app` に許す操作 | 何に使うか |
| --- | --- | --- |
| 備品（catalog_item） | SELECT・INSERT・UPDATE・DELETE | 備品の一覧・追加・変更・削除 |
| アプリ利用者（auth_user） | SELECTとlast_login・password列だけのUPDATE | 認証、最終ログイン時刻の記録、許可された補助処理 |
| 権限・グループ（`auth_permission`、`auth_group` など） | SELECT | アプリ利用者に許された操作の参照 |
| ログインに使う一時情報（django_session） | SELECT・INSERT・UPDATE・DELETE | ログイン中の利用に必要な情報の管理と後片付け |
| 管理操作の記録（django_admin_log） | SELECT・INSERT | 記録を残し、読む |
| DB構造の適用履歴（django_migrations） | 許可しない | 第11章で行った構造の準備が、どこまで済んでいるかを記録する |

例えば、ログインに使う一時情報は、不要になれば削除する必要がある。管理画面から備品を削除するときは、備品表の対象行にDELETEを使う。行の削除と、表全体を空にするTRUNCATEでは必要な権限が異なる。

利用者の情報も、最終ログイン時刻などの更新が必要な項目だけを許す。表全体を自由に変更できる権限を与えると、管理者の属性や操作権限まで書き換えられる範囲が広がる。DB構造の適用履歴は構築時の管理に使う情報であり、通常の備品の追加・変更では書き換える必要がない。

**シーケンス**は、新しい備品のIDなどを順に発行するDBの仕組みである。テーブルの権限に加えて、`catalog_app` と `catalog_practice_app` には必要なシーケンスの `USAGE` を与える。 [PostgreSQLのGRANT](https://www.postgresql.org/docs/16/sql-grant.html)

### DBで実際に使える権限を確認する

テーブルの所有者は、テーブル自体を変更・削除できる。DBロールは、所属先の別のロールから権限を受け継ぐ場合もある。

PostgreSQLの **PUBLIC** に与えた権限は、すべてのDBロールに適用される。

接続したDBロールが実際に使える権限を**実効権限**という。今回の提供SQLは、PUBLICや列に与えた余分な許可を整理し、`catalog_app` と `catalog_practice_app` に必要な権限を与える。

**実行場所：DBサーバーで、対象DBへ接続した管理用psql内。権限を読む例。**

```text
\du
\dp public.*
```

`\du`はロールの属性、`\dp`は表などのアクセス権を読む。表示される`r`はSELECT、`a`はINSERT、`w`はUPDATE、`d`はDELETEを表す。表全体の許可と、特定の列だけの許可を分け、所有者やほかの許可から使える権限も合わせて考える。[所有者と権限](https://www.postgresql.org/docs/16/ddl-priv.html)、[psqlの権限表示](https://www.postgresql.org/docs/16/app-psql.html)

## 12.7 アプリの利用者と操作権限

備品管理アプリは、**一般利用者**と**アプリ管理者**で使える機能を分けている。一般利用者はログインせずに公開一覧を開く。アプリは公開設定が有効な備品だけを選んで表示する。管理者は踏み台のブラウザで管理用入口を開き、備品管理アプリのアカウントでログインする。

| 利用者 | 入口と認証 | アプリで使える機能 |
| --- | --- | --- |
| 一般利用者 | 公開ページ、HTTP 80。ログイン不要 | 公開された備品の一覧を閲覧する |
| アプリ管理者 | 管理画面、踏み台からHTTP 8080。`practice_admin`または`lab_admin`でログイン | 公開・非公開の備品を閲覧し、追加・変更・削除する |

管理者の権限は備品管理アプリの機能として実装されている。Djangoは管理画面へのログインと、備品に対する閲覧・追加・変更・削除の権限をサーバー側で判定する。例えば、備品の数量を変えるには変更権限が必要である。

同じ通常運用用DBロールを使っていても、公開一覧ではアプリが公開備品だけを読み出し、管理画面ではログイン済みの管理者に許された操作を行う。`practice_admin`や`lab_admin`はアプリの利用者名で、`catalog`はOSユーザー、`catalog_app`は課題用DBへ接続するDBロールである。

[Djangoの認証と権限](https://docs.djangoproject.com/en/5.2/topics/auth/default/)

## 章末問題

### 問1

通常運用用のDBロールを読取り専用にすれば、今回の備品管理アプリに必要な機能を満たせるか。

### 問2

課題用DBのアプリ接続には、どのDBロールを使うか。実効権限を確認するには、直接与えた権限に加えて何を見るか。

### 問3

今回のWebサーバーとDBサーバーは、AWSのどちらのサブネットに配置されるか。公開側にはどのような経路を設定するか。

### 問4

利用者PCから公開80番の `/admin/` を開いたとき、どのソフトウェアが何を返すか。

### 問5

Webサーバーの80番ポートに外部から接続できる。8080番ポートにも外部から接続できると言えるか。

### 問6

app.envがroot所有の0600でも、catalogとして動くアプリがDB接続の値を使えるのはなぜか。

### 問7

一般利用者とアプリ管理者は、同じアプリで何をできるか。

## 章末解答

### 問1

満たせない。備品の追加・変更・削除や、補助データの操作がある。必要な機能と表の用途に合わせて権限を選ぶ。

### 問2

課題用DBでは `catalog_app` を使う。PUBLICに与えた権限、所属ロールから受け継いだ権限、所有者としての権限も見る。

### 問3

Webサーバーは公開サブネット、DBサーバーは非公開サブネットに置く。公開側のルートテーブルにはInternet Gatewayへの経路を設定する。

### 問4

Nginxがそこで要求を止め、ブラウザに404を返す。

### 問5

ポートごとにSGの許可が異なる。公開IPv4とInternet Gatewayへの経路があっても、8080番は踏み台からだけ許可する。

### 問6

systemdが起動時にファイルを読み、値を環境変数としてアプリのプロセスへ渡す。

### 問7

一般利用者はログインせずに公開一覧を見る。管理者はログインして公開・非公開の備品を閲覧し、追加・変更・削除できる。

<!-- jdu:bottom:start -->
## 前後の教材

← [前のページ（P4）](../../../labs/docs/ja/p4.md) · **C12** · [次のページ（P5）](../../../labs/docs/ja/p5.md) →

## 目次に戻る

[目次に戻る](../../../labs/README.md#教科書と演習を進める順番)
<!-- jdu:bottom:end -->

## 参考資料

確認日：2026-12-11。AWSの構築テンプレート、Nginxとsystemdの設定、提供アプリ、PostgreSQLの権限設定と照合した。

- [NISTの多層防御（Defense in Depth）](https://csrc.nist.gov/glossary/term/defense_in_depth)
- [AWSのSecurity Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Nginxのproxy_set_header](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header)
- [PostgreSQLの権限](https://www.postgresql.org/docs/16/ddl-priv.html)
- [GRANT](https://www.postgresql.org/docs/16/sql-grant.html)

- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [練習P5](../../../labs/docs/ja/p5.md)
- [課題M5](../../../labs/docs/ja/m5.md)
