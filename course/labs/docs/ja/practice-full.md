# Web演習：練習P0〜P5と詳しい操作例

教材初版・教師確認用。学生の最初からの通し試読は未実施。

ロシア語・ウズベク語は日本語原稿と同じ手順・条件の翻訳初稿。母語話者校閲は未実施。

[日本語](../ja/practice-full.md) · [Русский](../ru/practice-full.md) · [O‘zbekcha](../uz/practice-full.md)

[練習 P0〜P5](practice.md) · [課題 M0〜M5](missions.md)

## 使い方と共通の約束

まず各Pの課題文を読み、必要なら詳しい操作例を一段ずつ使う。Pは手順付きの練習である。Mは別の対象・値で自分で構築する。課題は授業回番号ではなく、自分の進度で進める。Pの完了はMの合格に置き換わらない。

P0 → M0 → P1 → M1 → P2 → M2 → P3 → M3 → P4 → P5 → M4 → M5

P4にもM2のDNSが必要。P3ではIPと名前を使ったDB接続を練習する。アプリはdb.lab.testを使う。練習profileから本課題profileへ切り替える前にP5でsetupを終了する。

P0〜P4とM0〜M4はすべて採点対象です。Pは60点、Mは63点で、合計123素点です。本人実演・backup/restore・追加disk・アプリ開発は課さない。科目25点への換算は教師が別に行う。再提出は教師が案内する締切まで可能。別々の回のPASSを合算したり自動最高点選択はしない。

## 対象・前提・準備

初期配布の署名確認、新規5台または既存環境へのinstall、内部SSHと個別採点登録までを先に完了する。初期配布の手順は教材zipのdistribution/STUDENT.mdを読む。秘密鍵を共有Windowsへ置かず、CloudShellは本人Academy accountの中で使う。教師は本人用の匿名Lab ID・署名fingerprint・有効期限を案内する。

共通IP表。public IPv4は固定しない。AWS regionはus-east-1、Ubuntu24.04/amd64。RDPはlabuser、SSMはssm-user、内部SSHはubuntu。user名とサーバー役割を混同しない。

| Role | Private IPv4 | 用途 |
| --- | --- | --- |
| bastion | 10.20.1.10 | RDP3389 / Firefox / SSH |
| web | 10.20.1.20 | HTTP80 / private8080 / loopback8000 |
| dns | 10.20.2.10 | BIND UDP/TCP53 |
| db | 10.20.2.20 | PostgreSQL5432 |
| repo | 10.20.2.30 | 事前保存した署名資源のHTTP80 |

P0・M0はEC2の一覧からSession Managerを開く。後の練習でCloudShellから接続するよう指定されたときは、CloudShellで `aws ssm start-session --target i-...` を実行する。`i-...` は対象のInstance IDに置き換える。どちらも接続先の `ssm-user` として操作する。

nanoの編集：file名を指定して開く→本文を入力→Ctrl+O→Enterで保存→Ctrl+Xで終了。設定fileの枠はshell commandではない。psqlに入るとpromptが変わる。SQL/\passwordはその中へ入力し、\qでUbuntuへ戻る。失敗したcommandの次へ進まず、期待結果を確認する。

番号付きコメントは、その手順内の操作順と目的を示します。# はshell、-- はpsql内のコメントです。コメントは説明なので、書き換える必要はありません。接続・エディタ・パスワード入力の完了を待ち、一つずつ実行します。改行で続くコマンドは一つとして扱います。

## 操作例の読み方

まず各Practiceで作業することと図を読み、実行環境を確かめてから手順を進める。各コマンドは1つずつ実行し、表示を確かめる。行末のバックスラッシュは、コマンドが次の行に続くことを表す。

bash枠は表示された実行場所の端末へ入力する。text枠は設定ファイルの本文・psql内の入力・出力例などで、直前の説明に従う。行頭が#の説明行はコメント。自分の端末に出る$、#、postgres=#などのpromptをコマンドへ付け足さない。YOUR-から始まる値だけを自分の値へ置き換える。

設定を作るときは「保存したファイル→構文検査→サービスへの反映→実際の通信」の順で確認する。ファイルの内容が正しくても、実行中のサービスが古い設定を使うことがある。画面表示だけでなく、HTTP応答・DNS回答・SQL結果とlogを対応させる。

## 完成像と通信経路

| 送信元 | 宛先 | Protocol / port | 目的 |
| --- | --- | --- | --- |
| Windows PC | Web public IPv4 | TCP/80 | 一般利用。Internet Gatewayを通り、公開一覧と静的ファイルを読む。 |
| Windows PC | bastion public IPv4 | TCP/3389 | 許可CIDRからRDPで入る。踏み台のデスクトップを操作する。 |
| bastion | Web/DNS/DB/repo | TCP/22 | 内部SSHの管理経路。秘密鍵は踏み台内で保持する。 |
| bastion / Web | DNS 10.20.2.10 | UDP+TCP/53 | lab.testの名前を解決する。DNSはWeb本文を返さない。 |
| Web app | DB 10.20.2.20 | TCP/5432 | アプリのDB roleでSQLを実行する。WindowsからDBへ直接接続しない。 |
| bastion | Web 10.20.1.20 | TCP/8080 | admin.lab.testの管理画面。公開80番の入口とは分ける。 |
| Nginx on Web | 127.0.0.1 on Web | TCP/8000 | 同じWeb内のアプリへ渡す。127.0.0.1は実行中のそのホスト自身。 |

初期環境で提供されたSSMは、CloudShellから各EC2へ入る管理経路。上のWeb利用経路とは別に使う。表の内部IP/portはこのLabの仕様で、一般のWebシステム全てに同じ値を要求するものではない。

## P0 サーバーの確認と接続

### 学ぶこと

EC2の一覧から正しいサーバーを選び、Session Managerで接続して、課題の結果を自分で確認できる。

### 課題

構築済みの自分の環境で、5台のインスタンスIDとロールを確認し、接続先と操作ユーザーを確かめる。

### 接続するサーバー

![緑の矢印はP0.2でWebサーバーに接続する経路。](../../assets/ja/p0-ssm.png)

緑の矢印はP0.2でWebサーバーに接続する経路。

**このPractice0で作業すること**

自分のAWSアカウント、各サーバーのロール、コマンドを実行する環境を確認する。

### 解答例（操作手順）

#### P0.1 5台のinstance IDを確認する

**実行環境:**

学生本人のAWSコンソール

**目的と操作:**

AWSマネジメントコンソール上部のSearch欄にEC2と入力し、EC2の管理画面を開く。EC2 → Instancesを開き、Name列で自分の演習環境の5台のサーバーを確認する。同じ行のInstance ID列からi-を含めてIDを確認する。

EC2の一覧では、名前の太字で示した末尾を見て接続先を選びます。`xxxxx` の部分には自分のLab IDが入ります。

![EC2のInstances一覧。P0は名前の末尾が `-web` の行、M0は `-db`・`-dns`・`-repo`・`-bastion` の行を順に選ぶ。](../../assets/shared/ec2-session-manager-instances.png)

EC2のInstances一覧。P0は名前の末尾が `-web` の行、M0は `-db`・`-dns`・`-repo`・`-bastion` の行を順に選ぶ。

#### P0.2 Session ManagerでWebサーバーに接続する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

**目的と操作:**

P0.1で確認したWebサーバーの **Instance ID** をクリックする。詳細画面で **Connect** の右にある矢印を押し、**Connect with SSM Session Manager** を選ぶ。新しいタブのターミナルで、下のコマンドを上から1行ずつ実行する。初期構築時に置かれた `/etc/jdu-web/bootstrap.json` を `cat` で表示し、`"role": "web"` を探す。Webサーバーだと確認できたら、ホームディレクトリで `nano` を使って確認用ファイルを作る。

![EC2の詳細画面。Connectの右の矢印からConnect with SSM Session Managerを選ぶ。Webサーバーの画面を例に示す。](../../assets/shared/ec2-session-manager-connect.png)

EC2の詳細画面。Connectの右の矢印からConnect with SSM Session Managerを選ぶ。Webサーバーの画面を例に示す。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. この端末で操作しているOSユーザー名を表示する。
id -un
# 2. 自分のホームディレクトリへ移動する。
cd ~
# 3. 現在の作業ディレクトリを表示する。
pwd
# 4. 管理者権限で /etc/jdu-web/bootstrap.json の内容を読む。
cat /etc/jdu-web/bootstrap.json
# 5. web とだけ入力する。Ctrl+O、Enterで保存し、Ctrl+Xで終了する。
nano p0-connection.txt
# 6. 管理者権限で p0-connection.txt の内容を読む。
cat p0-connection.txt
```

**期待する結果と読み方:**

`id -un` は `ssm-user`、`pwd` は `/home/ssm-user` を表示する。JSONファイルには `"role": "web"` が含まれ、最後の `cat` では `web` だけが1行表示される。

#### P0.3 RDPで踏み台のデスクトップを開く

**実行環境:**

学生のWindows PC（共有アカウント）

**目的と操作:**

Windowsの「リモート デスクトップ接続」で、自分の踏み台サーバーのデスクトップを開く。

**1. 踏み台サーバーを選ぶ**

EC2 → Instancesで、自分の演習環境のうち名前の末尾が `-bastion` の行を探し、同じ行の **Instance ID** をクリックする。

![踏み台サーバーを選ぶ](../../assets/shared/rdp-bastion-select-highlighted.png)

**2. 公開IPv4アドレスをコピーする**

インスタンスの詳細画面で **Public IPv4 address** の横にあるコピーアイコンを押す。次に入力するのは、自分の画面に表示された現在の公開IPv4アドレス。スクリーンショットの値は例。

![公開IPv4アドレスをコピーする](../../assets/shared/rdp-bastion-public-ip-highlighted.png)

![Windowsキー＋Rで「ファイル名を指定して実行」を開く。「名前」欄に `mstsc /prompt` を入力し、**OK** を押す。](../../assets/shared/windows-run-rdp-highlighted.png)

Windowsキー＋Rで「ファイル名を指定して実行」を開く。「名前」欄に `mstsc /prompt` を入力し、**OK** を押す。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. WindowsのRDP接続画面を開き、資格情報の入力を求める。
mstsc /prompt
```

**3. 公開IPv4アドレスを入力して接続する**

「リモート デスクトップ接続」の **コンピューター** 欄に、手順2でコピーした公開IPv4アドレスを貼り付け、**接続** を押す。

![公開IPv4アドレスを入力して接続する](../../assets/shared/rdp-connect-highlighted.png)

**4. 証明書の確認画面を読む**

この画面が出た場合は、表示された接続先を手順2の公開IPv4アドレスと照合する。接続先が今回の踏み台であり、演習用の証明書だと教師に確認できたら **はい** を押す。確認できない場合は **いいえ** を押して教師に相談する。

![証明書の確認画面を読む](../../assets/shared/rdp-certificate-highlighted.png)

**5. 踏み台サーバーにログインする**

xrdpのログイン画面で **Session** が `Xorg` になっていることを確かめる。**username** に `labuser`、**password** に学生用セットアップで自分が設定したRDPパスワードを入力し、**OK** を押す。

![踏み台サーバーにログインする](../../assets/shared/rdp-xrdp-login-highlighted.png)

**6. デスクトップが開いたことを確認する**

リモート デスクトップ接続のウィンドウ内に、左上の **Applications** メニューや **Home** アイコンが表示されれば、踏み台サーバーに接続できている。

![デスクトップが開いたことを確認する](../../assets/shared/rdp-desktop.png)

**コマンド・設定値の意味:**

RDPは踏み台の画面と入力を運ぶ。踏み台内Firefoxからの通信の送信元はWindowsではなく踏み台になる。日本語/英語などのキー配列はpasswordの記号入力にも影響するため、表示言語と配列を区別する。

**期待する結果と読み方:**

踏み台サーバーのUbuntuのデスクトップ（Xfce）が表示される。左上の「Applications」からFirefoxなどを開ける。

**うまくいかないとき:**

Login failedならuser名と日本語/英語等のkeyboard配列を確認する。passwordを会話へ送らない。到達しない場合は現在のIPと許可された接続元CIDRを教師と確認し、3389を全公開しない。終了時はRDP内の自分の作業を保存し、接続を閉じる。

### 確認・提出

教師が案内する採点ページのURLを自分のPCのブラウザで開き、学校のGoogleアカウントでログインする。初回だけ「自分のAWS環境を登録」を選び、画面の手順で連携する。

表のP0の行で **採点する** を押す。同じページで今回の結果を確認し、P0の行に **1 / 1** が保存されたことを確認する。

## P1 HTTPで静的ファイルを返す

### 学ぶこと

Nginx、保存先、待受、HTTP応答、access logを一組で確認する。

### 課題

Nginxを設定し、`/var/www/jdu-practice/practice.txt` をHTTPで配信する。

### 今回の見取り図

![VPCの公開サブネットにWebサーバーと踏み台サーバー、非公開サブネットに配布サーバーがあり、HTTPの経路を示す。](../../assets/ja/p1.png)

- File: /var/www/jdu-practice/practice.txt
- URL path: /practice.txt

```text
JDU WEB-02 practice: HTTP response verified.
```

**このPractice1で作業すること**

NginxでTCPの80番ポートにHTTPを公開し、`/practice.txt` のリクエストにファイルの本文を返す。Webサーバー自身の端末と踏み台サーバーの端末からアクセスし、そのリクエストがNginxのアクセスログに残ることを確かめる。

### 解答例（操作手順）

#### P1.1 内部APTからNginxを導入する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

**目的と操作:**

P0と同じ方法でWebサーバーへSSMで接続する。内部の配布サーバー（`10.20.2.30`）からNginxのパッケージをダウンロードし、Webサーバーにインストールする。

![配布サーバーからWebサーバーへNginxのパッケージをダウンロードする。](../../assets/ja/p1-step-1.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 配布サーバーのパッケージ一覧を更新する。
sudo apt-get update
# 2. 配布サーバーから nginx をインストールする。
sudo apt-get install nginx
```

**コマンド・設定値の意味:**

`apt-get update` は利用できるパッケージの一覧を更新する。`apt-get install nginx` は、その一覧を使ってNginxをインストールする。

**期待する結果と読み方:**

一覧を更新すると、配布サーバーの行に `Hit:` または `Get:` が表示される。`N: Ignoring file ... ubuntu.sources.jdu-disabled` は、初回セットアップで無効にしたUbuntu標準の配布先設定をAPTが読み飛ばしたという通知である。取得や署名のエラーがなければインストールへ進む。確認画面が出たら `Y` を入力する。

**うまくいかないとき:**

パッケージ一覧の取得に失敗した場合は、配布サーバーの稼働状態とIPアドレスを確認する。

#### P1.2 正しい本文を作り、所有者と権限を揃える

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

**目的と操作:**

作業用のファイルに本文を書き、Nginxが配信するディレクトリへコピーする。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 自分のホームディレクトリへ移動する。
cd ~
# 2. 練習の作業ディレクトリを作る。既存ならそのまま使う。
mkdir -p jdu-web-practice/p1
# 3. 作業場所を jdu-web-practice/p1 へ移す。
cd jdu-web-practice/p1
# 4. 現在の作業ディレクトリを表示する。
pwd
# 5. practice.txtを編集する。本文を入力し、保存して終了する。
nano practice.txt
```

**nanoに入力する本文**

```text
JDU WEB-02 practice: HTTP response verified.
```

nanoの画面に上の1行をそのまま入力し、行末で Enter を押す。Ctrl+O、Enter の順に押して保存し、Ctrl+X で終了する。端末に戻ったら、手順6から続ける。

入力するコマンド（番号はこの手順内の順番）

```bash
# 6. /var/www/jdu-practice ディレクトリを作る。
sudo mkdir -p /var/www/jdu-practice
# 7. ファイルを /var/www/jdu-practice/practice.txt にコピーする。
sudo cp practice.txt /var/www/jdu-practice/practice.txt
# 8. /var/www/jdu-practice/practice.txt の所有者とグループを root:www-data に変更する。
sudo chown root:www-data /var/www/jdu-practice/practice.txt
# 9. /var/www/jdu-practice/practice.txt の権限を 0640 に変更する。
sudo chmod 0640 /var/www/jdu-practice/practice.txt
# 10. 指定ファイルの所有者・グループ・権限・名前を読む。
stat -c '%U:%G %a %n' /var/www/jdu-practice/practice.txt
# 11. 管理者権限で /var/www/jdu-practice/practice.txt の内容を読む。
sudo cat /var/www/jdu-practice/practice.txt
```

**コマンド・設定値の意味:**

`chown root:www-data` で所有者をroot、所有グループをwww-dataにする。`chmod 0640` は所有者に読み書き、グループに読み取りを許可し、その他のユーザーには許可しない。Nginxのワーカープロセスはwww-dataとして動くため、このグループの権限でファイルを読める。

**期待する結果と読み方:**

`root:www-data 640 /var/www/jdu-practice/practice.txt` と表示され、本文は `JDU WEB-02 practice: HTTP response verified.` の1行である。

**うまくいかないとき:**

nanoが開いている場合は、保存して終了してから次のコマンドを実行する。

#### P1.3 Nginxに配信先を設定する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

**目的と操作:**

`sudo nano /etc/nginx/sites-available/default` で設定を開く。`listen 80` がある既存の `server { ... }` の中へ、下の設定を追加する。別の `location` の中には入れない。`/practice.txt` をリクエストされたとき、Nginxは指定したrootにパスをつなげて `/var/www/jdu-practice/practice.txt` を読む。保存後、構文検査に成功したら設定を再読み込みする。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. /etc/nginx/sites-available/default をnanoで編集する。
sudo nano /etc/nginx/sites-available/default
```

**追加する位置**

![nanoで開いたNginxの既存設定。location / の閉じ括弧の直後に新しいブロックを追加する。](../../assets/shared/nginx-default-location-before.png)

nanoで `location / {` を探す。Ctrl+Wで `location /` を検索してもよい。画面の `try_files $uri $uri/ =404;` と、その次の `}` は削除しない。この `}` が既存の `location /` の終わりである。その下の空行へカーソルを移し、次の3行を追加する。`try_files` の直下、つまり `}` より手前には入れない。

**nanoで設定する内容**

```text
location = /practice.txt {
    root /var/www/jdu-practice;
}
```

**追加後の配置（一部抜粋）**

既存のブロックと追加するブロックは、次のように並ぶ。どちらも既存の `server { ... }` の中に置く。ファイル全体をこの例へ置き換えず、ほかの設定と上側の `root /var/www/html;` はそのまま残す。

```text
location / {
    try_files $uri $uri/ =404;
}

location = /practice.txt {
    root /var/www/jdu-practice;
}
```

`location = /practice.txt` は、リクエストのパスが `/practice.txt` と完全に一致するときの設定である。その場合だけ追加したrootを使い、`/var/www/jdu-practice/practice.txt` を読む。

設定を入力したらCtrl+O、Enterで保存し、Ctrl+Xで終了する。端末に戻って、続きのコマンドを実行する。

入力するコマンド（番号はこの手順内の順番）

```bash
# 2. Nginxの設定全体を表示し、どのように記載されているか確認する。
sudo nginx -T
# 3. Nginx設定の構文と参照ファイルを検査する。
sudo nginx -t
# 4. nginx を今すぐ起動し、次回起動時も自動起動させる。
sudo systemctl enable --now nginx
# 5. nginx を止めずに設定を再読込する。
sudo systemctl reload nginx
# 6. nginx の現在の起動状態を読む。
systemctl is-active nginx
# 7. NginxがTCPの80番ポート（例 0.0.0.0:80）で待ち受けていることを確認する。
sudo ss -lntp
```

**コマンド・設定値の意味:**

nginx -Tは読込対象の設定を表示し、-tは構文を検査する。systemctlのenableは次回起動時、--nowは現在の起動を指定する。設定ファイルの保存だけで終わらず、reload後のserviceと待受portを読む。

**期待する結果と読み方:**

構文検査で `syntax is ok` と `test is successful`、起動状態で `active` が表示される。最後に、NginxがTCPの80番ポート（例 `0.0.0.0:80`）で待ち受けていることを確認する。

**うまくいかないとき:**

構文検査に失敗した場合は、`nginx -t` に表示されたファイル名と行番号を確認して修正する。

#### P1.4 Web自身から応答を見る

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

**目的と操作:**

Webサーバーの端末で `curl` を使い、HTTPリクエストを送る。宛先の `127.0.0.1` は、コマンドを実行しているWebサーバー自身を指す。

![同じWebサーバー内でcurlから127.0.0.1のNginxへリクエストを送る。](../../assets/ja/p1-step-4.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. http://127.0.0.1/practice.txt へHTTPリクエストを送る。
curl -i http://127.0.0.1/practice.txt
```

**コマンド・設定値の意味:**

`127.0.0.1` はループバックアドレスで、リクエストは同じWebサーバー内のNginxに届く。

**期待する結果と読み方:**

HTTP 200と、practice.txtに書いた `JDU WEB-02 practice: HTTP response verified.` が表示される。

**うまくいかないとき:**

「Welcome to nginx」が表示されたら、curlで `/practice.txt` を指定したか確認する。`http://127.0.0.1/` を開くとNginxの初期ページが返ることがある。

#### P1.5 踏み台サーバーから同じファイルを見る

**実行環境:**

**踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）

**目的と操作:**

踏み台サーバーへSSMで接続し、`curl` でWebサーバーにHTTPリクエストを送る。イントラネット（内部ネットワーク）から接続するので、宛先にはWebサーバーの内部IPアドレス `10.20.1.20` を指定する。

![踏み台サーバーのcurlがWebサーバーの内部IPアドレスへリクエストを送る。](../../assets/ja/p1-step-5.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. http://10.20.1.20/practice.txt へHTTPリクエストを送る。
curl -i http://10.20.1.20/practice.txt
```

**コマンド・設定値の意味:**

宛先はWebサーバーの内部IPに変わる。リクエストするファイルのパスはP1.4と同じ `/practice.txt` を使う。

**期待する結果と読み方:**

HTTP 200と、`JDU WEB-02 practice: HTTP response verified.` が表示される。

#### P1.6 要求とlogを結び付けて提出する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

**目的と操作:**

Webへ戻り、access logの時刻・client IP・path・statusを見る。logは実際に要求を処理した証拠で、fileがある証拠とは別。exitでCloudShellへ戻ったら、PCのWeb PortalでP1を選び「採点する」を押す。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. access log末尾20行を読み、直前のHTTP要求を探す。
sudo tail -n 20 /var/log/nginx/access.log
# 2. 現在のサーバーへの接続を閉じ、CloudShellへ戻る。
exit
```

**コマンド・設定値の意味:**

access logでは時刻・要求path・statusを直前のcurlと対応させる。tailは末尾を読む操作で、logを書き換えない。exitで接続を終えたら、PCのブラウザでP1を確認する。

**期待する結果と読み方:**

確認画面に8項目の結果と、クリアした項目数が表示される。公開IPからのHTTPアクセスは採点システムが自動で確認する。

**うまくいかないとき:**

処理中なら結果を更新する。保存に失敗していれば表示された理由を確認する。checkerの期待本文を書き換えない。

### 出力の読み取り例（入力しない）

```text
HTTP/1.1 200 OK

JDU WEB-02 practice: HTTP response verified.
```

上は説明用に必要な行だけを抜き出した例。実際には日時などのheaderが加わる。200と本文を読み、access logのpath/statusとも照合する。

### 理解の確認（採点外）

Web自身では200、踏み台からは接続失敗。本文を作り直す前に何を確認するか？

**考え方:**

要求先IP・待受アドレスとport・踏み台からWebへの通信許可を調べる。本文の正否と到達性を分ける。

## P2 内部DNSと通常の名前解決

**このPractice2で作業すること**

内部DNSにWeb・DBサーバーの名前を登録する。踏み台サーバーとWebサーバーがこのDNSを使うように設定し、P1のファイルを名前で開く。

### 今回の見取り図

![問い合わせ元は公開サブネットの踏み台10.20.1.10とWebサーバー10.20.1.20。非公開サブネットのDNSサーバー10.20.2.10がUDP・TCPの53番ポートで待ち受け、外部名はforwardersに指定したAWSのDNS 10.20.0.2へ問い合わせる。](../../assets/ja/p2.png)

### 解答例（操作手順）

#### P2.1 配布サーバーからBINDをインストールする

**実行環境:**

**DNSサーバー**（jdu-web-infrastructure-student-xxxxx-**dns**）

DNSサーバーで配布サーバーのパッケージ一覧を更新し、BINDと設定を確認するためのツールをインストールする。設定に失敗したときに元へ戻せるよう、編集する設定ファイル2つのバックアップを作る。

![DNSサーバーにBINDを導入し、3つの設定ファイルを用意する。](../../assets/ja/p2-step-1.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 配布サーバーのパッケージ一覧を更新する。
sudo apt-get update
# 2. 配布サーバーから bind9 bind9-utils をインストールする。
sudo apt-get install bind9 bind9-utils
# 3. 設定に失敗したときに元へ戻せるよう、設定ファイルのバックアップを作る。
sudo cp -an /etc/bind/named.conf.options /etc/bind/named.conf.options.before-p2
# 4. 設定に失敗したときに元へ戻せるよう、設定ファイルのバックアップを作る。
sudo cp -an /etc/bind/named.conf.local /etc/bind/named.conf.local.before-p2
```

**期待する結果と読み方:**

`bind9` と `bind9-utils` がインストールされ、2つの `.before-p2` ファイルができる。

#### P2.2 DNSサーバーの待受と問い合わせ元を設定する

**実行環境:**

**DNSサーバー**（jdu-web-infrastructure-student-xxxxx-**dns**）

DNSサーバー自身の設定を変更する。問い合わせを送る側、問い合わせを受けるDNSサーバー、外部名の転送先では、指定するIPアドレスの役割が異なる。

| 設定項目 | IPアドレスが表すもの | 今回指定する値 |
| --- | --- | --- |
| `jdu_clients` | 問い合わせを許可する送信元 | DNS自身からの確認は `127.0.0.1`、踏み台は `10.20.1.10`、Webサーバーは `10.20.1.20` |
| `listen-on` | DNSサーバー自身が問い合わせを待ち受けるアドレス | `127.0.0.1` と、DNSサーバーの内部IP `10.20.2.10` |
| `forwarders` | 外部名の問い合わせを転送するDNS | AWS提供のDNS `10.20.0.2` |

`jdu_clients` に書くのは問い合わせ元、`listen-on` に書くのはDNSサーバー自身のアドレスである。踏み台・Webサーバーからの問い合わせを受けるため、`listen-on` に `10.20.2.10` を指定する。

ファイルの内容を下の設定に置き換えて保存する。検索するときはnanoの Ctrl+W、保存するときは Ctrl+O、Enter、終了は Ctrl+X を使う。

```bash
sudo nano /etc/bind/named.conf.options
```

**nanoに入力する内容**

```text
acl "jdu_clients" { 127.0.0.1; 10.20.1.10; 10.20.1.20; };
options {
    directory "/var/cache/bind";
    listen-on { 127.0.0.1; 10.20.2.10; };
    listen-on-v6 { none; };
    allow-query { jdu_clients; };
    allow-recursion { jdu_clients; };
    allow-query-cache { jdu_clients; };
    recursion yes;
    forward only;
    forwarders { 10.20.0.2; };
    dnssec-validation no;
    allow-transfer { none; };
};
```

**期待する結果と読み方:**

`listen-on` にDNSサーバー自身の内部IP `10.20.2.10`、`forwarders` にAWSのDNS `10.20.0.2` が入る。

#### P2.3 名前とIPv4アドレスを登録する

**実行環境:**

**DNSサーバー**（jdu-web-infrastructure-student-xxxxx-**dns**）

`named.conf.local` で、`lab.test` のゾーンファイルがどこにあるかをBINDに指定する。`db.lab.test` に、一つの名前とIPv4アドレスを一組にしてAレコードを書く。

既存の `named.conf.local` の末尾に次のブロックを追加する。`lab.test` のブロックが既にあれば、そのブロックを編集する。

```bash
# 1. ゾーンファイルの保存先を指定するため、named.conf.localを開く。
sudo nano /etc/bind/named.conf.local
```

**nanoに入力する内容**

```text
zone "lab.test" {
    type primary;
    file "/etc/bind/zones/db.lab.test";
    allow-transfer { none; };
    allow-update { none; };
};
```

`zone "lab.test"` は、このDNSサーバーが扱う名前の範囲を指定する。`type primary` は、名前とIPの登録内容をこのサーバーが保持する設定である。`file` は、その登録内容を保存するゾーンファイルのパスを指定する。`allow-transfer` と `allow-update` の `none` は、それぞれゾーン全体の転送と外部からの自動更新を許可しない設定である。

nanoで `/etc/bind/zones/db.lab.test` を開き、下の設定を入力して保存する。

```bash
# 2. ゾーンファイルを保存するディレクトリを作る。
sudo mkdir -p /etc/bind/zones
# 3. BINDがディレクトリへアクセスできるよう、権限を0755にする。
sudo chmod 0755 /etc/bind/zones
# 4. 名前とIPを登録するゾーンファイルを開く。
sudo nano /etc/bind/zones/db.lab.test
```

**nanoに入力する内容**

```text
$TTL 300
@ IN SOA dns.lab.test. hostmaster.lab.test. (
    2026102301 3600 600 604800 300 )
@ IN NS dns.lab.test.
dns IN A 10.20.2.10
guide IN A 10.20.1.20
practice-db IN A 10.20.2.20
```

このファイルには、`lab.test` の管理情報と、名前に対応するIPアドレスを記載した。`guide` は `guide.lab.test`、`practice-db` は `practice-db.lab.test` として扱われる。

| 記載した項目 | 設定した内容 |
| --- | --- |
| `$TTL 300` | 回答をキャッシュして再利用できる時間を300秒にする |
| `@ IN SOA ...` | `lab.test` の管理情報。`dns.lab.test.` はDNSサーバー名、`hostmaster.lab.test.` は管理者の連絡先 `hostmaster@lab.test` を表す |
| `2026102301` | ゾーンの更新を区別するシリアル番号。レコードを変更したら、現在の値より大きい番号へ更新する |
| `@ IN NS dns.lab.test.` | このゾーンを扱うDNSサーバーを指定する |
| `dns IN A 10.20.2.10` | `dns.lab.test` をDNSサーバーの内部IPに対応させる |
| `guide IN A 10.20.1.20` | `guide.lab.test` をWebサーバーの内部IPに対応させる |
| `practice-db IN A 10.20.2.20` | `practice-db.lab.test` をDBサーバーの内部IPに対応させる |

**期待する結果と読み方:**

`guide.lab.test` はWebサーバーの `10.20.1.20`、`practice-db.lab.test` はDBサーバーの `10.20.2.20` に対応する。

#### P2.4 BINDを起動してDNSサーバー自身から問い合わせる

**実行環境:**

**DNSサーバー**（jdu-web-infrastructure-student-xxxxx-**dns**）

設定とゾーンファイルにエラーがないことを確かめてからBINDを起動する。`dig` はDNSに問い合わせてレスポンスを表示するコマンド。ここでは自分自身を指す `127.0.0.1` を問い合わせ先にする。

![DNSサーバー内のシェルから127.0.0.1へ問い合わせ、BINDの回答を確認する。](../../assets/ja/p2-step-4.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. BINDの設定と参照zoneを構文検査する。
sudo named-checkconf -z
# 2. lab.testのzoneファイルを検査する。
sudo named-checkzone lab.test /etc/bind/zones/db.lab.test
# 3. named を次回のOS起動時に自動起動させる。
sudo systemctl enable named
# 4. named を再起動して設定を読み直す。
sudo systemctl restart named
# 5. UDP 53で guide.lab.test を問い合わせ、応答を読む。
dig @127.0.0.1 guide.lab.test A
# 6. TCP 53で guide.lab.test を問い合わせ、応答を読む。
dig @127.0.0.1 guide.lab.test A +tcp
```

**期待する結果と読み方:**

ゾーンファイルの検査で `OK` が表示される。UDPとTCPのどちらでも `NOERROR` が返り、`guide.lab.test` のIPは `10.20.1.20` になる。

**うまくいかないとき:**

失敗ならsudo journalctl -u named -n 30 --no-pagerで対象行を調べ、設定を直して再検査する。

#### P2.5 踏み台サーバーとWebサーバーからBINDを試す

**実行環境:**

- **踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）
- **Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

両方のサーバーで実行する。`dig` の `@10.20.2.10` は、その1回の問い合わせ先を指定する。`AXFR` はゾーンのレコードをまとめて転送するための指定で、この演習では拒否されることを確かめる。

`@10.20.2.10` は問い合わせを受けるDNSサーバーのアドレスである。回答されるWebサーバーのIP `10.20.1.20`、DBサーバーのIP `10.20.2.20` とは役割が異なる。`dig` の `SERVER` 行で問い合わせ先、`ANSWER SECTION` のAレコードで名前に対応するIPを確認する。

![踏み台・Webサーバーのdigから内部DNSへ問い合わせ、回答を受け取る。](../../assets/ja/p2-step-5.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. UDP 53で guide.lab.test を問い合わせ、応答を読む。
dig @10.20.2.10 guide.lab.test A
# 2. TCP 53で practice-db.lab.test を問い合わせ、応答を読む。
dig @10.20.2.10 practice-db.lab.test A +tcp
# 3. UDP 53で absent-p2.lab.test を問い合わせ、応答を読む。
dig @10.20.2.10 absent-p2.lab.test A
# 4. UDP 53で aws.amazon.com を問い合わせ、応答を読む。
dig @10.20.2.10 aws.amazon.com A
# 5. zone全件の転送を要求し、明示的に拒否されるか調べる。
dig @10.20.2.10 lab.test AXFR
```

**期待する結果と読み方:**

`guide.lab.test` は `10.20.1.20`、`practice-db.lab.test` は `10.20.2.20`。未登録の名前は `NXDOMAIN`、外部名 `aws.amazon.com` にはIPアドレスが返り、ゾーン転送は拒否される。

#### P2.6 Ubuntu OSが普段使うDNSを設定する

**実行環境:**

- **踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）
- **Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

踏み台サーバーとWebサーバーを1台ずつ設定する。ブラウザやアプリが名前を調べるときに使うDNSを、Ubuntu OSのNetplanで `10.20.2.10` に指定する。

![踏み台・WebサーバーのNetplan設定で、それぞれのUbuntu OSが使うDNSを指定する。](../../assets/ja/p2-step-6.png)

まずネットワークインターフェース名とNetplanのファイル名を調べる。

```bash
ip -br link
ls /etc/netplan
```

例の `ens5` と `YOUR-NETPLAN-FILE.yaml` を実際の名前に置き換える。`networkctl status` の `Network File` に表示される名前も、対応するNetplanのファイルを見つける手掛かりになる。

```bash
networkctl status ens5
```

下は既存ファイルを編集するための例。自分のファイルのインターフェースの下に `dhcp4-overrides` と `nameservers` を追加または修正する。すでにあるインターフェース名とその他の設定は残す。

```bash
sudo cp -an /etc/netplan/YOUR-NETPLAN-FILE.yaml /etc/netplan/YOUR-NETPLAN-FILE.yaml.before-p2
sudo nano /etc/netplan/YOUR-NETPLAN-FILE.yaml
```

**nanoに入力する内容**

```text
network:
  version: 2
  ethernets:
    ens5:
      dhcp4: true
      dhcp4-overrides:
        use-dns: false
      nameservers:
        addresses: [10.20.2.10]
```

**期待する結果と読み方:**

DHCPでIPアドレスを受け取る設定を残し、DNSに限って自動取得を止める。YAMLのインデントをそろえて保存する。

**うまくいかないとき:**

同じinterfaceが複数YAMLにあると値がmergeされる。resolvectl dnsにAWS DNSが残る場合は、対応する全YAMLとruntimeの設定を確認する。

#### P2.7 DNSの設定を反映して名前でページを開く

**実行環境:**

- **踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）
- **Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

Netplanの設定を反映する。`resolvectl dns` で実際に使うDNSサーバーを確かめ、`getent` でUbuntu OSが名前をどう解決するかを見る。その名前を使ってP1のファイルを取得する。

![踏み台のcurlとFirefoxは、それぞれDNSでIPを得てからWebサーバーへHTTPリクエストを送る。](../../assets/ja/p2-step-7.png)

青はcurl、緑はFirefoxの経路である。どちらも図の1でDNSからIPを得て、2でそのIPのWebサーバーへHTTPリクエストを送る。図は踏み台側の例であり、P2.7のコマンドはWebサーバーでも実行する。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. netplan YAMLから設定を生成し、適用前の構文を検査する。
sudo netplan generate
# 2. 保存したnetplan設定をネットワークへ適用する。
sudo netplan apply
# 3. systemd-resolved を再起動して設定を読み直す。
sudo systemctl restart systemd-resolved
# 4. 通常の名前解決に使うDNSサーバーを表示する。
resolvectl dns
# 5. 通常のresolverで guide.lab.test のIPv4を調べる。
getent ahostsv4 guide.lab.test
# 6. 通常のresolverで practice-db.lab.test のIPv4を調べる。
getent ahostsv4 practice-db.lab.test
# 7. http://guide.lab.test/practice.txt へHTTPリクエストを送る。
curl -i http://guide.lab.test/practice.txt
```

**期待する結果と読み方:**

`resolvectl dns` のDNSは `10.20.2.10`。名前はそれぞれ `10.20.1.20` と `10.20.2.20` になり、HTTP `200` と `JDU WEB-02 practice: HTTP response verified.` が返る。

**うまくいかないとき:**

dig成功/getent失敗ならclient resolverを調べる。FirefoxはDoH無効の教師設定を維持する。

#### P2.8 踏み台サーバーのブラウザで表示を確かめる

**実行環境:**

**踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）のFirefox（RDP）

P0の手順で踏み台サーバーへRDP接続し、デスクトップを開く。この演習では **Firefox** を使う。

1. デスクトップ左上の **Applications** をクリックする。
2. **Internet → FireFox** を選ぶ。下の赤枠が押す場所を示している。

![踏み台でApplications、Internet、FireFoxの順に選んでFirefoxを起動する。](../../assets/shared/firefox-launch-menu.png)

Firefoxが開いたことを確認する。既定のブラウザにするか尋ねられた場合は **Not now** を選ぶ。

Firefoxで `http://10.20.1.20/practice.txt`、次に `http://guide.lab.test/practice.txt` を開く。最後に自分のPCの採点ページでP2を確認する。

**期待する結果と読み方:**

どちらのURLでも `JDU WEB-02 practice: HTTP response verified.` が表示される。採点ページでP2の13項目を確認できる。

### 出力の読み取り例（入力しない）

```text
status: NOERROR
guide.lab.test.  300  IN  A  10.20.1.20
```

dig出力の説明用抜粋。Aの右が回答IPv4、300がTTL。回答が出ても、問い合わせ先SERVERが10.20.2.10かを別に確認する。

## P3 PostgreSQLへの認証接続

**このPractice3で作業すること**

DBサーバーにPostgreSQLを設定し、Webサーバーから練習用DBへパスワードで接続する。

### 今回の見取り図

![非公開サブネットの配布サーバーからDBサーバーへPostgreSQLのパッケージを取得してインストールする。公開サブネットのWebサーバーは内部DNSでDBの名前を解決し、DBへ接続する。](../../assets/ja/p3.png)

### 解答例（操作手順）

#### P3.1 配布サーバーからPostgreSQLをインストールする

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

DBサーバーにPostgreSQL 16をインストールする。続けて、DBの権限設定や後のアプリ演習で使うファイルを展開する。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 配布サーバーのパッケージ一覧を更新する。
sudo apt-get update
# 2. 配布サーバーから postgresql-16 postgresql-client-16 をインストールする。
sudo apt-get install postgresql-16 postgresql-client-16
# 3. 固定hashを照合して教員提供アプリ・SQL資源を展開する。
sudo python3 -B /var/lib/jdu-web/lesson-resources-r1/offline_assets.py
# 4. PostgreSQLのversion・cluster・port・起動状態を読む。
pg_lsclusters
# 5. postgresとしてDB設定を読む：SHOW data_directory;
sudo -u postgres psql -X -d postgres -c "SHOW data_directory;"
```

**期待する結果と読み方:**

ファイルの展開が完了すると `Complete: Application and SQL files are ready.` と `PUBLIC_APP_RESOURCES_VERIFIED` が表示される。アプリとSQLのファイルを準備したという意味で、この時点ではアプリの起動やSQLの実行は行わない。以前に構築した環境で `PUBLIC_APP_RESOURCES_VERIFIED; no application installed` と出る場合も、ファイルの検証・展開は成功している。

`pg_lsclusters` にバージョン `16` とクラスタ名 `main` が表示される。データの保存先は `/var/lib/postgresql/16/main`。

#### P3.2 PostgreSQLの待受アドレス・ポートを設定する

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

`postgresql.conf` で、DBサーバーの内部IP `10.20.2.20` の5432番ポートで受け付けるようにする。パスワード認証にはSCRAM-SHA-256を使う。

![DBサーバーのnanoでpostgresql.confを編集する。DB自身の待受IP・ポートとパスワード情報の保存方式を指定し、P3.4の再起動でPostgreSQLに読み込ませる。](../../assets/ja/p3-step-2.png)

```bash
# 1. 設定を間違えたときに戻せるよう、元ファイルのバックアップを作る。既存のバックアップは上書きしない。
sudo cp -an /etc/postgresql/16/main/postgresql.conf /etc/postgresql/16/main/postgresql.conf.before-p4
# 2. 待受とパスワードの設定を変更するため、postgresql.confをnanoで開く。
sudo nano /etc/postgresql/16/main/postgresql.conf
```

同じファイルの二つの場所を編集する。まず、下の3項目を確認する。行頭の `#` はコメントなので、設定として有効にする行では外す。既存の行を修正し、同じ項目を重複して追加しない。

**nanoに入力する内容**

```text
listen_addresses = '10.20.2.20'
port = 5432
password_encryption = 'scram-sha-256'
```

**1. Connection Settingsの下で、listen_addressesとportを設定する**

nanoの Ctrl+W で `Connection Settings` を検索する。その下の `#listen_addresses = 'localhost'` を `listen_addresses = '10.20.2.20'` に変更する。`port = 5432` は同じ場所にあり、値は5432のままにする。行頭に `#` がある場合だけ外す。

![変更前：Connection Settingsの下にある待受IPとポート。](../../assets/shared/postgresql-connection-before.png)

変更前：Connection Settingsの下にある待受IPとポート。

![変更後：listen_addressesをDBサーバーの内部IPへ変更し、portは5432とする。](../../assets/shared/postgresql-connection-after.png)

変更後：listen_addressesをDBサーバーの内部IPへ変更し、portは5432とする。

**2. Authenticationの下で、password_encryptionを設定する**

Ctrl+W で `password_encryption` を検索する。`# - Authentication -` というコメントの下にある行頭の `#` を外し、`password_encryption = 'scram-sha-256'` とする。これは、今後設定するパスワード情報の保存方式を指定する。

![変更前：Authenticationの下でpassword_encryptionがコメントになっている。](../../assets/shared/postgresql-authentication-before.png)

変更前：Authenticationの下でpassword_encryptionがコメントになっている。

![変更後：行頭の#を外し、scram-sha-256を有効にする。](../../assets/shared/postgresql-authentication-after.png)

変更後：行頭の#を外し、scram-sha-256を有効にする。

編集後は Ctrl+O → Enter で保存し、Ctrl+X でnanoを閉じる。

**期待する結果と読み方:**

変更した3項目を同じ設定ファイルに保存する。再起動は接続許可を設定した後のP3.4で行う。

#### P3.3 WebサーバーからのDB接続を許可する

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

`pg_hba.conf` では、どのサーバーから、どのDBに、どのロールで接続できるかを指定する。P3では、Webサーバーの内部IP `10.20.1.20` から練習用DBへの接続を、練習用の2つのロールに許可する。

**有効な接続ルールは、この手順に掲載した6行にそろえる。初期設定の `replication` 用の3行も削除する。`#` で始まる説明のコメントは残してよい。**

![DBサーバーのpg_hba.confへ、接続元WebサーバーのIP、接続先DB、DBロールと認証方式を記載する。Webからの接続確認は後のP3.7で行う。](../../assets/ja/p3-step-3.png)

```bash
# 1. 設定を間違えたときに戻せるよう、元ファイルのバックアップを作る。既存のバックアップは上書きしない。
sudo cp -an /etc/postgresql/16/main/pg_hba.conf /etc/postgresql/16/main/pg_hba.conf.before-p4
# 2. 接続元と認証方式を設定するため、pg_hba.confをnanoで開く。
sudo nano /etc/postgresql/16/main/pg_hba.conf
```

Ctrl+W で `Database administrative login` を検索する。その直下の `local all postgres peer` を残し、接続ルールを下の6行の順にそろえる。コメント行は残してよい。初期設定の127.0.0.1/32、::1/128、および `replication` を指定する接続ルールは削除する。

![変更前：Database administrative login以下に、localとhostの初期ルールがある。](../../assets/shared/postgresql-hba-before.png)

変更前：Database administrative login以下に、localとhostの初期ルールがある。

**nanoに入力する内容**

```text
local all postgres peer
local all all reject
host jdu_catalog_practice catalog_practice_setup 10.20.1.20/32 scram-sha-256
host jdu_catalog_practice catalog_practice_app 10.20.1.20/32 scram-sha-256
host all all 0.0.0.0/0 reject
host all all ::/0 reject
```

**上から順に、接続の条件と照合する**

PostgreSQLは、接続方法・DB名・DBロール・送信元が最初に一致した行を使う。認証に失敗しても、下の行でやり直さない。ここでは、次の接続を例に読む。

1. **DBサーバー内の管理接続。** `sudo -u postgres psql` を実行すると、同じサーバー内のpsqlからUnixソケットで接続するため `local` が対象になる。最初の行はDBロールpostgresを指定する接続に一致する。`peer` はOSから得たユーザー名とDBロール名を照合する方式で、この例ではOSユーザーpostgresをDBロールpostgresとして認証する。

2. **ほかのDBロールによるサーバー内の接続。** 例えば同じDBサーバー内から `catalog_practice_app` でUnixソケット接続すると、最初のpostgres限定の行には一致せず、次の `local all all reject` で拒否される。先に一致したpostgresの管理接続が、この行で再び拒否されることはない。

3. **Webサーバーからの接続。** `host` はTCP/IPの接続を表す。ここではVPC内のTCP接続を受け付ける。送信元が `10.20.1.20`、DBが `jdu_catalog_practice`、ロールが `catalog_practice_app` なら、対応するhost行でSCRAMのパスワード認証を行う。もう1行は、同じDBに構築用ロールで接続するときに使う。

4. **許可した組み合わせ以外のTCP接続。** 例えば踏み台サーバー `10.20.1.10` からの接続は、許可した2行の送信元と一致しない。末尾の `host all all 0.0.0.0/0 reject` でIPv4接続を拒否する。最後の `::/0` はIPv6接続を拒否する。`host` には同じサーバー内のTCP接続も含まれ、localとの違いは接続方式にある。

認証方式の綴りは **`scram-sha-256`**。`scream-sha-256` と書くと認証方式が不明となり、PostgreSQLを起動できない。

編集後は Ctrl+O → Enter で保存し、Ctrl+X でnanoを閉じる。

**期待する結果と読み方:**

PostgreSQLは上から読んで最初に一致した行を使う。許可する行を先に置き、その他の接続は末尾の `reject` で拒否する。

#### P3.4 PostgreSQLを再起動して設定を確認する

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

再起動して、保存した待受設定と接続許可を反映する。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. postgresql@16-main を再起動して設定を読み直す。
sudo systemctl restart postgresql@16-main
# 2. postgresql@16-main の現在の起動状態を読む。
systemctl is-active postgresql@16-main
# 3. PostgreSQL が 10.20.2.20:5432 で待ち受けていることを確認する。
sudo ss -lntp
# 4. OSユーザーpostgresでpsqlを起動し、以下のSQLを実行してパスワード情報の保存方式を確認する。
sudo -u postgres psql -X -d postgres -c "SHOW password_encryption;"
# 5. OSユーザーpostgresでpsqlを起動し、以下のSQLを実行してpg_hba.confの設定エラーを確認する。正常なら0行。
sudo -u postgres psql -X -d postgres -c \
  "SELECT line_number,error FROM pg_hba_file_rules WHERE error IS NOT NULL;"
```

**期待する結果と読み方:**

サービスは `active`。待受は `10.20.2.20:5432`、パスワードの保存方式は `scram-sha-256`、接続許可ファイルのエラーは `(0 rows)`。

#### P3.5 練習用DBとロールを作り、publicスキーマの所有者を設定する

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

DBサーバーの端末で `psql` を開く。`postgres=#` が表示されたら、`catalog_practice_setup` と `catalog_practice_app` を作り、`catalog_practice_setup` を所有者にして練習用DB `jdu_catalog_practice` を作る。続けて `\connect` で練習用DBに切り替える。表示が `jdu_catalog_practice=#` に変わったら、`ALTER SCHEMA` を入力して `public` スキーマの所有者も `catalog_practice_setup` にする。`\dn public` で所有者を確認し、`\q` で端末に戻って残りの権限を配布済みのSQLで設定する。

![DBサーバーのpsqlでロールとDBを作る。練習用DBへ切り替え、ALTER SCHEMAでpublicスキーマの所有者を設定する。](../../assets/ja/p3-step-5.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. DBのOS端末からpostgresとしてpsqlを開く。以降はpsql内で操作する。
sudo -u postgres psql -X -d postgres
```

ここからはpsql内で入力する

```sql
-- 2. ログインできるDBロール catalog_practice_setup を作る。
CREATE ROLE catalog_practice_setup LOGIN;
-- 3. ログインできるDBロール catalog_practice_app を作る。
CREATE ROLE catalog_practice_app LOGIN;
-- 4. 構築用ロールを所有者にして練習用DBを作る。
CREATE DATABASE jdu_catalog_practice OWNER catalog_practice_setup ENCODING 'UTF8' TEMPLATE template0;
-- 5. 作成した練習用DBへ切り替える。
\connect jdu_catalog_practice
-- 6. 接続中のDBでpublicスキーマの所有者を変更する。
ALTER SCHEMA public OWNER TO catalog_practice_setup;
-- 7. publicスキーマの所有者を表示する。
\dn public
-- 8. psqlを終了し、同じDBサーバーのOS端末へ戻る。
\q
```

`\q` でOS端末に戻ったら、以下を実行してDBと `public` スキーマの権限をまとめて設定する。`python3` は練習用の名前に合わせたSQLを用意し、`psql` が練習用DBで実行する。

```bash
# 9. 作業場所を /var/lib/jdu-web/lesson-resources-r1/app へ移す。
cd /var/lib/jdu-web/lesson-resources-r1/app
# 10. DBへの接続権限と、catalog_practice_app に public スキーマの使用権限（USAGE）を与えるSQLを生成し、postgres経由で指定DBへ適用する。
python3 -B profile_sql.py --profile practice 02_prepare_schema.sql | sudo -u postgres \
  psql -X -v ON_ERROR_STOP=1 -d jdu_catalog_practice
```

**期待する結果と読み方:**

`ALTER SCHEMA` が表示され、`\dn public` の `Owner` 欄は `catalog_practice_setup` になる。配布済みのSQLを適用すると、最後に `ALTER ROLE` が2回表示される。

#### P3.6 それぞれのDBロールにパスワードを設定する

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

DBサーバーの端末で `psql` を開く。`\password` を1行ずつ実行し、ロールごとに4文字以上のパスワードを設定する。確認のため、各ロールのパスワードを2回入力する。入力した文字は画面に表示されない。ここで設定したパスワードはP4でも使う。

![DBサーバー内のpsqlで、各DBロールのパスワードを設定する。PostgreSQLはSCRAM方式のパスワード情報を保持し、入力した文字は端末に表示しない。](../../assets/ja/p3-step-6.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. DBのOS端末からpostgresとしてpsqlを開く。以降はpsql内で操作する。
sudo -u postgres psql -X -d postgres
```

ここからはpsql内で入力する

```sql
-- 2. psql内で catalog_practice_setup のパスワードを非表示入力する。
\password catalog_practice_setup
-- 3. psql内で catalog_practice_app のパスワードを非表示入力する。
\password catalog_practice_app
-- 4. psql内で練習用DB roleの属性と権限を確認する。
\du catalog_practice_*
-- 5. psqlを終了し、同じDBサーバーのOS端末へ戻る。
\q
```

**期待する結果と読み方:**

`\du` に `catalog_practice_setup` と `catalog_practice_app` が表示される。

#### P3.7 Webサーバーから練習用DBに接続する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

P0と同じ方法でWebサーバーのSession Managerを開く。`psql` で最初はDBサーバーの内部IP、次はP2で登録した `practice-db.lab.test` を指定する。パスワードを聞かれたら、P3.6で `catalog_practice_app` に設定したものを入力する。

![WebサーバーのpsqlからDBサーバーのTCP 5432番ポートへ接続する。名前で接続する場合は内部DNSから10.20.2.20を取得する。SQLの実行結果はWebのpsqlへ返る。](../../assets/ja/p3-step-7.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 配布サーバーから postgresql-client-16 をインストールする。
sudo apt-get install postgresql-client-16
# 2. Webから指定DBへ既存パスワードで接続し、SELECT結果を読む。
psql -X -h 10.20.2.20 -U catalog_practice_app -d jdu_catalog_practice -W -c \
  'SELECT current_database(),current_user,1 AS value;'
# 3. 通常のresolverで practice-db.lab.test のIPv4を調べる。
getent ahostsv4 practice-db.lab.test
# 4. Webから指定DBへ既存パスワードで接続し、SELECT結果を読む。
psql -X -h practice-db.lab.test -U catalog_practice_app -d jdu_catalog_practice -W -c \
  'SELECT current_database(),current_user,1 AS value;'
```

**期待する結果と読み方:**

どちらの接続でもDBは `jdu_catalog_practice`、ロールは `catalog_practice_app`、SQLの結果は `1` と表示される。

**うまくいかないとき:**

内部IPで成功し、名前で失敗する場合は、P2で設定した通常の名前解決と練習用のDB名を確認する。認証が拒否される場合は接続元・DB・ロール・パスワードを確認する。DBをInternetへ公開して試さない。

#### P3.8 採点に使うDBパスワードをWebサーバーに保存する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

P3.7で接続に成功したら、同じWebサーバーの端末で下の保存コマンドを実行する。P3.7で使った `catalog_practice_app` のパスワードを、表示される2つの入力欄に同じように入力する。入力した文字は表示されない。採点では、保存したパスワードで接続できることを確認してから、誤ったパスワードや許可していないロール・DBへの接続が拒否されるかを確認する。保存完了のメッセージが出たら、自分のPCの採点ページでP3を確認する。

![Webサーバーの端末でP3.6の既存パスワードを入力し、database_secret.pyがWeb内のroot専用ファイルへ保存する。DB側のパスワードを設定する作業はP3.6で行っている。](../../assets/ja/p3-step-8.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 既存の練習用DBパスワードを非表示入力し、Web内だけに保存する。
sudo python3 -B /var/lib/jdu-web/lesson-resources-r1/database_secret.py --profile \
  practice
```

**期待する結果と読み方:**

端末に `Complete: The existing database password has been saved on the Web server for grading.` と `D11_EXISTING_DB_PASSWORD_STORED_LOCALLY` が表示され、採点ページでP3の9項目を確認できる。

**うまくいかないとき:**

既存fileありなら再生成しない。P4では同じDB passwordをapp設定にも入力する。M3はmission用の別DB/roleで構築する。

### 出力の読み取り例（入力しない）

```text
current_database    | current_user         | value
jdu_catalog_practice | catalog_practice_app | 1
```

SELECT結果の読み方の例。列の幅や罫線は実際と異なってよい。DB名・role名・value=1を確認する。table編集の許可を証明する結果ではない。

## P4 教員アプリをWeb・DBへ接続する

**このPractice4で作業すること**

Webサーバーで備品管理アプリを起動し、DBサーバーにつなぐ。公開の一覧と、踏み台サーバーから使う管理画面を用意する。

### 今回の見取り図

![公開サブネットのWebサーバーへ一般利用者が接続し、管理者は同じ公開サブネットの踏み台を経由する。Webサーバーは非公開サブネットのDBへ接続する。](../../assets/ja/p4.png)

**操作を始める前に、3つの補助プログラムの役割を確認する**

- **`configuration.py`（P4.4〜P4.5、Webサーバー）**　練習用DBの名前とロールを選び、P3で設定したパスワードを非表示で受け取る。Djangoの秘密鍵も用意して、通常用と初期設定用の接続設定を `root` 専用のファイルに保存する。
- **`manage_secure.py`（P4.5、P4.7、Webサーバー）**　`root` の権限で設定ファイルを読み、OSユーザー `catalog` に切り替えてから、指定されたDjangoの操作を実行する。
- **`profile_sql.py`（P4.6、DBサーバー）**　配布済みの `03_runtime_grants.sql` を、選んだプロファイルのDB名とロール名に合わせて出力する。SQLを適用するのは、次にその出力を受け取る `psql`。

### 解答例（操作手順）

#### P4.1 アプリに必要な名前解決とPythonパッケージを準備する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

初めにWebサーバーからDBと管理画面の名前を解決する。続けて、配布サーバーからPython環境を作るためのツールをインストールし、備品管理アプリとPythonパッケージを展開する。

![名前解決とパッケージの準備。端末で接続先の名前を調べる。配布サーバーからPython用のツールを入れる。提供されたアプリとwheelを確認して展開する。](../../assets/ja/p4-step-1.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 通常のresolverで db.lab.test のIPv4を調べる。
getent ahostsv4 db.lab.test
# 2. 通常のresolverで admin.lab.test のIPv4を調べる。
getent ahostsv4 admin.lab.test
# 3. 配布サーバーから python3-venv python3-pip をインストールする。
sudo apt-get install python3-venv python3-pip
# 4. 署名・hashを確認してアプリと固定wheelを教材領域へ展開する。
sudo python3 -B /var/lib/jdu-web/lesson-resources-r1/offline_assets.py --wheels
# 5. /var/lib/jdu-web/lesson-resources-r1/app に配置されたサーバー構築用ファイルを一覧する。
ls /var/lib/jdu-web/lesson-resources-r1/app
# 6. /var/lib/jdu-web/lesson-resources-r1/wheels に配置されたサーバー構築用ファイルを一覧する。
ls /var/lib/jdu-web/lesson-resources-r1/wheels
```

**期待する結果と読み方:**

`db.lab.test` は `10.20.2.20`、`admin.lab.test` は `10.20.1.20`。端末に `PUBLIC_APP_RESOURCES_VERIFIED` と、wheel 7個の準備完了を示す `OFFLINE_WHEELS_READY=7` または `SIGNED_OFFLINE_WHEELS_READY=7` が表示される。

#### P4.2 アプリのファイルを配置して専用のPython環境を作る

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

アプリのファイルを `/opt/jdu-catalog/app` にコピーする。`venv` で専用のPython環境を作り、展開済みのパッケージを入れる。`pip` は外部サイトに接続せず、ファイルが指定のハッシュ値と一致することを確認してからインストールする。

![アプリの配置と専用Python環境。Web端末でアプリファイルをコピー。専用venvを作り、取得済みwheelから依存パッケージを入れる。](../../assets/ja/p4-step-2.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. /opt/jdu-catalog/app ディレクトリを作る。
sudo mkdir -p /opt/jdu-catalog/app
# 2. /opt/jdu-catalog/app の所有者とグループを root:root に変更する。
sudo chown root:root /opt/jdu-catalog/app
# 3. /opt/jdu-catalog/app の権限を 0755 に変更する。
sudo chmod 0755 /opt/jdu-catalog/app
# 4. ファイルを /opt/jdu-catalog/app/ にコピーする。
sudo cp -a /var/lib/jdu-web/lesson-resources-r1/app/. /opt/jdu-catalog/app/
# 5. アプリ専用のPython仮想環境を作る。
sudo python3 -m venv /opt/jdu-catalog/venv
# 6. 固定lock/hashと内部wheelだけでPython依存を導入する。
sudo /opt/jdu-catalog/venv/bin/python -m pip --isolated --no-cache-dir install \
  --no-index --find-links=/var/lib/jdu-web/lesson-resources-r1/wheels \
  --only-binary=:all: --require-hashes -r \
  /var/lib/jdu-web/lesson-resources-r1/requirements.lock
# 7. 導入済みPython依存パッケージの整合を検査する。
sudo /opt/jdu-catalog/venv/bin/python -m pip check
```

**期待する結果と読み方:**

最後の `pip check` で `No broken requirements found.` と表示される。

#### P4.3 アプリを実行するOSユーザーを作る

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

Webサーバーでアプリを動かすOSユーザー `catalog` を作る。続けて、CSSなどのファイルを集めるディレクトリを作り、`catalog` がその中に書き込めるように設定する。

![実行ユーザーと静的ファイルの置き場。Web端末で専用OSユーザーを作る。静的ファイルの置き場を作り、catalogが書き込めるようにする。](../../assets/ja/p4-step-3.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. ログイン用homeやshellを持たないアプリ専用catalogユーザーを作る。
sudo useradd --system --user-group --home-dir /nonexistent --no-create-home --shell \
  /usr/sbin/nologin catalog
# 2. /var/lib/jdu-catalog ディレクトリを作る。
sudo mkdir -p /var/lib/jdu-catalog
# 3. /var/lib/jdu-catalog の所有者とグループを root:root に変更する。
sudo chown root:root /var/lib/jdu-catalog
# 4. /var/lib/jdu-catalog の権限を 0755 に変更する。
sudo chmod 0755 /var/lib/jdu-catalog
# 5. /var/lib/jdu-catalog/static ディレクトリを作る。
sudo mkdir -p /var/lib/jdu-catalog/static
# 6. /var/lib/jdu-catalog/static の所有者とグループを catalog:catalog に変更する。
sudo chown catalog:catalog /var/lib/jdu-catalog/static
# 7. /var/lib/jdu-catalog/static の権限を 0755 に変更する。
sudo chmod 0755 /var/lib/jdu-catalog/static
# 8. catalogユーザーのUID・GID・所属グループを確認する。
id catalog
# 9. catalogのホームとログインシェルを確認する。
getent passwd catalog
```

**期待する結果と読み方:**

ユーザー `catalog` とログインシェル `/usr/sbin/nologin` が表示される。`/var/lib/jdu-catalog/static` の所有者とグループは `catalog`。

**うまくいかないとき:**

権限errorをchmod -R 777やcatalogのsudo追加で解決しない。対象directoryとownerを照合する。

#### P4.4 アプリの通常のDB接続を設定する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

AWSコンソールでWebサーバーの現在の公開IPv4アドレスを確認し、`YOUR-CURRENT-WEB-PUBLIC-IP` と置き換える。設定コマンドで入力を求められたら、DBサーバーのP3.6で `catalog_practice_app` に設定したパスワードを入力する。これはP3.7で練習用DBへの接続に使ったパスワードと同じ。作成した練習用の設定をアプリで使うように選ぶ。入力した文字は画面に表示されない。

![通常運用で使うDB接続設定。P3で設定した通常用ロールのパスワードをWeb端末から入力。次回起動で使う設定を選び、所有者と権限を表示する。](../../assets/ja/p4-step-4.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. AWS画面で確認した現在のWeb公開IPv4を変数へ入れる。
PUBLIC_WEB_IPV4='YOUR-CURRENT-WEB-PUBLIC-IP'
# 2. 練習用DBと通常用ロールを選び、非表示入力したパスワードと秘密鍵を設定に保存する。
sudo python3 -B /opt/jdu-catalog/app/configuration.py create-runtime --profile \
  practice --public-web-ipv4 "$PUBLIC_WEB_IPV4"
# 3. 保存した練習用設定を、次回起動で使う app.env に反映する。
sudo python3 -B /opt/jdu-catalog/app/configuration.py activate --profile practice
# 4. app.env の形式・接続先設定・権限を、秘密の値を表示せずに検査する。
sudo python3 -B /opt/jdu-catalog/app/configuration.py check --phase runtime
# 5. app.env の権限・所有者・グループを表示する。
sudo ls -la /etc/jdu-catalog/app.env
```

**期待する結果と読み方:**

`CATALOG_ENV_CREATED=practice`、`CATALOG_PROFILE_ACTIVATED=practice`、`CATALOG_ENV_VALID` が表示される。`ls -la` の行で、先頭が `-rw-------`（権限 `600`）、所有者とグループが `root root` になっていることを確かめる。

**うまくいかないとき:**

**パスワードを忘れた場合**は、P3.6で設定した `catalog_practice_app` のパスワードの控えを確認する。控えがなければ、DBサーバーの `psql` でP3.6と同じ `\password catalog_practice_app` を実行して再設定し、P3.7で接続を確認する。P3.8で保存済みの採点用パスワードも更新が必要になる。保存コマンドは既存ファイルを上書きしないので、更新方法は教員に確認する。

#### P4.5 備品管理アプリのテーブルと管理者を用意する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

一時設定の作成時に、P3の `catalog_practice_setup` のパスワードを入力する。コマンドを1行ずつ実行して、テーブルを作り、見本の備品を登録する。最後に `practice_admin` のパスワードを4文字以上で決め、同じ値を2回入力する。このLabのDBパスワードと同じ値でもよい。入力した文字は画面に表示されない。

![初期設定用ファイルとDBの準備。Web端末で構築用パスワードを入力して一時設定を作る。設定をrootで読み、catalogとしてDjangoの操作を実行する。](../../assets/ja/p4-step-5.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 構築用ロールと、その既存パスワードを使う一時ファイル setup.env を用意する。
sudo python3 -B /opt/jdu-catalog/app/configuration.py create-setup --profile practice
# 2. 構築用設定でアプリの設定エラーを検査する。
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup check
# 3. 教員提供migrationを実行し、対象DBへ必要な表を作る。
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup migrate
# 4. 提供済みの固定初期データを練習用DBへ登録する。
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup seed_catalog
# 5. アプリ管理者を作り、そのパスワードを非表示入力する。
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup create_lab_admin
```

**期待する結果と読み方:**

アプリ用テーブルが11個、見本の備品が3件作られる。管理画面では今回設定した `practice_admin` でログインする。

**うまくいかないとき:**

`PasswordConfirmationMismatch` が表示されたら、P3.6で `catalog_practice_setup` に設定したパスワードを、たずねられる2回とも同じように入力する。`create_lab_admin` のパスワード入力後に `CommandError` が出たら、4文字以上の同じ値を2回入力して、そのコマンドだけやり直す。

#### P4.6 アプリのDBロールに必要な権限を付ける

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

DBサーバーのSession Managerを開く。通常の備品管理で使う `catalog_practice_app` に、作成済みのテーブルを読み書きするための権限を付ける。先にSQLを表示し、次のコマンドで適用する。

![通常用DBロールへテーブル権限を付与。DB端末で練習用の権限設定SQLを表示する。同じSQLをpsqlへ渡し、PostgreSQLに適用する。](../../assets/ja/p4-step-6.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 作業場所を /var/lib/jdu-web/lesson-resources-r1/app へ移す。
cd /var/lib/jdu-web/lesson-resources-r1/app
# 2. DB名とロール名を practice 用にした権限設定SQLを表示する。
python3 -B profile_sql.py --profile practice 03_runtime_grants.sql
# 3. 生成したSQLをパイプで psql に渡し、練習用DBに適用する。
python3 -B profile_sql.py --profile practice 03_runtime_grants.sql | sudo -u postgres \
  psql -X -v ON_ERROR_STOP=1 -d jdu_catalog_practice
```

**期待する結果と読み方:**

`COMMIT` が表示される。備品テーブル `catalog_item` では読み取り・追加・変更・削除が許可される。

#### P4.7 アプリをsystemdサービスとして起動する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

WebサーバーでCSSなどをNginxが配信するディレクトリに集める。サービス定義を `/etc/systemd/system` にコピーし、systemdに読み込ませる。`enable --now` で現在の起動と、次回のOS起動時の自動起動を設定する。

![CSSなどの収集とサービス起動。Web端末で配信用ディレクトリに静的ファイルを集める。systemdへサービス定義を読み込ませ、アプリを起動。](../../assets/ja/p4-step-7.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. runtime設定でCSS等の静的ファイルを配信先へ集める。
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase runtime collectstatic
# 2. 管理者権限で /opt/jdu-catalog/app/config/jdu-catalog.service の内容を読む。
cat /opt/jdu-catalog/app/config/jdu-catalog.service
# 3. ファイルを /etc/systemd/system/jdu-catalog.service にコピーする。
sudo cp /opt/jdu-catalog/app/config/jdu-catalog.service \
  /etc/systemd/system/jdu-catalog.service
# 4. /etc/systemd/system/jdu-catalog.service の所有者とグループを root:root に変更する。
sudo chown root:root /etc/systemd/system/jdu-catalog.service
# 5. /etc/systemd/system/jdu-catalog.service の権限を 0644 に変更する。
sudo chmod 0644 /etc/systemd/system/jdu-catalog.service
# 6. 配置したsystemd unitファイルを管理機能へ読み込ませる。
sudo systemctl daemon-reload
# 7. jdu-catalog を今すぐ起動し、次回起動時も自動起動させる。
sudo systemctl enable --now jdu-catalog
# 8. jdu-catalog の現在の起動状態を読む。
systemctl is-active jdu-catalog
# 9. Gunicorn が 127.0.0.1:8000 で待ち受けていることを確認する。
sudo ss -lntp
```

**期待する結果と読み方:**

サービスは `active`。Gunicornは同じWebサーバーのNginxから接続できる `127.0.0.1:8000` で待ち受ける。

**うまくいかないとき:**

起動errorはjournalctl -u jdu-catalogを見る。秘密設定本文をlogへ貼らず、configuration.py checkで形式を確認する。

#### P4.8 Nginxに公開用と管理用の入口を設定する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

設定ファイルをコピーして、`sites-enabled` からシンボリックリンクを作る。設定を反映すると、80番ポートで公開一覧、踏み台サーバーからの8080番ポートで管理画面を開ける。Nginxはアプリ宛てのリクエストをGunicornへ転送する。

コピーした設定の `/practice.txt` と `/mission.txt` の2つのlocationを、下の内容へ置き換える。P1・M1の配信ディレクトリを引き継ぐための変更である。他の設定は保持する。

![Nginxの公開入口と管理入口。Web端末で設定を有効にして読み込ませる。一般利用者向けの入口。踏み台から使う管理入口。](../../assets/ja/p4-step-8.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 管理者権限で /opt/jdu-catalog/app/config/jdu-catalog.nginx.conf の内容を読む。
cat /opt/jdu-catalog/app/config/jdu-catalog.nginx.conf
# 2. ファイルを /etc/nginx/sites-available/jdu-catalog にコピーする。
sudo cp /opt/jdu-catalog/app/config/jdu-catalog.nginx.conf \
  /etc/nginx/sites-available/jdu-catalog
# 3. /etc/nginx/sites-available/jdu-catalog の所有者とグループを root:root に変更する。
sudo chown root:root /etc/nginx/sites-available/jdu-catalog
# 4. /etc/nginx/sites-available/jdu-catalog の権限を 0644 に変更する。
sudo chmod 0644 /etc/nginx/sites-available/jdu-catalog
# 5. 既定サイトのリンクを控えへ移す。既存の控えは上書きしない。
sudo mv -n /etc/nginx/sites-enabled/default /etc/nginx/default-site.before-p5
# 6. 配置したアプリ用サイト設定への有効化リンクを作る。
sudo ln -s /etc/nginx/sites-available/jdu-catalog /etc/nginx/sites-enabled/jdu-catalog
# 7. /etc/nginx/sites-available/jdu-catalog をnanoで編集する。
sudo nano /etc/nginx/sites-available/jdu-catalog
```

**nanoで設定する内容**

```text
location = /practice.txt { root /var/www/jdu-practice; try_files $uri =404; }
location = /mission.txt { root /var/www/jdu-mission; try_files $uri =404; }
```

設定を入力したらCtrl+O、Enterで保存し、Ctrl+Xで終了する。端末に戻って、続きのコマンドを実行する。

入力するコマンド（番号はこの手順内の順番）

```bash
# 8. Nginx設定の構文と参照ファイルを検査する。
sudo nginx -t
# 9. nginx を止めずに設定を再読込する。
sudo systemctl reload nginx
# 10. http://127.0.0.1/practice.txt へHTTPリクエストを送る。
curl -i http://127.0.0.1/practice.txt
```

**期待する結果と読み方:**

`nginx -t` が成功する。 `/practice.txt` にはHTTP `200` と `JDU WEB-02 practice: HTTP response verified.` が返る。同じ方法で `http://127.0.0.1/mission.txt` を開き、M1の本文も返ることを確かめる。

#### P4.9 管理画面から公開・非公開の備品を1件ずつ登録する

**実行環境:**

**踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）のFirefox（RDP）

**1. 自分のPCから踏み台へ接続する**

AWSコンソールで **EC2 → Instances** を開く。自分のLabで名前が `-bastion` で終わるインスタンスを選び、詳細画面の **Public IPv4 address** をコピーする。Windowsで **Windowsキー＋R** を押し、`mstsc /prompt` を実行する。**コンピューター** 欄にコピーしたアドレスを貼り付け、**接続** を押す。xrdpの画面で **Session** を `Xorg` にし、**username** に `labuser`、**password** に初回セットアップで決めたRDPパスワードを入力する。**OK** を押す。左上に **Applications** があるデスクトップが開けば接続できている。すでに開いていれば次へ進む。接続画面の例は [P0の手順3](p0.md) を参照。

**2. 踏み台のFirefoxで管理画面にログインする**

リモートデスクトップの左上から **Applications → Internet → FireFox** を選び、アドレス欄に `http://admin.lab.test:8080/admin/` を入力して Enter を押す。

![踏み台でFirefoxを開く場所。](../../assets/shared/firefox-launch-menu.png)

「JDU 備品管理」が表示されたら、必要に応じて上部の言語リンクを選ぶ。**ユーザー名** に `practice_admin`、**パスワード** に P4.5 の `create_lab_admin` で設定した管理画面用パスワードを入力し、**ログイン** を押す。

![備品管理のログイン画面。ユーザー名欄、パスワード欄、ログインボタンがある。](../../assets/shared/catalog-admin-login.png)

日本語表示の例。画面上部のIPアドレスは演習環境ごとに異なる。

**3. 公開と非公開の備品を1件ずつ登録する**

![ログイン後の備品管理画面。上部に言語切り替え、備品の行の右側に追加と変更がある。](../../assets/shared/catalog-admin-items.png)

ログイン後、**備品** の行にある **追加** を押す。「公開備品」の各枠から値を1つずつコピーし、同じ名前の入力欄に貼り付ける。**公開する** にチェックを入れ、**説明** は空欄のまま **保存** を押す。備品一覧に戻ったら、もう一度 **追加** を押し、「非公開備品」の値を貼り付ける。**公開する** のチェックを外して保存する。

![管理画面から備品を追加する経路。踏み台のFirefoxから管理画面で2件を登録する。公開備品の数量を変えて元に戻す。](../../assets/ja/p4-step-9.png)

##### 公開備品

**備品コード**

```copy-value
P5-PUBLIC-001
```

**備品名**

```copy-value
Practice keyboard
```

**数量**

```copy-value
4
```

**保管場所**

```copy-value
Training shelf A
```

**公開する** · チェックを入れる

##### 非公開備品

**備品コード**

```copy-value
P5-PRIVATE-001
```

**備品名**

```copy-value
Practice mouse
```

**数量**

```copy-value
2
```

**保管場所**

```copy-value
Training shelf B
```

**公開する** · チェックを外す

**期待する結果と読み方:**

保存後、備品一覧に2件のコードが表示される。公開備品のコード `P5-PUBLIC-001` をクリックし、**数量** を `5` に変えて **保存** を押す。一覧で `5` が表示されたら開き直し、`4` に戻してもう一度保存する。削除を試すときは、同じ手順で確認用の備品を別のコード `P4-DELETE-TEST` で追加する。その備品の編集画面で **削除** を押し、確認画面のコードを見てから確定する。一覧から確認用の備品が消えることを確かめる。

**うまくいかないとき:**

ログイン画面が開かないときは、踏み台のFirefoxで `http://` と `:8080/admin/` まで入力したかを確認し、P4.8 の Nginx 設定を見直す。画面は開くのにログインできないときは、P4.5 で管理者作成が完了したかと、そのとき設定したパスワードを確認する。

#### P4.10 内部名と公開IPv4で同じ公開ページを開く

**実行環境:**

- **踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）のFirefox（RDP）
- 自分のPCのブラウザー

**① 踏み台のFirefoxから内部の完全修飾ドメイン名（FQDN）で開く**

踏み台のリモートデスクトップでFirefoxの新しいタブを開き、アドレス欄に `http://web.lab.test/` と入力して Enter を押す。踏み台が使う内部DNSは、`web.lab.test` に対してWebサーバーの内部IPv4 `10.20.1.20` を返す。

**② 自分のPCのブラウザーから公開IPv4で開く**

1. 自分のPCでAWSコンソールの **EC2 → Instances** を開く。自分のLabで名前の末尾が **`-web`** のインスタンスを選び、詳細欄の **Public IPv4 address** をコピーする。
2. 自分のPCのブラウザーで新しいタブを開く。アドレス欄に `http://`、貼り付けたIPv4、最後に `/` を入力して Enter を押す。ウズベキスタンの回線からインターネット経由で、自分が構築したWebサーバーに届くことを確かめる。

**考えてみよう**　②でも `http://web.lab.test/` で開けないのはなぜだろう？

**答え**　`web.lab.test` のレコードは演習環境の内部DNSに登録してあり、公開DNSには登録していない。`.test` はテスト用に予約されたドメインなので、一般公開用には別のドメインを使う。インターネットから独自ドメインで開けるようにするには、ドメインを取得して公開DNSにレコードを設定する。独自ドメインの登録・更新には通常、年ごとに料金がかかる。

![同じ公開ページを開く2つの経路。① 踏み台から内部DNSで名前を引く。① 得られた内部IPv4で公開ページを開く。② 自分のPCから公開IPv4へアクセスする。](../../assets/ja/p4-step-10.png)

**期待する結果と読み方:**

どちらの経路でもログインせずに同じ備品一覧が開く。`P5-PUBLIC-001` は数量 `4` で表示され、`P5-PRIVATE-001` は表示されない。

**うまくいかないとき:**

②で開けないときは、`http://` とWebサーバーの現在の公開IPv4を使っているか確認する。②だけHTTP 400が出る場合は、P4.4で設定した公開IPv4が現在の値と同じか教員と確認する。

#### P4.11 採点ページでP4を採点する

**実行環境:**

自分のPCのブラウザ：Web Portal

自分のPCで採点ページの **P4** を開き、**採点する** を押す。`practice_admin` のパスワードを入力し、**このパスワードで採点する** を押す。

**期待する結果と読み方:**

結果を課題画面で確認する。

## P5 構築用の設定を片付け、権限と公開範囲を最小限に絞る

**このPractice5で作業すること**

DBにテーブルを作るときは、構築用ロール `catalog_practice_setup` の強い権限を使った。通常の備品管理には、テーブルを作る権限は必要ない。

そこで、構築用ロールはテーブルの所有者として残し、**このロールでのログインを止める**。Webサーバーからは、**初期設定用のファイルを2つ削除する**。

アプリが `catalog_practice_app` の最小権限で動くことと、公開ページから管理画面や設定ファイルを開けないことを確認する。

### 今回の見取り図

![公開サブネットのWeb・踏み台と、非公開サブネットのDBを示す。公開側から管理画面へのアクセスを拒否し、構築用DBロールをNOLOGINにする。](../../assets/ja/p5.png)

### 解答例（操作手順）

#### P5.1 アプリがDBでできる操作を調べる

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

DBサーバーの端末で `psql` を開く。`\du` で練習用ロールの属性、`\dp` でテーブルごとのアクセス権限を確認する。

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. DBのOS端末からpostgresとしてpsqlを開く。以降はpsql内で操作する。
sudo -u postgres psql -X -d jdu_catalog_practice
```

ここからはpsql内で入力する

```sql
-- 2. psql内で練習用DB roleの属性と権限を確認する。
\du catalog_practice_*
-- 3. psql内でpublic schemaのテーブル権限を読む。
\dp public.*
-- 4. psqlを終了し、同じDBサーバーのOS端末へ戻る。
\q
```

**期待する結果と読み方:**

`\du catalog_practice_*` の一覧に `catalog_practice_app` と `catalog_practice_setup` の2行が表示され、`catalog_practice_app` の `Attributes` は空欄です。`\dp public.*` の一覧では、`Name` が `catalog_item` の行を探します。`Access privileges` に `catalog_practice_app=arwd/catalog_practice_setup` と出れば正解です。`a` は追加（INSERT）、`r` は読取り（SELECT）、`w` は変更（UPDATE）、`d` は削除（DELETE）です。アプリ用ロールの権限文字に一括消去（TRUNCATE）の `D` がないことも確認します。画面下に `:` や `(END)` が出たら、一覧を閉じるために `q` キーを押し、psqlに戻ってから `\q` を入力します。

![ロール一覧の例。catalog_practice_app と catalog_practice_setup の行を確認する。](../../assets/shared/p5-1-role-list.png)

ロール一覧の例。catalog_practice_app と catalog_practice_setup の行を確認する。

![テーブル権限の表示例（抜粋）。catalog_item のアプリ用ロールに arwd がある。](../../assets/shared/p5-1-table-privileges.png)

テーブル権限の表示例（抜粋）。catalog_item のアプリ用ロールに arwd がある。

#### P5.2 初期設定用のDBロールでログインできないようにする

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）

`catalog_practice_setup` は、テーブル作成などの初期設定に使うDBロールです。セットアップ完了後の日常運用では `catalog_practice_app` で接続します。構築用ロールはテーブルの所有者として保持し、`NOLOGIN` を設定して、このロールでのログインを止めます。

![構築用ロールの新規ログインを止め、アプリ用ロールの接続を残す。](../../assets/ja/p5-step-2.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 作業場所を /var/lib/jdu-web/lesson-resources-r1/app へ移す。
cd /var/lib/jdu-web/lesson-resources-r1/app
# 2. 構築用roleのログインを無効にするSQLを表示する。まだ適用しない。
python3 -B profile_sql.py --profile practice 04_disable_setup.sql
# 3. 構築用roleのログインを無効にするSQLを生成し、postgres経由で指定DBへ適用する。
python3 -B profile_sql.py --profile practice 04_disable_setup.sql | sudo -u postgres \
  psql -X -v ON_ERROR_STOP=1 -d jdu_catalog_practice
# 4. 初期設定用DBロールの属性を読み、ログイン不可を確認する。
sudo -u postgres psql -X -d jdu_catalog_practice -c '\du catalog_practice_setup'
```

**期待する結果と読み方:**

SQLを適用すると `ALTER ROLE` が表示されます。続けて同じDBサーバーの端末で手順4を実行し、`catalog_practice_setup` の `Attributes` 欄に **`Cannot login`** と出れば成功です。

#### P5.3 Webサーバーの初期設定用ファイルを片付ける

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

練習用の初期設定ファイル2つを削除する。次にアプリを停止し、P4で作った通常用の設定 `practice` を選んでから起動する。最後に、アプリのOSユーザー `catalog` がコードを書き換えられないことを確かめる。

![Webサーバーの /etc/jdu-catalog/ で setup.env と profiles/practice.setup.env だけを削除し、profiles/practice.app.env の設定を app.env に反映する。](../../assets/ja/p5-step-3.png)

入力するコマンド（番号はこの手順内の順番）

```bash
# 1. 指定したファイルの権限・所有者・グループ・名前を表示する。
sudo ls -la /etc/jdu-catalog/setup.env /etc/jdu-catalog/profiles/practice.setup.env
# 2. 表示して確認した2つの一時setup秘密ファイルだけを削除する。
sudo rm -- /etc/jdu-catalog/setup.env /etc/jdu-catalog/profiles/practice.setup.env
# 3. 指定したファイルの権限・所有者・グループ・名前を表示する。
sudo ls -la /etc/jdu-catalog/app.env /etc/jdu-catalog/profiles/practice.app.env \
  /etc/jdu-web/db-practice.runtime.env
# 4. jdu-catalog を停止してから使用する設定を選ぶ。
sudo systemctl stop jdu-catalog
# 5. 保存した練習用設定を、次回起動で使う app.env に反映する。
sudo python3 -B /opt/jdu-catalog/app/configuration.py activate --profile practice
# 6. app.env の形式・接続先設定・権限を、秘密の値を表示せずに検査する。
sudo python3 -B /opt/jdu-catalog/app/configuration.py check --phase runtime
# 7. 選んだ設定で jdu-catalog を起動する。
sudo systemctl start jdu-catalog
# 8. jdu-catalog の現在の起動状態を読む。
systemctl is-active jdu-catalog
# 9. catalogユーザーが書き込めるアプリのファイルやディレクトリを調べる。
sudo -u catalog find /opt/jdu-catalog/app -writable -print
```

**期待する結果と読み方:**

`CATALOG_PROFILE_ACTIVATED=practice` と `VALID` が表示され、アプリは `active` になる。手順1・3の `ls -la` では、各ファイルの行の先頭が `-rw-------`（権限 `600`）、所有者とグループが `root root` になっていることを確認する。最後の `find` では何も表示されない。

**うまくいかないとき:**

練習用以外の設定が有効なら、ここで止める。既に削除済みのファイルは削除し直さない。停止・設定の選択・設定チェックが失敗したら、原因を確認してからアプリを起動する。

#### P5.4 公開用の80番ポートで管理画面と設定ファイルが開けないことを確かめる

**実行環境:**

**踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）のFirefox（RDP）

RDPで開いた踏み台のデスクトップで **Applications → Internet → FireFox** を選ぶ。Firefoxが開いていれば、そのウィンドウを使う。

![踏み台のFirefoxからWebの80番へ接続し、公開一覧だけが開くことを確認する。](../../assets/ja/p5-step-4.png)

![踏み台のApplicationsメニューからFirefoxを開く。](../../assets/shared/firefox-launch-menu.png)

踏み台のApplicationsメニューからFirefoxを開く。

まずFirefoxのアドレスバーに `http://web.lab.test/` を入力し、公開の `Practice keyboard` が表示され、非公開の `Practice mouse` が表示されないことを確かめる。続けて表のURLを `http://` から1つずつ入力し、Enterを押す。

| 入力するURL | 画面で確かめること |
| --- | --- |
| `http://web.lab.test/admin/` | `404 Not Found` が表示される。 |
| `http://web.lab.test/app.env` | エラーページが表示される。 |
| `http://web.lab.test/static/app.env` | エラーページが表示される。 |

**期待する結果と読み方:**

表の3つのURLで、Webサーバーからエラーページが返れば確認できている。Firefoxに「サーバーが見つかりません」などが出たら、まず公開一覧が開けるかを確認する。

**うまくいかないとき:**

設定ファイルの内容が表示されたり、ファイルがダウンロードされたりしたら、共有せず、その場で教師に知らせる。

#### P5.5 セキュリティグループで不要な通信を禁止する

**実行環境:**

- **DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）
- **Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）

両方のサーバーのセキュリティグループ（SG）はEC2の画面で操作する。Session Managerでコマンドを実行するのは **DBサーバーだけ**。

管理者は踏み台サーバーのFirefoxからWebサーバーの管理画面（TCP 8080）を開く。DBサーバーの役割は、Webサーバーから届く備品の検索や登録の要求に応えることだ。DBサーバーから管理画面を開く必要はない。

そこで、**DBサーバーからWebサーバーの8080番への接続**を許可するSGのルールを削除する。対象は、説明欄が `JDU-P5-exercise` の送信ルールと受信ルールの2つだ。

![DBからWebへのTCP 8080を遮断する。踏み台からWebへのTCP 8080とWebからDBへのTCP 5432は残す。](../../assets/ja/p5-step-5.png)

##### 1. EC2でDBサーバーの送信ルールを確認する

**操作**

**EC2 → Instances** で名前の末尾が `-db` の行を探し、**Instance ID** をクリックする。詳細画面で **Security** タブを開く。

![DBインスタンスの詳細画面。下部のSecurityタブを開く。](../../assets/shared/p5-db-instance.jpg)

下にスクロールし、**Security details** の **Security groups** 欄を見る。

![Securityタブの全体画面。左下のSecurity groups欄を次の図で拡大する。](../../assets/shared/p5-db-security.jpg)

**拡大図 · Security groups**　括弧内の名前に **DbSg** を含むリンクをクリックすると、SGの設定画面が開く。`BootstrapSg` はそのままにする。

![Security groups欄の拡大図。DbSgを含むリンクを選ぶ。](../../assets/shared/p5-db-security-groups.png)

**DbSgの設定画面**　**Details** の下にある **Inbound rules** は受信、**Outbound rules** は送信のルールを表示する。**Outbound rules** をクリックする。

![DbSgの設定画面全体。Detailsの下に受信・送信のタブが並ぶ。](../../assets/shared/p5-db-sg.jpg)

**拡大図 · Outbound rules**

![送信ルールの拡大図。8080とJDU-P5-exerciseを同じ行で確認する。](../../assets/shared/p5-db-outbound-rules.jpg)

**期待する結果と読み方**

**Description** が `JDU-P5-exercise`、**Port range** が `8080`、**Destination** がWebサーバーのSG（`WebSg`）の行がある。宛先の名前が省略されていたら、**Description** とポート番号を目印にする。この行は手順5まで残す。

##### 2. DBサーバーの端末で、削除前の応答を確認する

**操作**

SGが通信を許可している間に、DBサーバーからのリクエストがWebサーバーのNginxまで届くかを確かめる。

**EC2 → Instances** でDBサーバー（`-db`）を選び、**Connect → Session Manager → Connect** を押す。開いた端末で次のコマンドを実行し、手順4で使うため端末を開いたままにする。

```bash
curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/
```

**期待する結果と読み方**

先頭に **`HTTP/1.1 403 Forbidden`** と表示されれば、削除前の確認は成功だ。SGが通信を許可しているため、リクエストはWebサーバーの8080番に届く。Nginxは管理画面へのアクセスを踏み台サーバー（`10.20.1.10`）からだけ許可している。今回はDBサーバーからアクセスしたので、**Nginxがアクセスを拒否し、403を返した**。

##### 3. EC2でWebサーバーの受信ルールを削除する

**操作**

![WebSgでDBからのTCP 8080の受信許可を削除する。DbSgの送信許可は残る。](../../assets/ja/p5-step-5-sg-3.png)

**EC2 → Instances** に戻る。**Name** の末尾が `-web` の行で、**Instance ID** をクリックする。

![Webサーバーの名前の末尾とインスタンスID](../../assets/shared/p5-web-list.jpg)

下にスクロールして **Security** タブを開く。**Security groups** で名前に **WebSg** を含むリンクをクリックする。

![SecurityタブとWebSgのリンク](../../assets/shared/p5-web-groups.jpg)

**Inbound rules** の表を右にスクロールする。TCP `8080` のうち、**Source** が `DbSg` のID、**Description** が `JDU-P5-exercise` の行を確認し、**Edit inbound rules** を押す。

![DBからの受信ルールとEdit inbound rulesボタン](../../assets/shared/p5-web-source.jpg)

編集画面で **Description** が `JDU-P5-exercise` のルールを探し、そのルールだけ **Delete** を押し、画面下の **Save rules** で保存する。

![JDU-P5-exerciseのポート、送信元、説明欄とDeleteボタン](../../assets/shared/p5-web-delete.jpg)

**期待する結果と読み方**

画面上部に緑色の完了メッセージが出る。`WebSg` の **Inbound rules** から `JDU-P5-exercise` の行が消える。同じTCP 8080でも、踏み台サーバー（`BastionSg`）からの受信を許可する行は残っている。

![保存後のWebSg。TCP 8080の受信は踏み台からの1行だけが残る。](../../assets/shared/p5-web-result.jpg)

##### 4. DBサーバーの端末で、削除後の結果を比べる

**操作**

![DBのcurlによる接続はDbSgを通過し、WebSgで止まる。Nginxに届かずタイムアウトする。](../../assets/ja/p5-step-5-sg-4.png)

手順2で開いたDBサーバーのSession Managerに戻り、同じコマンドをもう一度実行する。

```bash
curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/
```

**期待する結果と読み方**

約3秒後に **`curl: (28)`** と表示され、接続がタイムアウトする。今度はWebサーバーのSGがネットワークの段階で接続を止める。リクエストがNginxまで届かないため、手順2のような403も返ってこない。

##### 5. EC2でDBサーバーの送信ルールを削除する

**操作**

![DbSgでWebへのTCP 8080の送信許可も削除する。新しい接続はDB側で止まる。](../../assets/ja/p5-step-5-sg-5-outbound.png)

EC2に戻り、手順1と同じようにDBサーバーの **DbSg** を開く。**Outbound rules** タブで **Edit outbound rules** を押す。

![DbSgの送信ルール一覧。WebSg宛ての8080番と編集ボタン。](../../assets/shared/p5-egress-rules.jpg)

**Description** が `JDU-P5-exercise` のルールを探す。**Destination** が `WebSg` のID、**Port range** が `8080` であることを確認し、このルールの **Delete** を押す。

![WebSg宛ての送信ルールと、そのルールのDeleteボタン。](../../assets/shared/p5-egress-delete.jpg)

画面下の **Save rules** を押す。

![送信ルールの変更を保存するSave rulesボタン。](../../assets/shared/p5-egress-save.jpg)

**期待する結果と読み方**

`DbSg` の **Outbound rules** からも `JDU-P5-exercise` の行が消える。これでDBサーバーの送信側とWebサーバーの受信側の両方から、不要な許可を削除できた。

![保存完了の通知と、JDU-P5-exerciseが消えたDbSgの送信ルール一覧。](../../assets/shared/p5-egress-result.jpg)

**うまくいかないとき**

初めての作業で対象の行が見つからないときや、手順2でタイムアウトするときは、ほかの行を削除せず教師に知らせる。手順4でまだ403が返るときは、数秒待って再試行し、手順3の保存を確認する。すでに両方のルールを削除した場合は、手順4でタイムアウトを確認すればよい。

#### P5.6 秘密情報を保存したファイルの権限を確認する

**実行環境:**

**Webサーバー**（jdu-web-infrastructure-student-xxxxx-**web**）のSession Manager

![Webサーバー内で app.env を読み書きできるのは所有者の root だけ。アプリを実行する catalog は /opt/jdu-catalog/app 内に書き込めない。](../../assets/ja/p5-step-6.png)

P5.3で確認したアプリの設定ファイル `app.env` の権限をもう一度調べる。Webサーバーの端末で次の2行を実行する。

```bash
sudo ls -la /etc/jdu-catalog/app.env
sudo -u catalog find /opt/jdu-catalog/app -writable -print
```

1行目の結果が `-rw-------` で始まり、所有者とグループが `root root` なら、所有者の `root` だけがファイルを読み書きできる。2行目で何も表示されなければ、アプリを動かす `catalog` ユーザーが書き込めるファイルやディレクトリはアプリの中にない。

#### P5.7 PostgreSQLの接続ルールとロールの権限を確認する

**実行環境:**

**DBサーバー**（jdu-web-infrastructure-student-xxxxx-**db**）のSession Manager

P3.3で設定したDBサーバーの `pg_hba.conf` が接続ルールの編集先。DBサーバーのSession Managerで下のコマンドを実行する。コメント記号 `#` のない行に、練習用DB `jdu_catalog_practice`、ロール `catalog_practice_app`、WebサーバーのIP `10.20.1.20/32`、認証方式 `scram-sha-256` が並ぶことを確認する。接続後のSQL権限はP4.6でDBサーバーの `psql` から設定した。`arwd` はP5.1、構築用ロールの `Cannot login` はP5.2の結果で確認する。

```bash
sudo grep -n catalog_practice_app /etc/postgresql/16/main/pg_hba.conf
```

#### P5.8 SG変更後も踏み台から管理画面を使えることを確認する

**実行環境:**

**踏み台サーバー**（jdu-web-infrastructure-student-xxxxx-**bastion**）のFirefox（RDP）

![SG変更後も踏み台からWebサーバーの8080番で管理画面を開き、公開・非公開の両方の備品を確認できる。](../../assets/ja/p5-step-8.png)

P5.5で残した踏み台からの接続を確かめる。踏み台のFirefoxで `http://admin.lab.test:8080/admin/` を開き、P4.5で作った `practice_admin` でログインする。**備品** を開く。

一覧に公開の `Practice keyboard` と非公開の `Practice mouse` の両方があり、**追加** ボタンが表示される。備品コードをクリックして変更画面を開き、**削除** ボタンがあることを確認する。ボタンは押さずに一覧へ戻る。

#### P5.9 採点ページでアクセス制御を確かめる

**実行環境:**

自分のPCのブラウザ：Web Portal

採点ページでP5を開き、**採点する** を押す。`practice_admin` のパスワードを入力し、**このパスワードで採点する** を押す。採点では、正しいパスワードで管理画面に入れることと、ログインしていない状態では備品を追加・変更できないことを確認する。

**期待する結果と読み方:**

P5の16項目の結果が表示される。P5.5の演習用ルールが残っていると、成績の確定が保留される。

## 次回の再開・結果の確認

次回は本人のLabと同じ5台を起動し、running/SSM Onlineと現在の公開IPを確認する。Web Portalへ学校Googleでログインし、まずM0で準備確認する。作成・鍵生成・登録を毎回繰り返す必要はない。期限切れは教師へ更新を依頼する。

結果は自動保存される。処理中は「結果を更新する」、成績確認は「保存済み成績を見る」を使う。クリアした項目数と修正が必要な項目を見る。UNKNOWNは観測不能で、合格や0点を確定した意味ではない。未確認Mの確定済み点数は保持される。最新の評価可能な結果を使い、異なる回のPASSを合算したり自動で最高点を選んだりしない。

password/token/cookie/秘密鍵/env本文を提出物や会話へ送らない。

## 参考資料

- [Nginx Beginner’s Guide](https://nginx.org/en/docs/beginners_guide.html)
- [BIND 9: configurations and zones](https://bind9.readthedocs.io/en/v9.18.39/chapter3.html)
- [PostgreSQL 16: pg_hba.conf](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)
- [EC2 instance states](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
