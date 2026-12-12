# 教師向け　ブラウザ採点の準備

教師用Learner LabのCloudShell（`us-east-1`）で、初回セットアップを一度実行します。教師基盤、採点ポータル、Googleログイン、採点サービスとの接続、教師の閲覧設定まで同じ実行内で進めます。

## 1. 教師用の初回セットアップを実行する

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" teacher
```

言語、タシケント時間での学期最終日、教師用に使う学校Googleメールアドレス（`@jdu.uz`）を入力します。全5工程で進み、4番目の工程でGoogleログインとポータルを設定します。設定済みの環境では保存済みの認証情報を再利用します。

## 2. 初回だけGoogle Cloudの設定を入力する

新しい教師AWSにGoogle設定がない場合、スクリプトはURLを表示してクライアントIDの入力を待ちます。このCloudShellを開いたまま、次の設定を行います。

1. 学校のGoogleアカウントで [Google CloudのClients](https://console.cloud.google.com/auth/clients) を開き、授業用プロジェクトを選びます。本人確認を求められた場合は、アカウント本人が行います。
2. Google Auth Platformの **Clients** で授業用の **Web application** クライアントを選びます。初回は **Create Client** から作成します。
3. **Authorized redirect URIs → Add URI** に、スクリプトが表示した `https://…/auth/callback` を追加し、**Save** を押します。既存のURIは残します。
4. CloudShellへ戻り、クライアントIDとクライアントシークレットを入力します。シークレットの入力は画面に表示されません。値をコマンドや教材に書き込む必要はありません。

教師AWSに鍵は保存済みでもポータルが未有効の場合は、戻り先URLをGoogle Cloudに保存したあと、CloudShellでEnterを押します。AWSの設定は別アカウントへ自動で引き継がれないため、新しい教師用アカウントではこの初回入力が必要です。

## 3. 完了表示とURLを確認する

同じスクリプトが、Googleログイン、採点サービス、教師の閲覧権限を接続します。別途 `portal-prepare`、`portal-secret`、`portal-enable` を実行する必要はありません。

有効化を確認したあとに `Complete`、`PortalUrl`、共通登録コードが表示されます。途中で中断した場合は、同じCloudShellで手順1を再実行します。既存スタックを削除する必要はありません。

学期最終日は、その日のタシケント時間いっぱいまで利用できる設定になります。翌日の午前0時から学生・教師のログインとブラウザ採点が停止します。

運用中の採点サイトを更新する場合は、**教師用Learner LabのCloudShell（`us-east-1`）** で次を実行します。

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" portal-refresh
```

教師の成績一覧では、担当学生の学内Googleメール、Lab ID、実行中のLabの版、合計点と各P/M課題の点数、未確認の課題、最終提出日時を一ページで確認できます。バージョン列には、GitHubで配布中の版を見出しに表示します。一致する版は緑色、更新が必要な版は淡い黄色の太字で表示します。Lambdaの応答を確認できなかった場合は「確認不可」と表示します。各課題の「—」は採点記録がない状態です。以前に連携した学生のメールアドレスが未保存なら、本人が同じ学内Googleアカウントで課題一覧を開いたときに補完されます。

既存の学生Labには、[学生向けの更新手順](../STUDENT-UPDATE.md)と授業の採点URLをLMSで共有します。学生用の課題一覧では、学生側Lambdaから取得した実行中の版と、教師側ポータルがGitHubから取得した配布中の版を確認できます。

## 4. 学生が自分の演習環境を登録する

`@jdu.uz` のアカウントで学生向けページにログインできます。学生のメールアドレスやAWSアカウントを教師が個別に登録する作業はありません。

未連携の学生が課題一覧を開くと、**初回登録**が表示されます。表示されたコマンドを自分の学生用CloudShellで実行します。複数の演習環境が表示されたら、今回使うLabを選びます。CloudShellが表示する連携コードを同じ採点ページに貼り付け、**連携する** を押します。連携コードは、発行元のページで10分間使えます。送信を完了していない学生には、次回も初回登録が表示されます。

課題画面に「成績を取得できません」と出たら、**もう一度読み込む** を押します。初回登録がまだの場合は、同じ画面の **初回登録を開く** から連携を完了します。教師が学生に初回登録の入口を案内する場合は、授業で使う採点URLの末尾の `/checks` を `/link` に変更します。

### 教師用の成績一覧を設定する

初回セットアップで入力した学校Googleアカウントでログインすると、教師用の成績一覧を開けます。今回の共通登録コードで登録した学生が一覧に自動で追加されます。クラスIDと学生のLab IDの入力は不要です。

更新前に作成した演習環境をこの一覧に追加する場合は、教師用セットアップを更新したあと、学生が同じ共通登録コードで学生用セットアップを再実行します。既存の演習環境を使って再登録します。

## 5. URLを確認して共有する

教師用CloudShell（`us-east-1`）で、次を実行します。別のセッションを開いた場合は、[トップページのコマンド](../../README.md#採点ページのurlを確認する)を使うとスクリプトの取得からやり直せます。

```bash
bash "$setup" portal-url --lang ja
```

有効化した採点ページのURLが1行で表示されます。教師用AWSの **CloudFormation → Stacks → `jdu-web-infrastructure-portal` → Outputs → `PortalUrl`** でもURLを確認できます。

教師用の成績一覧を直接開くには、取得したURLの末尾に `/teacher?lang=ja` を付けます。学生の課題確認画面は同じポータルの `/checks?lang=ja` にあります。

学校Googleでログインし、P0の採点結果と保存済みの点数が表示されるところまで確認してから、同じURLをクラスのLMSで共有します。学生はLMSのURLを使い、最初だけ「本人AWSとの連携」を済ませます。


## 学期が終わったら

期限になると、学生・教師のログインとブラウザ採点が自動で停止します。既にログインしているブラウザにも適用されます。成績原本は保持されます。

Google Cloudの **Clients → 授業用クライアント → Authorized redirect URIs** を開き、今回のポータルの `/auth/callback` だけを削除して保存します。ほかの授業のリダイレクトURIは残します。LMSの授業案内から採点URLを外します。
