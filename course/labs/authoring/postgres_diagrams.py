"""P3 component diagrams: actual configuration targets and local/network actions."""
from content import T

BLUE='#306d9d';GREEN='#126e70';AMBER='#95651e'
P3_STEP_DIAGRAMS={
 2:T('DBサーバーのnanoでpostgresql.confを編集する。DB自身の待受IP・ポートとパスワード情報の保存方式を指定し、P3.4の再起動でPostgreSQLに読み込ませる。',
     'В nano на DB-сервере изменяется postgresql.conf: адрес и порт самого DB-сервера и способ хранения паролей. PostgreSQL читает настройки при перезапуске в P3.4.',
     'DB serverda nano orqali postgresql.conf tahrirlanadi: DB ning manzili, porti va parol saqlash usuli belgilanadi. PostgreSQL ularni P3.4 dagi restart da o‘qiydi.'),
 3:T('DBサーバーのpg_hba.confへ、接続元WebサーバーのIP、接続先DB、DBロールと認証方式を記載する。Webからの接続確認は後のP3.7で行う。',
     'В pg_hba.conf на DB-сервере задаются IP источника Web, БД, роли и методы аутентификации. Само соединение от Web проверяется позже, в P3.7.',
     'DB serverdagi pg_hba.conf ga Web manbasi IP si, DB, rollar va authentication usuli yoziladi. Web dan haqiqiy ulanish P3.7 da tekshiriladi.'),
 5:T('DBサーバー内でSQLを生成し、OSユーザーpostgresで動くpsqlからPostgreSQLへ送る。二つのDBロールと練習用DBを作り、publicスキーマの所有者とアプリ用ロールのCONNECT・USAGE権限を設定する。',
     'SQL создаётся на DB-сервере и передаётся PostgreSQL через psql от пользователя ОС postgres. Создаются две роли и учебная БД; задаются владелец схемы public и права CONNECT/USAGE роли приложения.',
     'DB serverda SQL tayyorlanib, OS user postgres ishlatayotgan psql orqali PostgreSQL ga yuboriladi. Ikkita DB roli va mashq DB yaratiladi; public schema egasi va app rolining CONNECT/USAGE huquqlari belgilanadi.'),
 6:T('DBサーバー内のpsqlで、二つのDBロールへ別々のパスワードを設定する。PostgreSQLはSCRAM方式のパスワード情報を保持し、入力した文字は端末に表示しない。',
     'В psql на DB-сервере каждой из двух ролей задаётся отдельный пароль. PostgreSQL хранит сведения о паролях в формате SCRAM; вводимые символы в терминале не отображаются.',
     'DB serverdagi psql da ikkita DB roliga alohida parol belgilanadi. PostgreSQL parol ma’lumotlarini SCRAM shaklida saqlaydi; kiritilgan belgilar terminalda ko‘rinmaydi.'),
 7:T('WebサーバーのpsqlからDBサーバーのTCP 5432番ポートへ接続する。名前で接続する場合は内部DNSから10.20.2.20を取得する。SQLの実行結果はWebのpsqlへ返る。',
     'psql на Web-сервере подключается к TCP-порту 5432 DB-сервера. При указании имени внутренний DNS возвращает 10.20.2.20. Результат SQL возвращается psql на Web.',
     'Web serverdagi psql DB serverning TCP 5432 portiga ulanadi. Nom ishlatilganda ichki DNS 10.20.2.20 ni qaytaradi. SQL natijasi Web dagi psql ga qaytadi.'),
 8:T('Webサーバーの端末でP3.6の既存パスワードを入力し、database_secret.pyがWeb内のroot専用ファイルへ保存する。DB側のパスワードを設定する作業はP3.6で行っている。',
     'В терминале Web вводится пароль, уже заданный в P3.6. database_secret.py сохраняет его в файле Web, доступном только root. Пароль роли на стороне DB задаётся в P3.6.',
     'Web terminalida P3.6 da belgilangan mavjud parol kiritiladi. database_secret.py uni Web dagi faqat root uchun faylga saqlaydi. DB roli paroli P3.6 da belgilanadi.'),
}


def txt(s,x,y,value,size=22,color=BLUE,center=False,width=None):
    s.text(x,y,value[s.lang] if isinstance(value,dict) else value,size,color=color,center=center,max_width=width)


def role_label(name):
    return T('DBロール：'+name,'Роль БД: '+name,'DB role: '+name)


def box(s,x,y,w,h,title,lines=(),color=BLUE,size=22):
    s.rect(x,y,w,h,fill='white',stroke=color,width=2)
    txt(s,x+w/2,y+12,title,size,color,True,w-24)
    for i,line in enumerate(lines):txt(s,x+w/2,y+57+i*39,line,20,color,True,w-24)


def outside(s,step):
    titles={
      2:T('P3.2  PostgreSQLの待受とパスワード保存方式を設定する','P3.2  Настройка адреса, порта и хранения паролей','P3.2  PostgreSQL manzili, porti va parol saqlash usuli'),
      3:T('P3.3  Webからの接続を許可する条件を設定する','P3.3  Условия доступа к БД от Web-сервера','P3.3  Web dan DB ga ulanish shartlarini sozlash'),
      5:T('P3.5  DBロール・DBを作り、publicスキーマの権限を設定する','P3.5  Создание ролей, БД и настройка схемы public','P3.5  DB rollari va DB ni yaratish, public schema huquqlarini sozlash'),
      6:T('P3.6  DBロールへパスワードを設定する','P3.6  Пароли ролей PostgreSQL','P3.6  PostgreSQL rollariga parol belgilash'),
      7:T('P3.7  WebサーバーのpsqlからDBへ接続する','P3.7  Подключение psql от Web к DB','P3.7  Web dagi psql orqali DB ga ulanish'),
      8:T('P3.8  既存のDBパスワードをWebサーバー内に保存する','P3.8  Сохранение существующего пароля БД на Web','P3.8  Mavjud DB parolini Web serverda saqlash'),
    }
    txt(s,25,15,titles[step],27,width=1340)
    s.rect(20,65,1360,905,fill='#f1f7fc',stroke='#7e9cb3',width=2)
    txt(s,36,72,'AWS',22)
    s.rect(45,110,1310,830,stroke='#7e9cb3',width=2)
    txt(s,62,117,'VPC  10.20.0.0/16',22)


def expanded(s,role='db'):
    web=role=='web'
    s.rect(70,155,1260,755,fill='#edf5fc' if web else '#fcf6ec',stroke='#86a6bf' if web else '#b1956c',width=2)
    subnet=T('公開サブネット','Публичная подсеть','Ochiq subnet') if web else T('非公開サブネット','Приватная подсеть','Yopiq subnet')
    txt(s,90,165,subnet,22)
    txt(s,1230,165,'10.20.1.0/24' if web else '10.20.2.0/24',20,center=True)
    s.rect(100,215,1200,655,fill='#f8fbfc',stroke=GREEN,width=2)
    txt(s,700,230,'EC2',20,GREEN,True)
    txt(s,700,260,T('Webサーバー','Web-сервер','Web server') if web else T('DBサーバー','DB-сервер','DB server'),26,GREEN,True)
    txt(s,700,302,'Ubuntu OS / '+('10.20.1.20' if web else '10.20.2.20'),20,GREEN,True)


def draw_postgres_step(s,step):
    outside(s,step)
    if step==7:
        draw_connection(s)
        return
    if step==3:
        draw_hba(s)
        return
    expanded(s,'web' if step==8 else 'db')
    if step==2:
        box(s,135,390,335,195,T('DBサーバーの端末','Терминал DB-сервера','DB server terminali'),('OS: ssm-user','sudo nano'),size=23)
        s.rect(620,365,620,290,stroke=BLUE,width=2)
        txt(s,930,382,'postgresql.conf',26,BLUE,True)
        txt(s,930,430,'/etc/postgresql/16/main/',20,center=True)
        txt(s,930,477,"listen_addresses = '10.20.2.20'",23,center=True)
        txt(s,930,529,'port = 5432',23,center=True)
        txt(s,930,581,"password_encryption = 'scram-sha-256'",20,center=True)
        s.path([(470,490),(620,490)],color=BLUE)
        txt(s,545,440,T('編集','Изменить','Tahrirlash'),20,center=True,width=140)
        box(s,620,735,620,95,T('PostgreSQLのプロセス','Процесс PostgreSQL','PostgreSQL process'),size=24,color=GREEN)
        s.path([(1200,655),(1200,735)],color=GREEN)
        txt(s,640,681,T('P3.4の再起動で読み込む','Чтение при перезапуске в P3.4','P3.4 da restart bilan o‘qiladi'),20,width=530)
    elif step==5:
        draw_objects(s)
    elif step==6:
        box(s,135,365,420,400,'psql',('OS: postgres',role_label('postgres')),size=27)
        txt(s,345,535,r'\password catalog_practice_setup',20,center=True,width=395)
        txt(s,345,585,r'\password catalog_practice_app',20,center=True,width=395)
        txt(s,345,685,T('別々のパスワードを入力','Ввести разные пароли','Alohida parollarni kiritish'),21,center=True,width=395)
        s.rect(735,350,535,475,fill='#edf7f4',stroke=GREEN,width=2)
        txt(s,1002,370,'PostgreSQL',27,GREEN,True)
        box(s,765,450,475,135,role_label('catalog_practice_setup'),
            (T('SCRAMのパスワード情報','Сведения о пароле SCRAM','SCRAM parol ma’lumotlari'),),size=21,color=GREEN)
        box(s,765,650,475,135,role_label('catalog_practice_app'),
            (T('SCRAMのパスワード情報','Сведения о пароле SCRAM','SCRAM parol ma’lumotlari'),),size=21,color=GREEN)
        s.path([(555,555),(660,555),(660,510),(765,510)],color=BLUE)
        s.path([(555,605),(690,605),(690,710),(765,710)],color=BLUE)
        txt(s,700,882,T('入力したパスワードの文字は、端末に表示されない','Введённые символы пароля не отображаются в терминале','Kiritilgan parol belgilari terminalda ko‘rinmaydi'),20,center=True,width=1200)
    elif step==8:
        box(s,135,375,340,370,T('Webサーバーの端末','Терминал Web-сервера','Web server terminali'),('OS: ssm-user',),size=23)
        txt(s,305,515,T('既存のDBパスワード','Существующий пароль БД','Mavjud DB paroli'),20,center=True,width=315)
        txt(s,305,568,T('非表示で2回入力','Ввести дважды, скрыто','Yashirin, ikki marta'),20,center=True,width=315)
        box(s,600,365,650,180,'database_secret.py',('OS: root',),size=27)
        txt(s,925,480,T('入力値を確認し、ファイルへ書き込む','Проверить ввод и записать в файл','Kiritishni tekshirib, faylga yozish'),21,center=True,width=610)
        s.path([(475,455),(600,455)],color=BLUE)
        s.path([(925,545),(925,625)],color=BLUE)
        s.rect(600,625,650,210,fill='white',stroke=GREEN,width=2)
        txt(s,925,640,'/etc/jdu-web/db-practice.runtime.env',23,GREEN,True,width=620)
        txt(s,925,690,'DB_NAME: jdu_catalog_practice',20,center=True)
        txt(s,925,732,'DB_USER: catalog_practice_app',20,center=True)
        txt(s,925,778,T('パスワードも保存 / 所有者root / 0600','Пароль также сохранён / владелец root / 0600','Parol ham saqlanadi / egasi root / 0600'),19,GREEN,True,width=620)
        txt(s,700,882,T('DBロールへのパスワード設定はP3.6、Web内への保管はP3.8','Пароль роли БД задаётся в P3.6; хранение на Web — P3.8','DB roli paroli P3.6 da belgilanadi; Web da saqlash — P3.8'),20,center=True,width=1200)


def draw_objects(s):
    box(s,135,365,310,425,T('DBサーバーの端末','Терминал DB-сервера','DB server terminali'),('OS: ssm-user',),size=23)
    txt(s,290,465,'profile_sql.py',23,center=True)
    txt(s,290,510,T('① SQLを生成','① Создать SQL','① SQL tayyorlash'),21,center=True,width=285)
    txt(s,290,552,'01_create_roles.sql',17,center=True)
    txt(s,290,587,'02_prepare_schema.sql',17,center=True)
    txt(s,290,650,'OS: postgres / psql',23,center=True,width=285)
    txt(s,290,695,T('② SQLを実行','② Выполнить SQL','② SQL bajarish'),21,center=True,width=285)
    txt(s,290,747,role_label('postgres'),18,center=True)
    s.path([(290,615),(290,640)],color=BLUE)
    s.rect(550,350,725,485,fill='#edf7f4',stroke=GREEN,width=2)
    txt(s,912,365,'PostgreSQL',27,GREEN,True)
    s.rect(575,420,675,145,fill='white',stroke=GREEN,width=2)
    txt(s,912,430,T('DBロール（各DBに共通）','Роли БД (общие для баз)','DB rollari (DB lar uchun umumiy)'),23,GREEN,True,width=640)
    box(s,595,485,305,60,'catalog_practice_setup',size=19,color=AMBER)
    box(s,925,485,305,60,'catalog_practice_app',size=19,color=BLUE)
    s.path([(445,675),(550,675)],'SQL / local',(497,645),color=BLUE)
    s.rect(575,625,675,190,fill='white',stroke=GREEN,width=2)
    txt(s,912,637,'DB: jdu_catalog_practice',24,GREEN,True)
    txt(s,912,682,T('所有者：catalog_practice_setup','Владелец: catalog_practice_setup','Egasi: catalog_practice_setup'),20,AMBER,True)
    s.rect(600,730,625,80,fill='#fff8e8',stroke=AMBER,width=2)
    txt(s,912,741,T('スキーマ：public / 所有者：catalog_practice_setup','Схема: public / владелец: catalog_practice_setup','Schema: public / egasi: catalog_practice_setup'),20,AMBER,True,width=595)
    txt(s,912,777,'USAGE: catalog_practice_app',16,BLUE,True)
    s.path([(745,545),(745,625)],color=AMBER)
    txt(s,680,577,'OWNER',18,AMBER,True)
    s.path([(1080,545),(1080,625)],color=BLUE)
    txt(s,1165,577,'CONNECT',18,BLUE,True)
    s.path([(1230,515),(1260,515),(1260,785),(1225,785)],color=BLUE)
    txt(s,700,882,T('CONNECT：DBへの接続　　USAGE：publicスキーマの利用','CONNECT: соединение с БД; USAGE: использование схемы public','CONNECT: DB ga ulanish; USAGE: public schema dan foydalanish'),20,center=True,width=1200)


def draw_hba(s):
    s.rect(70,155,1260,195,fill='#edf5fc',stroke='#86a6bf',width=2)
    txt(s,90,165,T('公開サブネット','Публичная подсеть','Ochiq subnet'),22)
    txt(s,1230,165,'10.20.1.0/24',20,center=True)
    box(s,900,205,390,125,'EC2',(T('Webサーバー','Web-сервер','Web server'),'10.20.1.20'),size=19)
    s.rect(70,385,1260,525,fill='#fcf6ec',stroke='#b1956c',width=2)
    txt(s,90,395,T('非公開サブネット','Приватная подсеть','Yopiq subnet'),22)
    txt(s,1230,395,'10.20.2.0/24',20,center=True)
    s.rect(100,445,1200,420,fill='#f8fbfc',stroke=GREEN,width=2)
    txt(s,700,457,'EC2',19,GREEN,True)
    txt(s,700,489,T('DBサーバー','DB-сервер','DB server'),25,GREEN,True)
    txt(s,700,527,'Ubuntu OS / 10.20.2.20',19,GREEN,True)
    box(s,125,595,280,220,T('DBサーバーの端末','Терминал DB','DB terminali'),('OS: ssm-user','sudo nano'),size=23)
    s.rect(460,585,500,240,fill='white',stroke=BLUE,width=2)
    txt(s,710,602,'pg_hba.conf',26,BLUE,True)
    txt(s,710,652,T('接続元：10.20.1.20/32','Источник: 10.20.1.20/32','Manba: 10.20.1.20/32'),20,center=True)
    txt(s,710,697,'jdu_catalog_practice / catalog_practice_app',18,center=True,width=475)
    txt(s,710,742,'scram-sha-256 / reject',21,center=True)
    box(s,1010,585,265,240,'PostgreSQL',
        (T('接続条件を照合','Проверить условия','Shartlarni tekshirish'),T('認証を行う','Аутентификация','Authentication')),size=25,color=GREEN)
    s.path([(405,695),(460,695)],color=BLUE)
    s.path([(960,695),(1010,695)],color=GREEN)
    s.path([(850,585),(850,365),(1095,365),(1095,330)],color=AMBER)
    txt(s,450,220,T('接続元として登録するWebのIP','IP Web, записываемый как источник','Manba sifatida yoziladigan Web IP'),23,center=True,width=690)
    txt(s,450,280,T('実際の接続はP3.7：TCP 5432','Соединение в P3.7: TCP 5432','Haqiqiy ulanish P3.7 da: TCP 5432'),21,center=True,width=690)
    txt(s,700,882,T('ファイルはnanoで編集し、P3.4の再起動でPostgreSQLへ反映する','Файл правится в nano; применяется перезапуском PostgreSQL в P3.4','Fayl nano da tahrirlanadi; PostgreSQL restart bilan P3.4 da qo‘llaydi'),20,center=True,width=1200)


def draw_connection(s):
    s.rect(70,155,1260,300,fill='#edf5fc',stroke='#86a6bf',width=2)
    txt(s,90,165,T('公開サブネット','Публичная подсеть','Ochiq subnet'),22)
    txt(s,1230,165,'10.20.1.0/24',20,center=True)
    box(s,760,205,540,220,'EC2',(T('Webサーバー','Web-сервер','Web server'),'10.20.1.20','psql / OS: ssm-user'),size=19)
    s.rect(70,500,1260,405,fill='#fcf6ec',stroke='#b1956c',width=2)
    txt(s,90,510,T('非公開サブネット','Приватная подсеть','Yopiq subnet'),22)
    txt(s,1230,510,'10.20.2.0/24',20,center=True)
    box(s,120,560,350,240,'EC2',(T('DNSサーバー','DNS-сервер','DNS server'),'10.20.2.10','practice-db.lab.test'),size=19)
    box(s,715,550,585,300,'EC2',(T('DBサーバー','DB-сервер','DB server'),'10.20.2.20'),size=19)
    s.rect(745,710,525,120,fill='#edf7f4',stroke=GREEN,width=2)
    txt(s,1007,720,'PostgreSQL',24,GREEN,True)
    txt(s,1007,760,'DB: jdu_catalog_practice',21,center=True)
    txt(s,1007,797,role_label('catalog_practice_app'),20,center=True)
    s.path([(760,315),(560,315),(560,620),(470,620)],'DNS / UDP + TCP 53',(530,470),color=BLUE)
    s.path([(470,735),(650,735),(650,380),(760,380)],color=GREEN)
    txt(s,550,250,'practice-db.lab.test',20,center=True)
    txt(s,730,465,'10.20.2.20',19,GREEN,True)
    txt(s,100,225,T('① IPアドレスで接続','① Подключение по IP','① IP manzil bilan ulanish'),20,width=310)
    txt(s,100,270,'10.20.2.20',22)
    txt(s,100,335,T('② 名前で接続','② Подключение по имени','② Nom bilan ulanish'),20,width=310)
    txt(s,100,380,'practice-db.lab.test',22)
    s.path([(850,425),(850,480),(950,480),(950,550)],color=BLUE)
    txt(s,1070,470,'SQL / TCP 5432',21,center=True)
    s.path([(1210,550),(1210,425)],color=GREEN)
    txt(s,700,882,T('SQLの結果をWebのpsqlへ返す：DB名・DBロール・1','Результат SQL возвращается psql: имя БД, роль БД, 1','SQL natijasi psql ga qaytadi: DB nomi, DB roli, 1'),20,center=True,width=1200)
