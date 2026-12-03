# D12 P/M教材の確認範囲

## P3・M3のスキーマ所有者と採点用パスワード（2026-12-03）

P3.5で練習用DBに切り替え、psqlにALTER SCHEMAを直接入力して、\dn publicで所有者を確認します。残りの権限は配布済みSQLで適用します。M3では課題用のDBとロールで同じ操作を行い、Webサーバーでの接続確認と採点用パスワードの保存を別の手順にしました。

3言語のP3.5で入力するコマンドが一致することを確認しました。隔離したPostgreSQL 16でP3とM3のDBを作り、ALTER SCHEMA直後にスキーマの所有者が変わることと、配布済みSQLの適用後に所有者と権限が期待どおりであることを確認しました。稼働中のAWSで改訂後の通し演習は未実施です。

## PostgreSQLの接続許可をP3とM3に分ける（2026-12-03）

P3でWebサーバーから練習用DBへ接続する許可を2行設定し、M3で課題用DBの許可を2行追加します。4行の許可が写った設定後の画面はM3に置きました。採点処理は各課題のDB・ロールの許可を判定します。

## P3・M3のDB作成をpsqlで行う手順（2026-12-03）

P3.5でDBサーバーの端末からpsqlを開き、ロールとDBを作る3つのSQL文を直接入力します。作成後はOS端末へ戻り、配布済みのSQLでDBとpublicスキーマの所有者・権限をまとめて設定します。M3はP3.5を参照し、課題用のDB名とロール名で同じ操作を行います。P3.5の図と3言語の教材を更新しました。

Ubuntuの隔離したPostgreSQL 16で、練習用と課題用の両方について、DBとpublicスキーマの所有者、ロール属性、権限、検索先を確認しました。AWS上の通し演習は未実施です。

## P3の手順別コンポーネント図（2026-12-01）

P3.2・P3.3・P3.5・P3.6・P3.7・P3.8へ6図を追加しました。P3.1は既存の全体見取り図を使い、P3.4は新しい図を追加していません。3言語の18図は、AWS/VPC/対象サブネット/EC2と、その中の端末、設定ファイル、PostgreSQL、DBロール、DB、publicスキーマ、保存ファイルを分けて描いています。

P3.2はDB自身の待受とパスワード保存方式、P3.3は接続元WebのIP・DB・DBロールと認証方式をファイルに設定する操作です。図中の設定ファイルとPostgreSQLの関係は、P3.4の再起動で読み込む関係として説明しています。P3.5は提供SQLを生成してローカルのpsqlで実行し、二つのロール・DBを作り、既存publicスキーマの所有者と権限を整える作業を図示しました。DBロールは個別DBの中に閉じ込めず、PostgreSQL内の共有の管理対象として描いています。CONNECTはDB、USAGEはスキーマへ対応させています。

P3.6はDBロールのパスワード設定、P3.8はWeb内のroot専用ファイルへの既存パスワードの保存であることを分けています。P3.7にはWebのpsql・内部DNS・DBサーバーを配置し、名前解決とSQLの経路を描き分けました。提供SQL、設定例、パスワード保存helperの実際の保存先・所有者・権限と照合し、秘密の値を図へ含めていません。

Markdown・HTML・PDF・配布ZIPを同期。[今回の資料確認](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-12-01-p3-components.public.json)と[PDFの自動確認](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/rendering.public.json)を参照してください。実行コマンド・設定値・採点条件の変更とAWS操作はありません。教師による目視承認・母語校閲・変更後の通し演習は未実施です。

## P3.4のSQL実行コメント（2026-11-30）

手順4・5のコメントを、OSユーザーpostgresでpsqlを起動し、SQLを実行してパスワード情報の保存方式・pg_hba.confの設定エラーを確認する説明へ変更しました。コマンド・SQL・採点条件は不変です。日本語・ロシア語・ウズベク語の生成元、個別/統合Markdown、HTML、PDF、配布ZIPを同期。[今回の資料確認](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-30-p3-sql-comments.public.json)を参照してください。実機操作は行っていません。

## P3の設定編集と変更前・変更後の画面（2026-11-30）

P3.2のバックアップ・nanoのコマンドに番号付きコメントを追加し、Connection Settingsの待受IP・ポート、Authenticationのpassword_encryptionを別々に説明しました。提供された画面画像4枚と、最新のscram-sha-256修正済みHBA画像を含む比較画像2枚を追加しています。

P3.3の問題文には、有効な接続ルールを掲載した8行へそろえ、初期設定のreplication用3行も削除することを明記しました。変更後の画像も本人が削除・restartした後の8行だけの状態へ更新しました。local/hostの違い、OSユーザーpostgresをpeerで照合する管理接続、ほかのlocal接続の拒否、Webの10.20.1.20からDB名・DBロールを指定するSCRAM接続、その他のIPv4/IPv6接続の拒否を具体例で説明しました。最初に一致した行で認証し、失敗しても後続へ移らないことを[PostgreSQL 16の接続ルール](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)と[peer認証](https://www.postgresql.org/docs/16/auth-peer.html)へ照合しています。

準備helperはアプリ・SQLファイルの準備完了をCompleteで明示し、PUBLIC_APP_RESOURCES_VERIFIEDも保持しました。旧環境のno application installedを含むメッセージも、ファイルの検証・展開の成功を示すと説明しています。新しい初回セットアップが同じGitHub refから取得する公開helperと、教材用の照合hashを同期しました。既存EC2内のhelperを自動更新したという意味ではありません。

3言語の原稿・生成元・個別/統合Markdown・HTML・6冊のPDF・配布ZIPを同期。[資料の自動確認](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-30-p3-editors.public.json)と[PDFの自動確認](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/rendering.public.json)を参照してください。採点条件・署名済み配布物は変更していません。本人が認証方式の綴りを修正し、こちらはDBの起動状態active・10.20.2.20:5432の待受・readyログと調査文字列が設定ファイルにないことを読取り確認しました。今回の変更後教材の通し演習、教師目視承認、母語校閲は未実施です。

## DNSの採点基準の説明（2026-11-30）

P2・M2の採点画面で、問い合わせ元の踏み台／Webサーバー、内部DNSの宛先10.20.2.10、UDP／TCPの53番ポート、課題ごとの対象名を明記しました。P2はguide.lab.testとpractice-db.lab.test、M2は指定された6件を確認します。採点内部の集計方針を説明していた文は学生向けの基準から除きました。M2の13項目・13点は維持しています。P1はNginxの課題であり、DNSの設定項目をP1で完了した扱いにはしていません。

日本語・ロシア語・ウズベク語の個別／統合Markdown・HTML・Mission PDF・配布ZIPと、初回構築時に使用する採点画面のソースへ反映しています。課題の操作コマンドと採点処理の合否条件は変更していません。課題の採点が完了していても環境の確認で保留になった場合は、採点できない項目がある場合と区別して表示します。母語校閲・教師による目視承認は別途行います。

## 現行の採点範囲（2026-11-27）

P0〜P5・M0〜M5はすべて採点し、Pの60点とMの63点を合計した123素点で集計します。過去の62点・61点・64点、およびPracticeを加算しない記載は旧方針の履歴です。現行の配点は[配点定義](../curriculum.json)を参照してください。

同日、P2・M2の見取り図に公開／非公開サブネットを追加しました。踏み台・Webを公開サブネット、内部DNSを非公開サブネットに配置し、Web・踏み台の位置はP1とそろえています。3言語のMarkdown・HTML・PDF・配布ZIPへ反映しました。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-27.public.json)。

## P3〜P5・M3〜M5の見取り図（2026-11-27）

3言語の18図にAWS・VPC・公開／非公開サブネットの枠を設けました。Webサーバーは公開サブネットの右上、踏み台サーバーは同じ公開サブネットの左下に配置し、DNS・DBサーバーは非公開サブネットへ配置しています。HTTP・RDP・DNS・SQLの矢印とポート番号を示し、Webサーバー内のソフトウェアとサーバー間の通信も分けています。

課題の操作手順と採点条件は変更していません。画像の代替説明、個別ページ、統合Markdown、HTML、6冊のPDF、配布ZIPへ反映しました。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-27-later-subnets.public.json)。教員の目視確認と学生の通し試験は別途行います。

## P3の配布サーバーとパッケージ取得（2026-11-27）

P3の見取り図に非公開サブネットの配布サーバー（10.20.2.30）を追加し、DBサーバーへPostgreSQLのパッケージを渡す経路をAPT・HTTP・TCPの80番ポートで示しました。インストールの操作手順と採点条件は変更していません。日本語・ロシア語・ウズベク語の個別／統合Markdown、HTML、PracticeのPDF、配布ZIPを同期しました。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-27-p3-packages.public.json)。教員の目視確認と学生の通し試験は別途行います。

## P3のインストールコマンド簡略化（2026-11-27）

P3のDBサーバーとWebサーバーで実行するPostgreSQLインストールの2か所から、必須ではない `--no-install-recommends` を外しました。配布パッケージ収集の設定は推奨パッケージを含みます。3言語の原稿・HTML・Practice PDF・配布ZIPと生成元を同期しました。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-27-p3-install.public.json)。稼働中のAWSでの追加インストール試験は実施していません。

## P/M全資料のインストールコマンド簡略化（2026-11-27）

P0〜P5・M0〜M5の全説明資料を確認し、残っていたP2・P4の推奨パッケージ抑制オプションを削除しました。日本語・ロシア語・ウズベク語の個別／統合Markdown、HTML、Practice PDF、配布ZIP、生成元を同期しました。全言語のP/M統合原稿に同オプションが再混入しないことを自動検査します。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-27-simple-installs.public.json)。稼働中のAWSは変更していません。

## P2・M2のIPアドレスと説明図の点検（2026-11-27）

設定例・Aレコード・問い合わせ先・OSのDNS設定・採点条件・構築時の固定IPを照合し、IP値の不一致はありませんでした。P2.2では問い合わせ元ACL、DNS自身の待受、外部名の転送先を表で区別し、P2.5ではdigの問い合わせ先と回答のIPを説明しました。M2の表には対応するサーバーを併記し、同じWebサーバーの2つの名前と、P2で登録済みのdns.lab.testを重複追加しないことを明記しました。

3言語のP2・M2の6図は、公開／非公開サブネットとサーバーの位置を保ち、DNSの待受とforwardersを明示しています。P2はguide.lab.test、M2はweb.lab.testでのHTTP閲覧を示しました。個別／統合Markdown・HTML・6冊のPDF・配布ZIP・生成元を同期し、IPと採点条件の一致を自動検査します。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-27-dns-ip-audit.public.json)。設定例の実行コマンド、採点条件、稼働中AWSは変更していません。

## P2の手順別図・設定説明・Firefox起動案内（2026-11-30）

P2.1のコメントを、設定を誤った場合に戻すためのバックアップという目的が伝わる表現にしました。P2.3の4コマンドには通し番号と操作目的を付け、nanoへ入力する設定本文を保ったまま、ゾーン宣言・転送／更新制限・TTL・SOA・シリアル番号・NS・Aレコードの意味を説明しています。P2.3の「うまくいかないとき」は削除しました。

P2.1〜P2.3、P2.4、P2.5、P2.6、P2.7〜P2.8の5種類の図を、3言語で追加しました。DNS自身への設定・サーバー内部のdig・他サーバーからのdig・各OSのDNS設定・curlとFirefoxによる名前解決後のHTTPを分けています。Firefoxの起動は、本人のウォークスルー環境で取得したApplications → Internet → FireFoxの実画面を赤枠付きで掲載しました。URL入力のスクリーンショットは追加していません。

個別／統合Markdown、HTML、Practice PDF3冊、配布ZIP、生成元を同期しました。実行コマンド、設定本文、採点条件、稼働中AWSは変更していません。[今回の資料検査](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/course/labs/validation-2026-11-30-p2-illustrated.public.json)。教員の目視確認・母語校閲は別途です。本人によるP2通し実施の報告を、今回の改訂後教材の追加通し試験と混同しません。

## 練習番号と課題番号の対応

DB接続をP3／M3、備品管理アプリの配置をP4／M4、公開範囲と最小権限をP5／M5と表示します。P4の練習用アプリをP5で整理し、M4で課題用DBに切り替える順序です。採点処理では既存の内部IDを使うため、保存済みの成績や署名済み配布物の番号は従来どおりです。

## 2026-11-26の練習手順の改訂

P0・P1で使った書き方に合わせ、現在のP2〜P5の32手順を日本語・ロシア語・ウズベク語で改訂しました。作業するサーバー、端末で実行するコマンド、設定ファイルに入力する内容、確認できる結果を区別しています。P4で備品の数量変更を、P5でアプリのOSユーザーがコードを書き換えられないことの確認を扱います。

3言語の実行コマンドとリンクを照合し、教材の自動検査4,535件に合格しました。6冊のPDFを全155ページ画像化し、文字の枠外配置は0件でした。今回の手順を使ったAWSでの通し確認、母語話者による校閲、教員の目視確認は未実施です。

## 2026-11-20の接続課題

P0はWebサーバー、M0はDBサーバーの確認用ファイルを採点します。配点は各1点、現行の自動採点は計61素点です。旧署名版の報告と成績は変更していません。今回のチェッカーと課題画面はローカルで確認し、稼働中のAWSへの適用と実機での通し確認は未実施です。以下は以前の制作・検証記録です。


## 2026-11-13：P3/M3の削除・教材r1.5

本人指示により停止・再開のP3/M3を現行教材から削除し、三言語の一覧・前後リンク・通読版・HTML・6 PDF・zipを更新した。P/M3は欠番。P0/M0と5組のP/Mを残し、現行順序はDNSからDBへ直接進む。現行は59素点、44手順、各言語139コマンド、課題別36ページ・36図。旧署名registryと初期配布物のbyteは保持し、現行の教材・成績集計は退役したM3を除く部分集合を使う。過去のM3記録は削除しない。

教材の自動確認3687項目と32個のbash枠の構文検査に合格。6 PDFの全171ページを画像化し、文字の枠外配置は0件。処理側の95件、Webの80件のローカル/模擬テストに合格。P3/M3の直接指定拒否、過去62点の記録を59点として表示すること、M3未提出・未確認が修了を妨げないこと、残る課題の未提出は判定に残すことを検査した。実AWSへの更新適用・新しい実機受入、教師目視、学生試読、母語校閲は未実施。以下は旧版の制作履歴。

## 2026-11-03：教材r1.4の番号付きコメント・課題図

各言語153コマンドに操作の目的と番号を付け、P0〜P6/M0〜M6へ各1図、3言語計42図を追加しました。図は開始状態・今回の操作・確認結果・次の課題を示し、主な対象と通信先/ポートを区別します。編集可能なSVGと閲覧PNGを同じ生成元から出力します。HTML・PDF・zipも同期しています。

コマンドの実行部分、元の構築手順・説明、62項目/62素点、署名配布7ファイルのbyteは保持。SQL端末内のコメントには`--`、shellには`#`を使い、各手順内で番号を振り直します。設定ファイル本文はコマンド扱いにしていません。PDFでもコメントと対応コマンドの対を改ページで分離しません。

教材検査は[validation.public.json](validation.public.json)、全PDFページの画像化・文字枠外は[rendering.public.json](rendering.public.json)、元版との照合は[今回の記録](reviews/2026-11-03-command-comments-diagrams.public.json)を参照。AWS資源・採点処理は変更していません。SGの手動設定を採点する課題は現行にはなく、本人の「そのまま進める」に従い今回追加しません。母語校閲・教師承認・新規学生による49手順の通し試読は未実施です。

## 2026-11-03：教材r1.3のページ整理と案内修正

日本語・ロシア語・ウズベク語の各P0〜P6/M0〜M6を、計42の課題別ページへ整理しました。一覧と共通準備を追加し、GitHubではMarkdownを読める入口に統一しました。通読版・HTML・6 PDF・配布zipも同じ原稿から更新しています。

- 配布期限の旧表記を除き、2027年1月31日末（UZT）へ統一。
- 各課題の確認・成績閲覧をブラウザへ統一。P3/M3の停止前後の記録、P5/M5/P6/M6の既存アプリパスワード入力も本文へ統合。
- 49手順の説明と40のサーバー・設定用コード枠を保持。P0.1のCloudShell導入確認と、採点用CLIの案内だけを現在の手順へ更新。
- 固定62項目・62素点、署名配布7ファイルのbyteは保持。AWS資源・採点処理は変更なし。
- 教材の自動検査3,099件、Bash32枠の構文が合格。6 PDF・全146ページを画像化し、文字枠外0。

[修正内容](reviews/2026-11-03-readability-r13.md) / [修正前との照合](reviews/2026-11-03-readability-r13.public.json) / [教材検査](validation.public.json) / [PDF検査](rendering.public.json)。

**全49手順の新規学生通し試読・母語校閲・教師の教材承認は未実施です。** 以下は実機受入と旧版検査の履歴で、教材の案内・ページ構成については上記r1.3を優先します。

## これまでの検証記録

> 2026-10-30追補：初期CloudFormation後にブラウザで確認する手順を日本語・ロシア語・ウズベク語で追加。元のP/M本文・PDFと初期署名物は参照版として保持し、採点CLI/URLコピーを追補の手順へ置き換えます。指定環境のM3/M5/M6・原本保存・本人/教師表示は[実受入](../../development/web_portal_poc/verification/2026-10-30-browser-special-checks-accepted.public.json)を参照。教材全手順の新規学生通し試験・母語校閲・教員目視確認を完了済みとはしません。


## 2026-11-03：期限更新と教材配置の実受入

同日の追加受入：本人承認の元5台置換後、新5台/96GiB・全SSM・内部SSH・RDP/Firefox・採点登録・新course/公開資源配置を確認。Google/AWS登録からブラウザの5台状態、P1全項目、M1設定前3/8→実ssm-userでの設定後8/8、M0全3項目の結果保存、本人8/62・教師表示まで合格。原本4report/receipt/hashとLATEST/GRADE一致、旧成績84行/62点byte不変、元暗号化96GiB保持を独立照合した。[初回受入](../../development/web_portal_poc/verification/2026-11-03-fresh-initial-workflow.accepted.public.json)。同じ承認済みGoogleを学生役に使用し、全49手順や新規P2〜P6/M2〜M6、独立学生の試読まで完了したとはしない。

正式配布r3は2027-01-31末（UZT）まで有効。同じ受入済みcore実行物/template/payloadとassessmentの全byteを保ち、期限と配布wrapperを正規署名で更新した。署名済みRENEWAL.jsonが元manifestと新manifestを対応付けるため、新courseの導入・教材配置に元stateをそのまま使える。旧state/command-state/SSH情報の4file不変を実確認。古いcoreの期限検証そのものを無効にするものではない。

実教師/学生CloudShellで署名・全fileを検証し、教師の既存private S3へ新しい配布IDで保存/全GET一致。学生の新しいcourse保存先へ導入後、実stage_resources.pyでWeb/DBへ5つの公開資源を配置し、同一再実行も成功した。元の5台・サービス・認証・成績を初期化していない。既存course/署名物は保持。

期限・再利用の16試験、更新教材510検査/48 Bash block、3言語PDF125頁の生成/全頁画像化/枠外0を確認。新規CloudFormationからP1/M1までの追加受入は上記の別記録。全49手順の試読、母語校閲、教師目視確認は未実施。以下の旧r2の記述は初版時点の履歴で、この最新結果を優先する。

2026-10-23、教材改訂r1.1。P0-P6の49手順とM0-M6を日本語/ロシア語/ウズベク語で制作。49段階全ての説明、7つの仕組み/理解確認、HTTP/DNS/SQLの出力読解、7経路の通信表とMの作業計画を追加。初期配布と62素点checkerのAWS受入済み版へ照合する。

## 自動確認と制作物

authoring/validate.pyの結果をvalidation.public.jsonへ保存する。3言語の課題/command一致、固定registry hashとM各8/13/3/9/13/16点、62check、公開資源の固定app照合/不正archive拒否/既存差分保持、shell構文、PDFのA4/抽出文字/ページ数、HTML metadata/links、zip hashを検査する。PDFは原稿から生成し、ページ画像は制作時確認用に別保存する。目視による教材確認・承認は教師が行う。

改訂では49説明が各手順内に現れ、開始/完成/仕組み/理解確認とMの作業計画が3言語へ欠落なく出力されることも確認する。実行commandと採点条件の変更を伴わない。PDF全ページを画像化し、枠外文字などの自動検査を実施するが、母語校閲・教師目視確認・実AWSでの学生通し試験の代替とはしない。

## 実機に関する境界

- 参照したD08/D11/正式配布r2は教師/別学生のAWSで受入済み。元5台・state・SSH/RDP・採点認証を保持した更新と、採点62/62・教師原本照合の証拠がある。
- 今回は教材制作。既存の完成学生Labをresetしたり、構築済みサービス・role・passwordを再作成したりしていない。
- stage_resources.py/offline_assets.pyはローカル照合と拒否検査の対象。**このサーバー構築用ファイルの配置と、この49手順を新規学生が通しで実行するAWS試験は未実施。** 元fixtureのAWS成功をその試験へ読み替えない。
- 正しいpasswordを学生本人が対話SSMで入力して機能成功する試験と、app導入後の全5台停止/再開は引き続き未試験。
- ロシア語/ウズベク語は翻訳初稿。母語話者校閲、学生試読、教師目視確認は未実施。
- 署名版r2の期限は2026-10-27 14:24:57 UZT。授業実施日・締切・全員の配布準備は未確定。自動検査合格だけでCLASS_READYをtrueにしない。

## 次の受入

1. 教師が各言語のP/M PDFとHTMLを確認し、母語校閲を行う。
2. 明示的に試験対象とした新規/未完成の学生LabでP0資源搬入→P/M推奨順を通し、期待/実結果と所要時間を残す。既存の完成Labを無断で初期化しない。
3. 最後に既存データ・5台・鍵・認証を保持した再開を確認し、CLASS_READYの残件を更新する。
4. 固定ブラウザ入口はWEB-PORTAL-001で別管理。Learner LabでWeb Functionsが利用できることは本人確認済み。
