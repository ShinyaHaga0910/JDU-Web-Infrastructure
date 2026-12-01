# Web Infrastructure 学生ポータル

学生向けの章本文、練習問題（P）、ミッション（M）を GitHub Flavored Markdown に近い書式で表示します。各ページの「GitHubで開く」から GitHub 自体の Markdown プレビューも開けます。単元ごとの順序と前後の移動は [sequence.json](sequence.json) で管理し、公開中の番号と順序を [curriculum.json](../../course/curriculum.json) と照合します。

本文・図の正本は `course/textbook`、P/M の正本は `course/labs` です。日本語、ウズベク語、ロシア語の画面を生成し、対応する章の翻訳が教材リポジトリになければ日本語を表示します。練習・ミッションは3言語の版があります。翻訳を `course/textbook/docs/uz/` または `course/textbook/docs/ru/` に「2桁の章番号-任意の名前.md」として追加すると同じ章のリンクから開けます。初期表示はウズベク語です。

## ビルドと確認

PowerShell 7 と Node.js があれば、追加のパッケージを取得せずにビルドできます。リポジトリのルートで実行します。

```powershell
pwsh -File development/student-portal/build.ps1
node --test development/student-portal/verify.mjs
```

`development/student-portal/dist/index.html` をブラウザで開きます。配信用には `dist` の中身だけを使います。教材 Markdown と参照画像が入力で、採点環境や開発用ファイルはS3へコピーしません。

## AWSへの公開

[aws.template.yml](aws.template.yml) は、公開アクセスをブロックしたS3と、HTTPSのCloudFront配信を作ります。CloudFrontがOrigin Access ControlでS3を読み取ります。公開済み教材を対象とし、ポータルのURLを知っていればログインせずに閲覧できます。AWSアカウントへのログインは配信を管理する人にだけ必要です。 [AWSのOrigin Access Control](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)

```bash
aws cloudformation deploy --region us-east-1 --stack-name jdu-web-student-portal \
  --template-file development/student-portal/aws.template.yml
aws cloudformation describe-stacks --region us-east-1 --stack-name jdu-web-student-portal \
  --query 'Stacks[0].Outputs' --output table
```

手動配信の場合は、スタック出力の `BucketName`、`DistributionId`、`PortalUrl` を環境変数 `PORTAL_BUCKET`、`DISTRIBUTION_ID`、`PORTAL_URL` に設定して `bash development/student-portal/deploy.sh development/student-portal/dist` を実行します。配信スクリプトは専用バケット内の旧ファイルを同期し、CloudFrontのキャッシュを無効化してから3ページの反映を確認します。

## GitHub Actionsで自動更新

GitHubのOIDCプロバイダーをAWS IAMに登録または確認し、上記テンプレートを `--capabilities CAPABILITY_IAM` と `--parameter-overrides GitHubOidcProviderArn=<ARN> GitHubOidcSubject=<mainのsub>` で適用します。通常の `sub` は `repo:ShinyaHaga0910/JDU-Web-Infrastructure:ref:refs/heads/main` です。リポジトリが immutable subject を使う場合は、所有者とリポジトリのIDを含む形式を使用します。 [GitHubのAWS OIDC設定](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

リポジトリのActions変数に次の値を登録します。

| Actions変数 | CloudFormationの出力 |
| --- | --- |
| `JDU_PORTAL_BUCKET` | `BucketName` |
| `JDU_PORTAL_DISTRIBUTION` | `DistributionId` |
| `JDU_PORTAL_URL` | `PortalUrl` |
| `JDU_PORTAL_DEPLOY_ROLE` | `DeployRoleArn` |

`main` の教材やポータルの変更を検知すると [Student portal](../../.github/workflows/student-portal.yml) がビルド・検証・公開を行います。Pull Requestではビルドと検証を行います。ロールを登録するまではビルド済みの成果物をActionsから取得できます。

