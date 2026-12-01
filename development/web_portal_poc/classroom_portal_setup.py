"""Finish portal setup within the teacher's one interactive installer run."""
import re
import sys

TEXT = {
 'en': {
  'google':'Set up Google sign-in (first time only)',
  'instructions':'Open Google Cloud → Google Auth Platform → Clients. Select or create a Web application client. Add and save the redirect URI below; keep existing URIs.',
  'client':'Paste the Google OAuth client ID',
  'secret':'Paste the Google OAuth client secret (input is hidden): ',
  'invalid':'The client ID format is incorrect. Paste the value ending in .apps.googleusercontent.com.',
  'stored':'Google sign-in settings saved for reuse.',
  'existing':'Existing Google sign-in settings found.',
  'callback':'After adding and saving this redirect URI in Google Cloud, press Enter to continue: ',
  'activating':'Connecting Google sign-in, grading and teacher access. This can take several minutes.',
  'complete':'Complete: The grading portal and teacher access are ready.',
  'tty':'Run teacher setup in an interactive CloudShell terminal.',
  'incomplete':'Portal setup is incomplete. Run teacher setup again in the same CloudShell.',
 },
 'ja': {
  'google':'Googleログインの設定（初回のみ）',
  'instructions':'Google Cloud → Google Auth Platform → Clientsを開き、Web applicationのクライアントを選択または作成します。下のリダイレクトURIを追加して保存してください。既存のURIは残します。',
  'client':'Google OAuthのクライアントIDを貼り付けてください',
  'secret':'Google OAuthのクライアントシークレットを貼り付けてください（入力は表示されません）: ',
  'invalid':'クライアントIDの形式が違います。.apps.googleusercontent.comで終わる値を貼り付けてください。',
  'stored':'Googleログインの設定を保存しました。次回から再利用します。',
  'existing':'保存済みのGoogleログイン設定を利用します。',
  'callback':'Google Cloudに上記のリダイレクトURIを追加して保存したら、Enterを押してください: ',
  'activating':'Googleログイン・採点・教師の閲覧権限を接続しています。数分かかることがあります。',
  'complete':'Complete: 採点ポータルと教師用の閲覧設定が完了しました。',
  'tty':'教師用CloudShellの対話端末で初回セットアップを実行してください。',
  'incomplete':'採点ポータルの設定は未完了です。同じCloudShellで教師用セットアップを再実行してください。',
 },
 'ru': {
  'google':'Настройка входа Google (только в первый раз)',
  'instructions':'Откройте Google Cloud → Google Auth Platform → Clients. Выберите или создайте клиент Web application. Добавьте и сохраните указанный ниже redirect URI, сохранив существующие URI.',
  'client':'Вставьте Google OAuth client ID',
  'secret':'Вставьте Google OAuth client secret (ввод скрыт): ',
  'invalid':'Неверный формат client ID. Вставьте значение, оканчивающееся на .apps.googleusercontent.com.',
  'stored':'Настройки входа Google сохранены для повторного использования.',
  'existing':'Используются сохранённые настройки входа Google.',
  'callback':'Добавьте и сохраните этот redirect URI в Google Cloud, затем нажмите Enter: ',
  'activating':'Подключаются вход Google, проверка заданий и доступ преподавателя. Это может занять несколько минут.',
  'complete':'Complete: Портал оценок и доступ преподавателя готовы.',
  'tty':'Запустите настройку преподавателя в интерактивном терминале CloudShell.',
  'incomplete':'Настройка портала не завершена. Повторите настройку преподавателя в том же CloudShell.',
 },
 'uz': {
  'google':'Google orqali kirishni sozlash (faqat birinchi marta)',
  'instructions':'Google Cloud → Google Auth Platform → Clients ni oching. Web application client ni tanlang yoki yarating. Quyidagi redirect URI ni qo‘shib saqlang; mavjud URI larni saqlab qoling.',
  'client':'Google OAuth client ID ni joylashtiring',
  'secret':'Google OAuth client secret ni joylashtiring (kiritish yashirin): ',
  'invalid':'Client ID formati noto‘g‘ri. .apps.googleusercontent.com bilan tugaydigan qiymatni joylashtiring.',
  'stored':'Google kirish sozlamalari keyingi safar uchun saqlandi.',
  'existing':'Saqlangan Google kirish sozlamalari ishlatiladi.',
  'callback':'Bu redirect URI ni Google Cloud ga qo‘shib saqlagach, Enter ni bosing: ',
  'activating':'Google kirish, baholash va o‘qituvchi ruxsati ulanmoqda. Bir necha daqiqa ketishi mumkin.',
  'complete':'Complete: Baholash portali va o‘qituvchi ruxsati tayyor.',
  'tty':'O‘qituvchi sozlashini CloudShell ning interaktiv terminalida bajaring.',
  'incomplete':'Portal sozlash tugamadi. Ayni CloudShell da o‘qituvchi sozlashini qayta bajaring.',
 },
}


def setup(operator, session, account, revision, expires, email, scope, language):
    t = TEXT[language]
    cfn = session.client('cloudformation')
    live = operator.read_stack(cfn, operator.STACK)
    previous = operator.stack_parameters(live) if live else {}
    ready = previous.get('PortalMode') == 'enabled' and previous.get('CheckerEnabled') == 'true'
    if ready:
        # Preserve the existing OAuth client, test account, endpoint and enrollment settings.
        operator.refresh_enabled_portal(session, account, revision, expires=expires)
    else:
        if not sys.stdin.isatty():
            raise ValueError(t['tty'])
        origin = operator.prepare(session, account, revision, expires)
        print('\n┌─ ' + t['google'], flush=True)
        print('│  ' + t['instructions'], flush=True)
        print('│  https://console.cloud.google.com/auth/clients', flush=True)
        print('│  ' + origin + '/auth/callback', flush=True)
        sm = session.client('secretsmanager')
        try:
            sm.describe_secret(SecretId=operator.GOOGLE_SECRET_NAME)
        except sm.exceptions.ResourceNotFoundException:
            client_id = input(t['client'] + ': ').strip()
            while not re.fullmatch(r'[0-9]+-[A-Za-z0-9_-]+\.apps\.googleusercontent\.com', client_id):
                print(t['invalid'], flush=True)
                client_id = input(t['client'] + ': ').strip()
            operator.configure_google_secret(session, account, origin, client_id,
                secret_prompt=t['secret'], saved_message=t['stored'])
        else:
            print('│  ' + t['existing'], flush=True)
            input(t['callback'])
        print('│  ' + t['activating'], flush=True)
        test_source = previous.get('GoogleTestSecretArn', 'disabled')
        operator.activate(session, account, revision, origin, operator.GOOGLE_SECRET_NAME, [], expires, test_source)
    live = operator.read_stack(cfn, operator.STACK)
    values = operator.stack_parameters(live)
    origin = operator.get_portal_url(live)
    if (live.get('StackStatus') not in ('CREATE_COMPLETE', 'UPDATE_COMPLETE')
            or values.get('PortalMode') != 'enabled' or values.get('CheckerEnabled') != 'true'
            or values.get('PortalExpiresAt') != expires or values.get('PublicOrigin') != origin):
        raise ValueError(t['incomplete'])
    operator.approve_classroom_teacher(session, email, scope)
    print(t['complete'], flush=True)
    print('PortalUrl: ' + origin, flush=True)
    return origin
