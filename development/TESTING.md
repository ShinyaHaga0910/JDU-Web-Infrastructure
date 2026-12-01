# 移管ソースの検証

## 2026-12-01：教師初回実行に採点ポータルの有効化まで含める

新しい教師AWS（末尾7216）では、初回実行がポータルをclosed・CheckerEnabled=falseで作ったあと、Googleの設定とportal-enableを別工程に残しながら完了を表示していた。実環境のパラメーターとシークレットの名前だけを読み、Google OAuth設定が未登録であることを確認した。秘密の値は取得していない。

教師の初回実行を5工程とし、portal-setupでGoogleクライアント情報の初回入力、保存、有効化、採点との接続、教師の閲覧登録まで進める。Google Cloudでの戻り先登録はその実行中に4言語で案内する。既存の有効なポータルではGoogle・テストログイン・登録設定とURLを保持して更新する。親のteacherも有効なURLを再確認し、未完了なら完了表示と共通登録コードの配布を行わない。途中中断後は同じteacherコマンドで再開する。初回にportal-enable等を別途実行する必要はなくした。

Google設定・教師登録に関する24件、Linuxで初回入口・再開・配布・student関連の33件が合格。初回の全4言語、保存済み設定の再利用、未完了時の完了表示抑止、Googleテスト設定の保持を含む。bash構文検査も合格した。READMEの日本語・ロシア語・ウズベク語と教師ガイドを更新。現在のAWS上でGoogle情報を入力したり、ポータルを有効化する作業は代行していない。本人が最新版teacherを再実行する。既存の登録コードと採点基盤は再利用し、並行して進む学生の構築を止める必要はない。

## 2026-12-01：教師初回構築の登録処理でprogress_apiを見つけられない不備

教師登録の`approve_classroom_teacher`が`prepare_teacher_access`→`teacher_progress`→`progress_api`を読み込む際、リポジトリ内の元ディレクトリがPythonの検索先に含まれていなかった。CloudShellの取得ファイルや入力値の問題ではなく、Lambdaパッケージ内では同じ階層に置くモジュールを、操作用CLIから呼ぶ際の検索先不足である。`deploy_classroom_portal.py`が、同じチェックアウト内のassessment・teacherディレクトリを明示的に追加するよう修正した。

他のテストが検索先を補う前に、新しいPythonプロセス・無関係な作業ディレクトリから実行し、修正前に同じModuleNotFoundErrorを再現。修正後は同条件で教師登録の新規書込みと再実行時の保持を模擬AWSで検査した。関連するGoogleテスト設定・教師アクセス・閲覧の計20件が合格。Classroom buildにも独立プロセスの検査を追加した。実AWSへの教師権限追加や初回スクリプトの代行実行はしていない。最新版を再取得して同じ教師CloudShellで再実行し、既存スタックと保存済みの登録情報を再利用する。

本人の追加指示により、学生側もLinuxの独立プロセスで4経路を点検した。実際のCLIが一時フォルダへ取得する補助4ファイルと再開用関数、実際に生成した採点ZIPを展開したエントリと遅延読込み対象、SSM配置処理が送るEC2用7ファイル、連携コード発行時の取得ファイルを、それ以外の教材repoの検索先に頼らず読み込めることを確認。同種の不備は再現せず、既存27件と合わせ31件が合格した。CLI入口のAWS呼出しと構築本体は模擬・置換であり、実アカウントの初回環境構築を通した検証ではない。4経路をClassroom buildへ追加した。

## 2026-12-01：演習用DBパスワードは4文字以上

本人指示により、P3/M3のパスワード保存と採点時の読取りを4文字以上へ統一した。保存成功時には`Complete`を表示し、入力不一致・文字数不足・既存ファイル保持などは値を表示せず理由を返す。日本語・ロシア語・ウズベク語のP3、通読版、HTML、PDFも同期する。

後続アプリの設定作成にも同じ制限があったため、署名済みアーカイブを検証した後、`configuration.py`の文字数条件だけを既知の元ファイルから変更する。元のアーカイブとmanifestは不変で、採点ではこのファイルの既知の改訂SHA-256だけを追加で受理する。他の変更・未知の既存ファイルは上書きしない。初回構築・署名付き導入・候補workerは現行の保存helperを取得する。採点や保存済みパスワード自体は変更しない。

隔離したLinux rootの4件で、4文字の保存と採点側の読取り、3文字・制御文字の拒否、既存ファイル保持、成功・不一致表示の非漏洩、アプリ設定の4文字受付と改訂hashを確認。既存の採点20件と構築27件も合格。教材5137項目とbash42枠、PDF191ページの枠外0を確認。教師の目視承認・母語校閲・4文字を使ったAWS上のDB認証試験は別である。

続いて、P3/M3の基準を具体的なDB名・DBロール・接続先で表示し、P3.8に「P3.6と同じパスワードを保存する」と拒否試験の説明を追記した。Web19件、候補workerと配置11件、改訂後PDF192ページの枠外0を確認。旧workerには旧registryとimport契約を保持した最小差分を適用し、転送サイズ制限を維持する。

稼働中の学生Web/DBの公開helper、学生・教師の採点Lambdaを更新し、同一SHA-256を照合した。採点ページは同じURLでCloudFormation更新完了。指定Gmailで入り直し、DB名・ロール名の新しい基準表示を確認した。現在の6/9は保存済みのパスワードとPostgreSQL側の不一致が原因で、正常接続の失敗により後続の2拒否試験は未確認となる。学生の秘密情報・解答・成績は変更していない。[実環境の確認記録](web_portal_poc/verification/2026-12-01-db-password-policy.public.json)。

## 2026-11-30：Gmailテスト用ログインの期限延長

本人指示により、指定済みGmail1件のテスト用ログインをタシケント時間2027年1月30日いっぱいまで延長した。構築スクリプトの7日制限を外し、将来の日時かつ学期末以下という条件を維持する。Python9件・認証／ルーティング等のNode28件が合格し、スキップ0。期限超過・過去日時・他アカウントの秘密情報の拒否も確認した。

稼働AWSでは同じメール・Lab・OAuthクライアントを保持し、Secrets Managerの期限と既存servicesスタックのGoogleTestAccessだけを同期した。スタック更新完了とLambdaの実設定一致を確認し、テスト用URLが303でGoogleへ転送され、jdu.uzのドメイン指定が付かないことを確認した。Googleでのログイン完了操作は行っていない。[確認記録](web_portal_poc/verification/2026-11-30-google-test-deadline.public.json)。

## 2026-11-27：P・Mの全課題を合計123点で集計する

本人の指摘により、Practiceを合計から除外していた計算を修正した。P0〜P5は60点、M0〜M5は63点で、満点は123点。P0=1、M0=4、P1=8、M1=8なら合計21点になる。全課題の確定結果を保存・集計し、以前は成績行を持たなかったPracticeも、同じ環境・現在の採点条件の判定済み結果から読取り時に反映する。未確認の試行や別環境の結果で点数を作らず、既存の確定点数を未確認で置き換えない。旧署名版・過去の報告は書き換えない。

Pythonのポータル109件、Linuxの採点20件、Web96件が合格（skipなし）。既存P1の再採点なしで21/123、全課題を保存した123/123、Practiceの部分点の保存、教師・学生の合計一致を含む。現行の配点方針、教材生成元、JA/RU/UZの配布資料も更新する。以下の64点を維持した記録は、この追加指示より前の検査履歴である。

稼働中の教師用ポータル・成績読出し・課題確認・採点APIと、学生の課題確認Lambdaへ反映した。ブラウザの合計21/123を再採点なしで確認。採点APIは既存スタックのコードだけを更新し、学生の解答・認証情報・保存済み成績を保持した。Classroom buildも合格。[検査記録](web_portal_poc/verification/2026-11-27-all-practice-123-points.public.json)。

## 2026-11-27：全課題の結果表示と教師用詳細への導線

P1だけを特別扱いしていた採点項目の抽出・結果表示を、現行の全P/Mへ統一した。教師用一覧にあるPracticeのリンクは、画面・内部呼出し・成績読出しの3か所で拒否されていたため、担当する学生Labの全課題を開けるよう修正した。本人・教師の認可、欠番の旧P3/M3の拒否、成績の選択規則、64素点の合計は維持する。

ローカルでPython 48件、Web 94件が合格（skipなし）。Motoと模擬SSMを使い、P2・M2の各13項目を採点→同じ報告の保存→成績の読出しまで通し、12/13の部分点・失敗項目が残ることを確認した。全課題の採点項目抽出、JA/RU/UZの結果・一覧・詳細表示、教師用リンクも検査した。GitHub Actionsにも保存までの検査を追加した。配備物の照合には採点項目抽出・教師用読出し・初期配点ファイルも含める。

稼働中の教師側ポータル・成績読出し・課題確認サービスへ反映し、2つの変更ソースがGitHubと一致することを確認した。実際のP2/M2を実行し、各13項目（FAIL 6件・UNKNOWN 7件、0/13）の結果表示と原本への保存を確認した。BIND起動・設定等が未達の状態であり、学生の解答は変更していない。JA/RU/UZの結果表示と全課題の初期配点も照合した。P3〜M5の実機通し試験とは区別する。Classroom buildも合格。[検査記録](web_portal_poc/verification/2026-11-27-all-task-result-display.public.json)。

## 2026-11-26：P1・M1の配信設定と権限を改訂

P1は`/var/www/jdu-practice/practice.txt`、M1は`/var/www/jdu-mission/mission.txt`を使い、両方とも所有者root・所有グループwww-data・0640とする。URLと80番ポートは維持する。Nginxの構文検査に加えて、読み込まれる設定の完全一致locationに指定rootがあることを確認する。M1ではP1のlocationとHTTP配信も維持する。合計64点とP1/M1の8項目は変更しない。

署名済みregistry・旧HTTP契約・配布済みアプリは変更せず、追加のHTTP契約で新旧の結果を分離する。旧結果を新条件の合格として扱わず、履歴を削除しない。初回構築に使うchecker、ブラウザchecker、成績保存・読取、教師テンプレート、画面の基準説明を同じソースから更新する。後半のアプリ配信設定では、提供ファイルをコピーした後に2つのrootを変更してP1/M1を引き継ぐ。

三言語の原稿・個別ページ・通読版・図・HTML・PDFを再生成し、教材4537項目・bash42枠の検査が合格した。PDF6冊156ページを画像化し、文字の枠外0。母語校閲・教師目視は未実施。実環境の受入は別の検証記録に残す。

## 2026-11-26：P1のWeb内部観測と課題点数表示

稼働中のP1で、外部・踏み台HTTP・アクセスログの3項目はPASSだがWeb内部の5項目がUNKNOWNとなる状態を再現した。Webへ同じ観測処理を直接送り、初回セットアップの`bootstrap.json`に`private_ip`がなく、既存HTTP観測が`KeyError`で停止することを確認した。`classroom_guest.bootstrap_state`が5ロールの内部IPを保持するよう修正。現在の検証環境の5台には、Lab・配備・instance・ロールを照合したうえで不足する記録のみ補った。Nginxの設定、配信ファイル、所有権・権限は変更していない。再採点ではP1の8項目すべてPASS、結果と一覧に8/8を表示した。

本人の追加指示により、P0〜P5・M0〜M5は未実施でも0/満点を表示する。練習の最新確認点数を成績加算の集計から分離し、未確認を含む3/8も一覧・詳細に表示できる。取得失敗は0点へ変換しない。満点定義は既存registry・curriculumとの一致をテストする。Pythonの初回構築25件、Nodeの採点・画面・教師39件、Webパッケージ3件が合格。P1以外の演習解答を作成したり、全課題の実採点を完了したことを意味しない。

## 2026-11-24：学生セットアップの再開

学生用Webサーバーは `ssh.socket` が有効で、TCPの22番ポートを待ち受けていた。`ssh.service` だけを見る従来の確認では工程07が失敗したため、サービスまたはソケットが動いていれば続行する。工程05では配布サーバーに保存済みのレシピを今回の依存定義と照合し、アーカイブのSHA-256がそろえば取得・再梱包・転送を省略する。工程06の個別ファイル検証は引き続き実行する。

ローカルの `test_classroom`、`test_classroom_checker`、`test_sshd_runtime` は計27件が合格。修正版のAWS上でのセットアップ再実行は未実施。

## 2026-11-20：P0・M0の接続確認

P0は登録済みWebサーバーの `p0-connection.txt`、M0は登録済みのDB・DNS・配布・踏み台サーバーの `m0-connection.txt` を、それぞれ `ssm-user` のホームディレクトリで確認する。サーバー1台につき1点で、P0は1点、M0は4点、現行の合計は64点。旧署名版の報告形式と既存の成績行は維持し、旧M0のDBサーバーの点数は保持し、追加の3台は再採点で確認する。

Linuxのファイル確認、採点器と保存の模擬取引、学生・教師画面のローカルテストを実行した。今回の変更は既存AWSへ未適用。利用する採点API・課題確認Lambda・成績読取Lambda・Web画面は対応する版に揃える。


## 2026-11-13：P3/M3の退役と現行59点の集計

本人指示に従い、現行の教材とWebの課題一覧からP3/M3を除いた。既存の署名済みD11 registry・報告形式・過去成績は不変にし、`project_course_lab`がM3を除く59点の読み取り用集計を作る。学生/教師の画面はこの集計を使用する。旧D11のAPI/記録形式は62点の互換用基盤として残し、過去のM3記録を削除・改変しない。新しい課題実行はゲートウェイと実行前の両方でP3/M3を拒否する。IDは再利用しない。

ローカル/模擬テストはPython95件・Web80件が合格。古いM3の有無や未確認が現行の完了判定へ影響しないこと、残る課題の未提出は引き続き判定へ残ること、P3/M3への直接要求でコマンドやEC2操作を行わないことを確認した。三言語教材は3687項目、32個のbash枠構文検査が合格し、6 PDFの全171ページの画像化・文字範囲確認も合格した。教科書第8章を削除し、第9章のpsqlと図、第10章の注記を本人レビューに合わせて改訂した。

grade/checker/servicesのソースのみの候補ZIPを作成し、収録Pythonの構文と元registry bytesの保持を確認した。教師用の生成テンプレートも現行builderから再生成した。WSLの`verify_source_integrity.py`で、学生templateと署名版、教師templateとbuilder、固定アプリと署名manifestの一致を確認した。詳細は[今回の検証記録](web_portal_poc/verification/2026-11-13-curriculum-retirement.public.json)。

今回、AWSの配備や稼働中サービスへの更新適用は行っていない。適用時は、学生/教師の成績読取と課題実行側を含む同じ版のコードを使い、59点を受け取るWebも合わせて更新する。旧署名配布物を書き換える作業と混同しない。教師目視・学生試読・母語校閲・変更後の実機受入は未実施。

## R1署名付き検証候補（2026-10-30）

`test_initial_candidate_release test_initial_publication test_initial_package test_initial_teaching`の21件と元`test_teacher_endpoint_binding`5件が合格、skipなし。前者の候補検査ではGPGをstubする。別に実際のWSL署名とcore/envelope/assessmentのGPG検査、67 file workerの実Linux import/file照合・合成cryptを確認した。正式配布へ未受入coreを昇格せず、候補flagと期限を保持。AWS初回受入は未実施。[証拠](web_portal_poc/verification/2026-10-30-initial-candidate-release.public.json)。

## R1の公開教材・状態/課題確認接続候補（2026-10-30、AWS未適用）

`web_portal_poc`で`python -B -m unittest -q test_initial_ssm test_initial_setup test_initial_stack test_initial_worker test_initial_package test_initial_registration test_initial_registration_guest test_initial_delivery test_initial_teaching test_portal_preparation test_browser_link test_portal_enrollment_handler test_portal_enrollment`の97件、`web`のNode73件とWeb package3件が合格。Moto/模擬AWSと署名済み旧assessment bytesを利用した架空の新course envelopeで、公開資源2台の配置、同じcommandの回収、元5台だけのcontext、status応答とchecker設定health、未準備/異なる宛先の拒否を確認した。実Google/新署名の発行/実AWS/実課題の実行ではない。

WSL Ubuntuで`sudo python3 -B development/web_portal_poc/test_initial_lesson_guest_linux.py -q`の4件も合格。root専用の一時directory内で実際の所有権/mode/symlink/途中配置再開を検査し、終了時に削除する。EC2や実サービスを使わない。Windowsで新規生成したapp gzipは既存署名archiveとhashが一致せず、内部manifestは一致、gzip OS値10を観測した。全byte差分の原因は断定せず、試験には既存署名archiveの不変bytesを用いた。署名版や固定registryは変更していない。

全件skipなし。新ready画面は架空データでChromeのJA/RU/UZとPOST進捗/完了リンクを確認。現在の12資源helperは学生CloudShellのValidateTemplateに合格したが、架空artifactの構文検査だけで実配備は未実施。[検査記録](web_portal_poc/verification/2026-10-30-initial-teaching.public.json)。

## R1の個別採点登録候補（2026-10-30、AWS未適用）

`web_portal_poc`で`python -B -m unittest -q test_initial_ssm test_initial_setup test_initial_stack test_initial_worker test_initial_package test_initial_registration test_initial_registration_guest test_initial_delivery test_portal_preparation test_browser_link test_portal_enrollment_handler test_portal_enrollment`の90件が合格、skipなし。新13件はMotoの発行/META/本人binding transaction、模擬SSMと元command compiler、Node→OpenSSLの実RSA-OAEP受渡し・改変拒否・旧CMS/GCM継続とCBC拒否を含む。test_initial_deliveryはOpenSSLが必要で、Windowsは既存Git同梱版、LinuxはPATH上の版を使う。Windowsのsafe-path fixtureは実Linux所有権の証拠にしない。

private serviceのpackage/更新計画7件、Web Node71件、Web package3件も合格。Chromeは架空のJA/RU/UZ登録後表示だけを確認。実AWSでの新規認証・原本書込み・本人bindingは未適用。旧署名archiveを保持し、変更後controllerは新しい有効な署名配布へ収録する必要がある。[候補の証拠](web_portal_poc/verification/2026-10-30-initial-registration.public.json)。

## R1の作成後基盤準備候補（2026-10-30、AWS未適用）

`web_portal_poc`でMoto/boto3等のtest依存を設定し、`python -B -m unittest -q test_initial_ssm test_initial_setup test_initial_stack test_initial_worker test_initial_package test_portal_preparation test_browser_link test_portal_enrollment_handler test_portal_enrollment`の77件が合格。元template/selector/closure validator/node照合/guest command compilerとMotoを使い、SSM/EIC/EC2/CFN/STS等は模擬応答。基盤検査→S3閉鎖→内部4台SSH→一時鍵期限後確認、元root保持、同command回収、GET非実行、本人限定advance、旧controller契約拒否を検査した。Windowsのpwd/fcntlはimport専用fixtureで、Linuxの実権限・鍵・SSHの受入ではない。

元bootstrapのcollector/closure/全台SSMの21件、Web Node67件、Web package3件も合格。Chromeの架空JA/RU/UZ画面でPOST後の同要求進捗・採点登録未完を確認。R1実配備・採点登録・新署名配布・実機通し受入は未完。詳細：[R1候補記録](web_portal_poc/verification/2026-10-30-initial-setup.public.json)。

## ローカルの確認

Linux/WSLのPython3とGPGで、repository rootから次を実行する。選択したunit/mock regressionだけを実行し、AWSへの配備・変更は行わない。

```bash
python3 -B development/run_local_checks.py
```

Python構文、instance選択、5台template/SSM/controller、教師受付、暗号化受渡し、62素点/観測、配布/再配布/署名、アプリ設定・bundleを確認する。結果はlocal-checks.public.jsonに保存する。初回移管では184件中181件が合格、root/systemd専用の3件はskipだった。AWS実機試験の結果ではない。

初回移管の全byteを再照合する場合は--verify-importを付ける。IMPORT-MANIFESTは移管時の履歴なので、今後意図してソースを修正した後はその照合と通常の回帰検査を区別する。現行の学生template/教師builder/固定appの照合はverify_source_integrity.pyで行う。

```bash
python3 -B development/run_local_checks.py --verify-import
python3 -B development/verify_source_integrity.py
```

履歴の全scriptが初回cloneだけで実機検証できる、という意味ではない。過去probeの実private plan/state、署名秘密鍵、大容量package cacheはGitHubへ登録しない。実PostgreSQL/Nginx/Gunicornを使うintegration fixtureは、専用の架空環境/収録資源が必要であり、このoffline runnerには含めない。

## 既存のAWS受入と残件

署名済みr2、D08/D11の実機受入と、今回のGitHubへのソース移管の検証を分ける。元の固定62素点とD08/D11の署名物を、ソース保存だけを理由に再発行したりAWSへ適用しない。

新しいD12の公開資源搬入と学生が49手順を最初から辿る試験、母語校閲、教師確認、本人の成功password手入力とapp後の全5台停止/再開は未受入のまま。[教材側の範囲](../course/labs/VALIDATION.md)を参照。全授業CLASS_READYはfalse。

新しいコード変更では、対応するunit/mock regressionに加え、必要な実機受入を明示して行う。旧migration用の同じ実環境を無断で初期化しない。

## Web本人登録のtransaction検査

`development/web_portal_poc`で、隔離したtest用Python環境へ`pip install -r pairing-test-requirements.txt`を実行してから次を使う。Moto/boto3は配備ZIPに収録しない。新登録13件はMoto必須で、skipを合格と数えない。

```bash
python -B -m unittest -v test_portal_enrollment test_portal_enrollment_handler test_prepare_portal_services test_apply_portal_services
```

登録・本人/AWS重複防止・原本条件確認・session失効のtransaction、再送、期限、9項目のrollback、既存62点readerとの接続、公開入口のない配備候補、適用前の差分/版/hash照合を検査する。STS fetchはstubのため実署名の認証結果ではない。Google→本人AWS→実DynamoDB→ブラウザの受入は別に記録する。`web`の`npm test`はCSRF、同一origin、serverで検証したclaimsのみの利用、body上限、既定閉鎖も確認する。

## ブラウザ本人連携候補の検査（2026-10-29）

上記test用依存を設定した`development/web_portal_poc`で次の41件が合格した。登録のpending pointerと完了時の10項目transaction、並行formの収束、原本変更・pointer変更のrollback、学生CloudFormation helperのCreate/Update/Delete、固定した接続先・署名・callback、非公開2関数のCodeだけの更新、readonly受入検査と専用S3の最小配布範囲を含む。Moto/署名stub/架空応答を含み、実本人連携の成功とはしない。

```bash
python -B -m unittest -q test_portal_enrollment test_portal_enrollment_handler test_prepare_portal_services test_apply_portal_services test_browser_link test_browser_link_publication test_update_portal_services test_verify_portal_services
```

`web`の`node --test`は43件合格。固定hashと版付きS3ソースの読取り、5分cache/同時要求/取得失敗、確認formのCSRFと同一origin・server identity、期限切れのAWSリンク拒否、session失効、62素点/UNKNOWNを検査する。SDKはlockfile固定、npm auditは0件。CloudShellのNode20で依存を収録する段階と、AWS Web実行時Node24を区別する。

実AWSでは非公開v1/v2の実作成・Code更新と未登録拒否だけを受入した。公開Webは旧ログイン版、導入S3と新Web change setは未execute。最新の成果物と適用境界は`web_portal_poc/verification/2026-10-29-browser-enrollment-plan.public.json`、実測は同folderのprivate-services-v1/v2記録を参照する。

## 認証済み学生用画面の実機受入（2026-10-29）

Web v4でNode44件。native POSTのno-referrer/Origin:nullを個人情報のないChrome formで再現し、登録成功ページだけsame-originにして厳密Origin/CSRFを維持した。実AWSでは人間が指定した先生Googleを学生役として、学生AWS965の署名、本人登録、JA/RU/UZの62点、5台停止、ログアウト拒否/再ログインを確認した。本人による学生End後、LMSのTerminated/00:00と本人62点の表示、状態取得不能後も62点保持を受入。教師Labは開始、教師EC2停止。10:19:45 UTCの検査で元成績全projection/全Lab partition不変。これを新規5台構築/ブラウザchecker/教師画面や実別identityの負例の受入に広げない。詳細はweb_portal_poc/PORTAL-ACCEPTANCE.mdと最新public JSON。

## 課題確認job基盤の検査（2026-10-29、未配備）

`web_portal_poc`でtest専用Moto/boto3を設定して、`python -B -m unittest -q test_assessment_command_jobs test_assessment_observation`を実行し29件合格。実Dynamo型のnumeric往復、並行worker、応答不明/既存command回収/ページング、停止前提の拒否、元report/request ID、既存HTTP source hash/registry bytes、外部HTTP/管理拒否とUNKNOWNを模擬検査する。SSMとHTTPはfakeであり、実コマンドやネットワークへの接続はない。既存assessmentの`test_assessment`14件も合格。ブラウザ実行/採点提出の実AWS受入とはしない。稼働Webや元署名版をこの検査で更新しない。


## ブラウザ課題確認の接続候補（2026-10-29、AWS未適用）

`test_browser_checks test_assessment_command_jobs test_assessment_observation`の35件、WebのNode48件（新4件）、package/計画5件合格。新結合試験は実job/HTTP adapterをMoto DDBと架空SSMへ接続し、本人承認、元request ID、結果再訪、GET非実行、停止前提拒否、既存成績不変を確認する。Windowsのpackage import試験はLinux標準pwdをダミーmoduleで補い、実Linux CloudShellでも同じZIPをimportして元5台のrunning/SSM Online/保持templateとnetwork baselineを読取り確認した。実SSM checker/実ブラウザ受入とは分ける。今回の完成条件はweb_portal_poc/CHECKS-ACCEPTANCE.md。


## ブラウザ課題確認の実受入（2026-10-29）

追加のmap順序/受付済みcommand再compile不要の回帰を含めPython37件、言語/同job再訪を含めNode49件合格。AWSでは実ブラウザM1 8/8、M2 13/13、M5 9/13＋未確認4、3件各SSM1回、元request/report保持を確認。M2のmap順序不具合は実機で特定し再送せず結果回収。M5の一時読取り失敗も同jobの更新で再表示できた。元5台停止後も保存M2を新GETで表示し、新規M1はjob/0点を作らず拒否。元62点・全partition/projection不変、96GiB/認証保持。全P/Mの新ブラウザ通し試験・原本への自動提出とは分ける。詳細はweb_portal_poc/verification/2026-10-29-browser-checks-accepted.public.json。


## 原本への自動保存候補（2026-10-29、AWS未適用）

`test_portal_submission`9件と既存checker/job接続を合わせた46件、既存採点API14件、Node51件合格。新試験はMotoで実canonical transactionを使い、M原本への保存、未知項目時の選択点保持、P/M0成績外、同requestの原受付再利用/新しい低得点の巻き戻し防止、原本write直前失効時の全書込み拒否、原本保存後の応答喪失→GETで元受付の読取りを確認する。POST完了で自動保存し、再送は元reportのままSSM再実行なし。新Node2件は原本保存済み/未確認/Pの区別と同job再送のPOSTを確認。今回の受入はweb_portal_poc/CANONICAL-SUBMISSION-ACCEPTANCE.md。
