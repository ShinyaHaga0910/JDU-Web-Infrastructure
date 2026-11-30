"""Editable diagrams for the second half of the textbook; no AWS operations."""
from build_chapter01 import Scene, BLUE, GREEN, AMBER


def cards(ch, number, stem, title, entries, note):
    """Three successive conceptual stages, explicitly labelled as such."""
    s=Scene(1600,910,title)
    s.text(40,18,f'図{ch}-{number}  {title}',35)
    s.text(55,100,'左から順に、情報や処理の対応を読む',28)
    for i,(heading,lines) in enumerate(entries):
        x=40+i*535;c=(BLUE,GREEN,AMBER)[i]
        s.rect(x,210,490,420,'#f7f9fc',c)
        s.text(x+245,240,heading,31,c,center=True)
        for j,line in enumerate(lines):s.text(x+245,330+j*68,line,27,center=True)
        if i<2:s.arrow([(x+490,465),(x+535,465)],c)
    for i,line in enumerate(note):s.text(55,725+i*65,line,28)
    s.save(f'ch{ch:02}-fig{number:02}-{stem}')


def rows(ch,number,stem,title,pairs,note):
    """Side-by-side mappings, not additional machines or network hops."""
    s=Scene(1600,1100,title)
    s.text(40,18,f'図{ch}-{number}  {title}',35)
    s.text(55,98,'同じ高さの枠を一組として読む',28)
    for i,(left,right) in enumerate(pairs):
        y=180+i*225;c=(BLUE,GREEN,AMBER)[i%3]
        s.rect(40,y,610,175,'#f7f9fc',c)
        s.rect(830,y,730,175,'#f7f9fc',c)
        for j,line in enumerate(left):s.text(345,y+25+j*65,line,30,c,center=True)
        for j,line in enumerate(right):s.text(1195,y+25+j*65,line,29,c,center=True)
        s.arrow([(650,y+88),(830,y+88)],c)
    for i,line in enumerate(note):s.text(55,930+i*65,line,28)
    s.save(f'ch{ch:02}-fig{number:02}-{stem}')


def stack(ch,number,stem,title,entries,note):
    s=Scene(1600,1120,title)
    s.text(40,18,f'図{ch}-{number}  {title}',35)
    for i,(heading,detail) in enumerate(entries):
        y=130+i*205;c=(BLUE,GREEN,AMBER,BLUE)[i]
        s.rect(160,y,1280,155,'#f7f9fc',c)
        s.text(800,y+18,heading,32,c,center=True)
        s.text(800,y+82,detail,29,center=True)
        if i<len(entries)-1:s.arrow([(800,y+155),(800,y+205)],c)
    for i,line in enumerate(note):s.text(55,1010+i*57,line,28)
    s.save(f'ch{ch:02}-fig{number:02}-{stem}')


def chapter07():
    s=Scene(1800,1240,'DNSサーバー内の設定ファイル、namedのプロセス、管理用端末と、自分自身へのDNS問い合わせを示す')
    s.text(40,18,'図7-1  DNSサーバー内で設定を反映し、自分自身へ問い合わせる',35)
    s.rect(35,110,1730,1060,'#f8fafc','#7991aa')
    s.text(60,128,'AWS',30)
    s.rect(65,185,1660,950,'#f3f8f5',GREEN)
    s.text(95,205,'VPC',30,GREEN)
    s.rect(110,270,1580,800,'#edf7f0',GREEN)
    s.text(900,288,'EC2',26,center=True)
    s.text(900,335,'DNSサーバー',33,GREEN,center=True)
    s.text(900,392,'10.20.2.10',28,center=True)
    s.rect(160,465,600,280,'#ffffff',BLUE)
    s.text(460,484,'① 設定ファイルを検査する',30,BLUE,center=True)
    for i,line in enumerate(('named.conf.options','named.conf.local','zones/db.lab.test')):
        s.text(460,555+i*54,line,28,center=True)
    s.rect(1140,465,480,280,'#ffffff',GREEN)
    s.text(1380,494,'namedのプロセス',32,GREEN,center=True)
    s.text(1380,579,'53番ポートで受付',28,center=True)
    s.text(1380,648,'UDP / TCP',27,GREEN,center=True)
    s.arrow([(760,610),(1140,610)],BLUE)
    s.text(950,489,'② namedを再起動',28,BLUE,center=True)
    s.text(950,545,'設定を読み込む',28,BLUE,center=True)
    s.rect(160,820,600,190,'#ffffff',GREEN)
    s.text(460,839,'DNSサーバー内の端末',29,GREEN,center=True)
    s.text(460,915,'dig @127.0.0.1 guide.lab.test A',26,center=True)
    s.arrow([(760,860),(1320,860),(1320,745)],GREEN)
    s.text(1025,790,'③ 127.0.0.1へ問い合わせる',27,GREEN,center=True)
    s.arrow([(1510,745),(1510,960),(760,960)],GREEN)
    s.text(1080,988,'④ 10.20.1.20 を回答',28,GREEN,center=True)
    s.text(55,1190,'青：再起動したnamedが設定を読み込む　　緑：同じDNSサーバー内の問い合わせと回答',27)
    s.save('ch07-fig01-server-check')

    s=Scene(1800,1280,'踏み台サーバーとWebサーバーの各端末から、OSの問い合わせ先を変更せずにdigで内部DNSへUDPとTCPの問い合わせを行う')
    s.text(40,18,'図7-2  接続元の2台から、DNSサーバーへ直接問い合わせる',35)
    s.rect(35,110,1730,1110,'#f8fafc','#7991aa')
    s.text(60,128,'AWS',30)
    s.rect(65,185,1660,1000,'#f3f8f5',GREEN)
    s.text(95,205,'VPC（内部ネットワーク）',30,GREEN)
    for y,role,ip in ((275,'踏み台サーバー','10.20.1.10'),(735,'Webサーバー','10.20.1.20')):
        s.rect(110,y,640,400,'#edf5fc',BLUE)
        s.text(430,y+18,'EC2',26,center=True)
        s.text(430,y+63,role,33,BLUE,center=True)
        s.text(430,y+123,ip,28,center=True)
        s.rect(150,y+180,560,180,'#ffffff',GREEN)
        s.text(430,y+195,'端末でdigを実行',28,GREEN,center=True)
        s.text(430,y+247,'dig @10.20.2.10 guide.lab.test A',23,center=True)
        s.text(430,y+300,'dig @10.20.2.10 guide.lab.test A +tcp',22,center=True)
    s.rect(1220,430,470,670,'#ffffff',GREEN)
    s.text(1455,451,'EC2',26,center=True)
    s.text(1455,500,'DNSサーバー',33,GREEN,center=True)
    s.text(1455,565,'10.20.2.10',29,center=True)
    s.text(1455,635,'UDP/TCP・53番ポート',26,GREEN,center=True)
    s.text(1455,743,'登録したレコード',28,center=True)
    s.text(1455,805,'guide.lab.test',31,GREEN,center=True)
    s.text(1455,865,'→ 10.20.1.20',31,GREEN,center=True)
    for y in (525,985):
        s.arrow([(710,y),(1220,y)],GREEN)
        s.text(965,y-100,'① guide.lab.test のIPv4は？',26,GREEN,center=True)
        s.text(965,y-52,'DNS：UDP/TCP・53番ポート',25,GREEN,center=True)
        s.arrow([(1220,y+100),(710,y+100)],GREEN)
        s.text(965,y+139,'② 10.20.1.20 を回答',27,GREEN,center=True)
    s.text(55,1240,'それぞれのサーバーから同じ確認を行う。digの実行では、OSの普段の問い合わせ先は変わらない。',26)
    s.save('ch07-fig02-client-check')

    s=Scene(1800,1340,'踏み台サーバーとWebサーバーのそれぞれのUbuntu OSで、Netplan設定ファイルに問い合わせ先DNSを書き、適用してOSのDNS設定へ反映する')
    s.text(40,18,'図7-3  2台それぞれのOSに、問い合わせ先DNSを設定する',35)
    s.rect(35,110,1730,1160,'#f8fafc','#7991aa')
    s.text(60,128,'AWS',30)
    s.rect(65,185,1660,1045,'#f3f8f5',GREEN)
    s.text(95,205,'VPC（内部ネットワーク）',30,GREEN)
    for x,role,ip in ((110,'踏み台サーバー','10.20.1.10'),(910,'Webサーバー','10.20.1.20')):
        center=x+375
        s.rect(x,275,750,905,'#edf5fc',BLUE)
        s.text(center,295,'EC2',26,center=True)
        s.text(center,341,role,33,BLUE,center=True)
        s.text(center,402,ip,28,center=True)
        s.rect(x+40,465,670,270,'#ffffff',BLUE)
        s.text(center,484,'① OSのネットワーク設定ファイル',29,BLUE,center=True)
        s.text(center,540,'/etc/netplan/ 内の既存のYAML',27,center=True)
        s.text(x+75,595,'nameservers:',27)
        s.text(x+100,650,'addresses: [10.20.2.10]',27)
        s.arrow([(x+650,735),(x+650,935)],BLUE)
        s.text(x+70,765,'② 保存した設定をOSへ適用する',28,BLUE)
        s.text(x+70,823,'sudo netplan generate',27)
        s.text(x+70,875,'sudo netplan apply',27)
        s.rect(x+40,935,670,220,'#edf7f0',GREEN)
        s.text(center,955,'③ 動作中のOSのDNS設定',29,GREEN,center=True)
        s.text(center,1020,'問い合わせ先：10.20.2.10',29,center=True)
        s.text(center,1085,'resolvectl dns で確認する',27,center=True)
    s.text(55,1295,'設定する10.20.2.10は、内部DNSサーバーのIPアドレスである。',28)
    s.save('ch07-fig03-resolver')
    s=Scene(1800,1260,'AWSのVPC内で、踏み台サーバー上のブラウザがFQDNを使い、内部DNSで得たIPのWebサーバーへHTTP接続するコンポーネント図')
    s.text(40,18,'図7-4  踏み台サーバーのブラウザからFQDNでアクセスする',35)
    s.rect(35,110,1730,1090,'#f8fafc','#7991aa')
    s.text(60,127,'AWS',30)
    s.rect(65,185,1660,985,'#f3f8f5',GREEN)
    s.text(95,204,'VPC（内部ネットワーク）',30,GREEN)

    s.rect(110,280,640,820,'#edf5fc',BLUE)
    s.text(430,300,'EC2',26,center=True)
    s.text(430,346,'踏み台サーバー',33,BLUE,center=True)
    s.text(430,407,'10.20.1.10',27,center=True)
    s.rect(150,465,560,225,'#ffffff',BLUE)
    s.text(430,483,'ブラウザ',31,BLUE,center=True)
    s.text(430,550,'http://guide.lab.test/example.txt',26,BLUE,center=True)
    s.rect(150,820,560,200,'#ffffff',GREEN)
    s.text(430,843,'OSの名前解決',30,GREEN,center=True)
    s.text(430,915,'問い合わせ先：10.20.2.10',27,center=True)
    s.arrow([(430,690),(430,820)],GREEN)
    s.text(465,738,'名前解決を依頼する',27,GREEN)

    s.rect(1220,290,470,380,'#ffffff',BLUE)
    s.text(1455,311,'EC2',26,center=True)
    s.text(1455,358,'Webサーバー',33,BLUE,center=True)
    s.text(1455,423,'10.20.1.20',29,center=True)
    s.text(1455,483,'HTTP：80番ポート',27,BLUE,center=True)
    s.arrow([(710,555),(1220,555)],BLUE)
    s.text(965,451,'③ HTTPリクエスト',29,BLUE,center=True)
    s.text(965,502,'TCPで80番ポートへ',27,BLUE,center=True)
    s.arrow([(1220,630),(710,630)],BLUE)
    s.text(965,660,'④ HTTPレスポンス',29,BLUE,center=True)

    s.rect(1220,820,470,280,'#ffffff',GREEN)
    s.text(1455,840,'EC2',26,center=True)
    s.text(1455,888,'DNSサーバー',33,GREEN,center=True)
    s.text(1455,952,'10.20.2.10',29,center=True)
    s.text(1455,1020,'DNS：53番ポート',27,GREEN,center=True)
    s.arrow([(710,890),(1220,890)],GREEN)
    s.text(965,777,'① guide.lab.test のIPv4は？',26,GREEN,center=True)
    s.text(965,840,'DNS：UDP/TCP・53番ポート',25,GREEN,center=True)
    s.arrow([(1220,995),(710,995)],GREEN)
    s.text(965,1034,'② 10.20.1.20 を回答',28,GREEN,center=True)
    s.text(55,1220,'緑：名前解決の通信　　青：名前解決の後に行うHTTP通信',28)
    s.save('ch07-fig04-browser-fqdn')


def chapter08():
    red='#b13c35'
    def cross(s,x,y):
        for a,b in (((x-17,y-17),(x+17,y+17)),((x-17,y+17),(x+17,y-17))):
            s.draw.line((a,b),fill=red,width=6)
            s.svg.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{red}" stroke-width="6"/>')
    def speech(s,x,y,w,h,tip,color):
        edge=x if tip[0]<x else x+w
        points=[(edge,y+h/2-22),tip,(edge,y+h/2+22)]
        s.draw.polygon(points,fill='#fff9f2',outline=color,width=2)
        s.svg.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in points)+f'" fill="#fff9f2" stroke="{color}" stroke-width="2"/>')
        s.rect(x,y,w,h,'#fff9f2',color)

    s=Scene(1800,1260,'AWSのVPC内のWebサーバーで動くpsqlとアプリが、非公開サブネットのDBサーバーのPostgreSQLへ別々にSQLを送る二つの経路')
    s.text(40,18,'図8-1  psqlとアプリから、DBサーバーへSQLを送る',35)
    s.rect(35,100,1730,1110,'#f8fafc','#7991aa');s.text(60,118,'AWS',29)
    s.rect(70,180,1660,990,'#f3f8f5',GREEN);s.text(95,197,'VPC',29,GREEN)
    s.text(1070,205,'SQLの通信：TCPの5432番ポート',27,center=True)
    s.rect(110,275,745,850,'#edf5fc',BLUE)
    s.text(482,292,'公開サブネット',27,BLUE,center=True)
    s.rect(145,365,675,720,'#ffffff',BLUE)
    s.text(482,383,'EC2 Webサーバー',31,BLUE,center=True)
    s.text(482,435,'10.20.1.20',27,center=True)
    s.rect(180,510,605,190,'#edf5fc',BLUE)
    s.text(482,525,'端末で起動したpsqlのプロセス',29,BLUE,center=True)
    s.text(482,595,'人がSQLを入力する',30,center=True)
    s.text(482,651,'返ってきた結果を端末に表示',27,center=True)
    s.rect(180,805,605,230,'#edf7f0',GREEN)
    s.text(482,825,'アプリのプロセス',31,GREEN,center=True)
    s.text(482,891,'処理に必要なSQLを送る',29,center=True)
    s.text(482,954,'DB接続用ライブラリを利用',27,center=True)
    s.rect(1100,275,590,850,'#fff8ee',AMBER)
    s.text(1395,292,'非公開サブネット',27,AMBER,center=True)
    s.rect(1130,365,530,720,'#ffffff',GREEN)
    s.text(1395,383,'EC2 DBサーバー',31,GREEN,center=True)
    s.text(1395,435,'10.20.2.20',27,center=True)
    s.rect(1160,510,470,525,'#edf7f0',GREEN)
    s.text(1395,535,'PostgreSQL',35,GREEN,center=True)
    s.text(1395,610,'SQLを処理する',29,center=True)
    s.rect(1210,725,370,200,'#ffffff',GREEN)
    s.text(1395,748,'データベース',29,GREEN,center=True)
    s.text(1395,820,'表・データ',29,center=True)
    for y,c in ((570,BLUE),(875,GREEN)):
        s.arrow([(785,y),(1160,y)],c);s.text(967,y-50,'SQL',29,c,center=True)
        s.arrow([(1160,y+90),(785,y+90)],c);s.text(967,y+109,'結果',28,c,center=True)
    s.save('ch08-fig01-clients')

    s=Scene(1800,1160,'主キーの重複、負の数量、数量の未設定を、それぞれ主キー、CHECK、NOT NULLの制約が拒否し、保存済みの行は保持する')
    s.text(40,18,'図8-2  主キーと数量の制約が、不正な変更を拒否する',35)
    s.rect(250,110,1300,120,'#edf7f0',GREEN)
    s.text(900,135,'保存済みの行：id = 1 ／ Desk ／ quantity = 6',32,GREEN,center=True)
    s.text(330,255,'行おうとするSQLの操作',29,BLUE,center=True)
    s.text(1360,255,'PostgreSQLが拒否する理由',29,red,center=True)
    cases=[(320,'別の備品を追加','id = 1 ／ Mouse ／ quantity = 3','PRIMARY KEY (id)','同じid = 1があるため、追加を拒否'),
           (575,'Deskの数量を変更','quantity = -1','CHECK (quantity >= 0)','数量を0以上にする条件に違反する'),
           (830,'Deskの数量を未設定にする','quantity = NULL','NOT NULL','数量を必須にする条件に違反する')]
    for y,title,value,rule,reason in cases:
        s.rect(80,y,530,165,'#edf5fc',BLUE)
        s.text(345,y+17,title,28,BLUE,center=True);s.text(345,y+88,value,25,center=True)
        s.arrow([(610,y+80),(815,y+80)],red);cross(s,840,y+80)
        speech(s,1000,y,720,165,(875,y+80),red)
        s.text(1360,y+17,rule,31,red,center=True);s.text(1360,y+91,reason,28,center=True)
    s.save('ch08-fig02-constraints')

    s=Scene(1800,1080,'保管場所の表にあるid1への関連付けは可能で、存在しないid9への関連付けは外部キー制約が拒否する')
    s.text(40,18,'図8-3  外部キーで、存在する保管場所へ関連付ける',35)
    s.rect(35,110,1730,910,'#f3f8f5',GREEN);s.text(65,130,'PostgreSQL内のデータベース',29,GREEN)
    s.rect(100,260,580,420,'#ffffff',GREEN)
    s.text(390,280,'保管場所の表',32,GREEN,center=True)
    s.rect(135,380,510,100,'#edf7f0',GREEN)
    s.text(390,409,'id = 1 ／ 倉庫A',31,center=True)
    s.rect(135,525,510,100,'#edf7f0',GREEN)
    s.text(390,553,'id = 2 ／ 教室B',31,center=True)
    s.rect(1150,360,550,140,'#ffffff',BLUE)
    s.text(1425,380,'備品の保管場所に1を指定',28,BLUE,center=True)
    s.text(1425,437,'location_id = 1',29,center=True)
    s.arrow([(1150,430),(680,430)],GREEN)
    s.text(915,340,'登録済みのid = 1へ関連付ける',25,GREEN,center=True)
    s.rect(1150,740,550,150,'#ffffff',BLUE)
    s.text(1425,758,'備品の保管場所に9を指定',28,BLUE,center=True)
    s.text(1425,822,'location_id = 9',29,center=True)
    s.arrow([(1150,815),(895,815)],red);cross(s,865,815)
    speech(s,100,760,580,180,(830,815),red)
    s.text(390,780,'外部キー制約により拒否',30,red,center=True)
    s.text(390,854,'id = 9の保管場所が存在しない',28,center=True)
    s.save('ch08-fig03-foreign-key')

    s=Scene(1800,1290,'送金の二つのSQLを一つのトランザクションで実行し、二番目のSQLが成功なら両方確定、エラーなら先の減額もROLLBACKで取り消す')
    s.text(40,18,'図8-4  送金を確定する場合と、SQLエラーで取り消す場合',35)
    s.rect(250,110,1300,120,'#f7f9fc',BLUE)
    s.text(900,143,'開始前：口座A 1000 ／ 口座B 500',34,BLUE,center=True)
    s.arrow([(900,230),(900,295)],BLUE)
    s.rect(400,295,1000,405,'#edf5fc',BLUE)
    s.text(900,315,'BEGIN：同じDB接続で開始',32,BLUE,center=True)
    s.text(900,410,'① 口座Aを100減らす：1000 → 900',32,center=True)
    s.arrow([(900,465),(900,500)],BLUE)
    s.text(900,535,'② 口座Bへ100を加算するSQLを実行',32,center=True)
    s.text(900,625,'この段階では、まだ確定していない',28,BLUE,center=True)
    s.arrow([(900,700),(900,745)],BLUE)
    points=[(900,745),(1140,815),(900,885),(660,815)]
    s.draw.polygon(points,fill='#ffffff',outline=BLUE,width=2)
    s.svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="#ffffff" stroke="{BLUE}" stroke-width="2"/>')
    s.text(900,791,'②のSQLは成功？',31,BLUE,center=True)
    s.arrow([(660,815),(450,815),(450,1060)],GREEN)
    s.text(450,945,'成功',31,GREEN,center=True)
    s.arrow([(1140,815),(1350,815),(1350,1060)],red);cross(s,1350,920)
    speech(s,1435,860,300,120,(1380,920),red)
    s.text(1585,878,'SQLエラー',30,red,center=True);s.text(1585,933,'発生',29,red,center=True)
    s.rect(60,1060,780,190,'#edf7f0',GREEN)
    s.text(450,1080,'COMMIT：両方の変更を確定',32,GREEN,center=True)
    s.text(450,1165,'口座A 900 ／ 口座B 600',33,center=True)
    s.rect(960,1060,780,190,'#fff7e9',AMBER)
    s.text(1350,1080,'ROLLBACK：今回の変更を取消',32,AMBER,center=True)
    s.text(1350,1165,'口座A 1000 ／ 口座B 500',33,center=True)
    s.save('ch08-fig04-transaction')

    s=Scene(1800,1450,'Webサーバー上の二つの接続がDBサーバーの同じ口座行をFOR UPDATEで読み、後の接続は先の確定を待って更新後の300を読む')
    s.text(40,18,'図8-5  同じ口座行をロックして読むときの順序',35)
    for x,w,title,detail,c in ((55,470,'同じWebサーバー内','接続A',BLUE),
                              (650,500,'DBサーバー','PostgreSQL',GREEN),
                              (1290,455,'同じWebサーバー内','接続B',AMBER)):
        s.rect(x,110,w,140,'#f7f9fc',c)
        s.text(x+w/2,125,title,31,c,center=True)
        s.text(x+w/2,187,detail,30,c,center=True)
    s.text(900,280,'SQLの通信：TCPの5432番ポート',27,center=True)
    s.rect(650,335,500,990,'#f3f8f5',GREEN)
    s.arrow([(25,345),(25,1350)],'#7991aa',width=3)
    s.text(55,1360,'下に進むほど、後の時刻',27)

    s.text(285,350,'① FOR UPDATEで読む',28,BLUE,center=True)
    s.arrow([(525,425),(700,425)],BLUE)
    s.rect(700,370,400,110,'#ffffff',BLUE)
    s.text(900,383,'残高1000',31,center=True)
    s.text(900,436,'Aが行をロック',27,BLUE,center=True)
    s.arrow([(700,515),(525,515)],GREEN)
    s.text(285,550,'1000を受け取り、出金可能と判断',26,center=True)

    s.text(1517,603,'② FOR UPDATEで読む',28,AMBER,center=True)
    s.arrow([(1290,675),(1100,675)],AMBER)
    s.rect(700,620,400,115,'#fff7e9',AMBER)
    s.text(900,647,'Bの処理は待機',30,AMBER,center=True)
    s.arrow([(1517,730),(1517,1065)],AMBER,dashed=True)
    s.text(1585,845,'待機',28,AMBER)

    s.text(285,815,'③ 700減らしてCOMMIT',28,BLUE,center=True)
    s.arrow([(525,890),(700,890)],BLUE)
    s.rect(700,825,400,135,'#edf7f0',GREEN)
    s.text(900,842,'残高300を確定',29,GREEN,center=True)
    s.text(900,905,'Aのロックを解放',27,GREEN,center=True)

    s.rect(700,1065,400,155,'#ffffff',AMBER)
    s.text(900,1082,'Bが行をロック',28,AMBER,center=True)
    s.text(900,1150,'読み取る残高は300',29,center=True)
    s.arrow([(1100,1140),(1290,1140)],GREEN)
    s.text(1517,1210,'④ 残高300を受け取る',28,GREEN,center=True)
    s.text(1517,1270,'残高不足のためROLLBACK',27,center=True)
    s.save('ch08-fig05-row-lock')


def chapter09():
    stack(9,1,'connection','WebからDBへ接続して操作する条件',[
        ('名前解決と接続先','db.lab.test → 10.20.2.20'),
        ('通信許可・待受','WebからTCPでDBサーバーの5432番ポートへ'),
        ('HBAと認証','DB名・ロール・送信元を照合し、定めた方式で認証'),
        ('SQL権限','接続後、対象の表で許された操作を行う')],
        ['パスワードは、すべての条件をまとめて満たすものではない。'])



def chapter10():
    s=Scene(2000,1160,'同じWebサーバー内のNginxからGunicornへHTTPで転送し、GunicornがDjango製アプリを呼び出す。アプリが別のDBサーバーを利用する')
    s.text(40,18,'図10-1  HTTPの受付、Pythonアプリの実行、DBの分担',38)
    s.rect(40,145,1390,820,'#f7f9fc',BLUE)
    s.text(735,170,'EC2',29,center=True)
    s.text(735,222,'Webサーバー',38,BLUE,center=True)
    s.rect(90,450,380,300,'#edf5fc',BLUE)
    s.text(280,477,'Nginx',39,BLUE,center=True)
    s.text(280,556,'HTTPを受け付ける',32,center=True)
    s.text(280,637,'80番・8080番ポート',30,center=True)
    s.arrow([(470,550),(680,550)],GREEN)
    s.text(570,425,'HTTP転送',32,GREEN,center=True)
    s.text(570,481,'TCP・8000番',27,GREEN,center=True)
    s.arrow([(680,705),(470,705)],GREEN)
    s.text(570,766,'レスポンス',29,GREEN,center=True)
    s.rect(680,340,690,540,'#edf7f0',GREEN)
    s.text(1025,365,'Gunicorn',39,GREEN,center=True)
    s.text(1025,432,'待受：127.0.0.1:8000',32,center=True)
    s.text(1025,504,'WSGIの取り決めでアプリを呼び出す',29,GREEN,center=True)
    s.rect(735,580,580,235,'#ffffff',GREEN)
    s.text(1025,604,'Djangoを使った提供アプリ',34,GREEN,center=True)
    s.text(1025,675,'Gunicornの処理用プロセス内で実行',28,center=True)
    s.text(1025,740,'DBの読み書き・HTML生成',30,center=True)
    s.rect(1640,495,320,355,'#ffffff',AMBER)
    s.text(1800,520,'EC2',29,center=True)
    s.text(1800,575,'DBサーバー',35,AMBER,center=True)
    s.text(1800,655,'PostgreSQL',34,AMBER,center=True)
    s.text(1800,735,'10.20.2.20',30,center=True)
    s.arrow([(1370,670),(1640,670)],AMBER)
    s.text(1505,520,'DB接続',31,AMBER,center=True)
    s.text(1505,577,'TCP・5432番',29,AMBER,center=True)
    s.arrow([(1640,780),(1370,780)],AMBER)
    s.text(1505,817,'結果',30,AMBER,center=True)
    s.text(55,1020,'Djangoはアプリが利用する枠組み。Gunicornが提供アプリのコードを読み込み、実行する。',32)
    s.text(55,1090,'緑：同じWebサーバー内の連携　　茶：別のDBサーバーへの通信',31)
    s.save('ch10-fig01-components')

    s=Scene(2020,1540,'一般利用者はインターネットからWebへ、管理担当者はRDPで踏み台へ入り、そのブラウザから内部ネットワークでWebの管理入口へ接続する')
    s.text(40,18,'図10-2  備品管理アプリの一般利用と管理者利用',39)
    s.text(225,120,'インターネット側',33,center=True)
    s.rect(480,115,1500,1360,'#fafbfe','#8298ad')
    s.text(520,140,'AWS',34)
    s.rect(760,195,1180,1240,'#f7f9fc','#8298ad')
    s.text(795,220,'今回のVPC：内部ネットワーク',31)
    s.rect(40,340,360,290,'#ffffff',BLUE)
    s.text(220,370,'一般利用者のPC',34,BLUE,center=True)
    s.text(220,448,'ブラウザ',34,center=True)
    s.text(220,535,'公開された備品一覧',30,center=True)
    s.rect(40,890,360,300,'#ffffff',GREEN)
    s.text(220,920,'アプリ管理担当者のPC',29,GREEN,center=True)
    s.text(220,1000,'RDPで遠隔操作',32,center=True)
    s.text(220,1080,'TCP・3389番ポート',29,center=True)
    s.rect(525,340,185,850,'#ffffff','#8298ad')
    for y,line in [(665,'Internet'),(723,'Gateway'),(800,'AWS IGW')]:
        s.text(617,y,line,27,center=True)
    s.arrow([(400,510),(525,510)],BLUE)
    s.arrow([(710,510),(1325,510)],BLUE)
    s.text(1005,360,'公開IPへHTTP接続',32,BLUE,center=True)
    s.text(1005,416,'TCP・80番ポート',31,BLUE,center=True)
    s.arrow([(400,1050),(525,1050)],GREEN)
    s.arrow([(710,1050),(800,1050)],GREEN)
    s.rect(800,850,395,350,'#ffffff',GREEN)
    s.text(997,870,'EC2',28,center=True)
    s.text(997,919,'踏み台サーバー',34,GREEN,center=True)
    s.text(997,985,'10.20.1.10',29,center=True)
    s.text(997,1100,'この中のブラウザを使う',28,center=True)
    s.rect(1290,270,620,730,'#edf5fc',BLUE)
    s.text(1600,288,'EC2',28,center=True)
    s.text(1600,335,'Webサーバー',35,BLUE,center=True)
    s.rect(1325,420,270,510,'#ffffff',BLUE)
    s.text(1460,439,'Nginx',34,BLUE,center=True)
    s.text(1460,515,'80番ポート',31,BLUE,center=True)
    s.text(1460,574,'一般一覧',31,BLUE,center=True)
    s.text(1460,756,'8080番ポート',30,GREEN,center=True)
    s.text(1460,819,'アプリの管理画面',28,GREEN,center=True)
    s.rect(1640,470,235,410,'#edf7f0',GREEN)
    s.text(1757,500,'Gunicorn',32,GREEN,center=True)
    s.text(1757,595,'Django製',31,center=True)
    s.text(1757,648,'アプリ',31,center=True)
    s.text(1757,755,'同じWeb内',27,center=True)
    s.text(1757,807,'8000番ポート',25,center=True)
    s.arrow([(1595,540),(1640,540)],BLUE)
    s.arrow([(1595,800),(1640,800)],GREEN)
    s.arrow([(1195,1050),(1240,1050),(1240,800),(1325,800)],GREEN)
    s.text(1000,670,'内部IPへHTTP接続',31,GREEN,center=True)
    s.text(1000,725,'10.20.1.20：8080番',31,GREEN,center=True)
    s.rect(1450,1200,425,195,'#ffffff',AMBER)
    s.text(1662,1214,'EC2',27,center=True)
    s.text(1662,1260,'DBサーバー',33,AMBER,center=True)
    s.text(1662,1325,'PostgreSQL',31,AMBER,center=True)
    s.arrow([(1757,880),(1757,1000),(1757,1200)],AMBER)
    s.text(1515,1040,'アプリからDBへ',29,AMBER,center=True)
    s.text(1515,1100,'TCP・5432番ポート',29,AMBER,center=True)
    s.text(55,1495,'青：一般利用　　緑：アプリ管理者の利用　　茶：アプリとDBの通信',30)
    s.save('ch10-fig02-entries')

    def sequence(number,stem,title,admin=False):
        s=Scene(2020,1560,title)
        s.text(40,18,f'図10-{number}  {title}',39)
        s.rect(45,140,360,1350,'#f7f9fc',GREEN if admin else BLUE)
        s.rect(475,140,900,1350,'#f7f9fc',BLUE)
        s.rect(1450,140,525,1350,'#f7f9fc',AMBER)
        s.text(225,160,'EC2 踏み台サーバー' if admin else '一般利用者のPC',29,center=True)
        s.text(925,160,'EC2 Webサーバー',32,BLUE,center=True)
        s.text(1712,160,'EC2 DBサーバー',32,AMBER,center=True)
        xs=(225,650,1160,1712)
        for x,label in zip(xs,('ブラウザ','Nginx','Gunicorn','PostgreSQL')):
            s.text(x,240,label,35,center=True)
            s.arrow([(x,350),(x,1450)],'#bcc9d6',True,2)
        s.text(1160,300,'Django製アプリを実行',28,GREEN,center=True)
        if admin:
            s.text(225,284,'アプリにログイン済み',26,GREEN,center=True)
        steps=[
            (1,225,650,410,'POST：入力内容を送る' if admin else 'GET：一覧を開く',BLUE),
            (2,650,1160,570,'HTTPでアプリへ転送',GREEN),
        ]
        for num,start,end,y,label,color in steps:
            s.arrow([(start,y),(end,y)],color)
            s.text((start+end)/2,y-96,f'{num}  {label}',30,color,center=True)
            port=('TCP・8080番ポート' if admin else 'TCP・80番ポート') if num==1 else 'TCP・8000番ポート'
            s.text((start+end)/2,y-48,port,27,color,center=True)
        if admin:
            s.rect(960,670,400,120,'#edf7f0',GREEN)
            s.text(1160,688,'3  アプリが権限と',31,GREEN,center=True)
            s.text(1160,741,'入力値を確認する',31,GREEN,center=True)
            s.arrow([(1160,935),(1712,935)],AMBER)
            s.text(1436,829,'4  INSERT または UPDATE',31,AMBER,center=True)
            s.text(1436,881,'TCP・5432番ポート',29,AMBER,center=True)
            s.arrow([(1712,1085),(1160,1085)],AMBER)
            s.text(1436,1031,'5  保存結果',32,AMBER,center=True)
            response='6  保存後の移動先を含むHTTPレスポンス'
        else:
            s.arrow([(1160,750),(1712,750)],AMBER)
            s.text(1436,644,'3  SELECT：公開する備品',31,AMBER,center=True)
            s.text(1436,696,'TCP・5432番ポート',29,AMBER,center=True)
            s.arrow([(1712,920),(1160,920)],AMBER)
            s.text(1436,865,'4  備品の値',32,AMBER,center=True)
            s.rect(960,1010,400,100,'#edf7f0',GREEN)
            s.text(1160,1039,'5  値をHTMLへ組み込む',29,GREEN,center=True)
            response='6  HTMLを含むHTTPレスポンス'
        s.arrow([(1160,1270),(650,1270)],GREEN)
        s.arrow([(650,1270),(225,1270)],BLUE)
        s.rect(240,1150,1000,90,'#ffffff','#ffffff',0)
        s.text(700,1165,response,31,BLUE,center=True)
        s.rect(240,1320,1000,90,'#ffffff','#ffffff',0)
        s.text(700,1340,'Gunicorn → Nginx → ブラウザ',31,BLUE,center=True)
        note='その後、移動先の画面をブラウザがGETし直し、保存された値を表示する。' if admin else '番号は本文の1〜6に対応する。ブラウザが接続するのはNginxの入口である。'
        s.text(55,1505,note,30)
        s.save(f'ch10-fig{number:02}-{stem}')
    sequence(3,'list','DBから備品を読み、一覧を表示する')
    sequence(4,'save','アプリの管理機能で備品を追加・変更する',True)


def chapter11():
    cards(11,1,'phases','初期準備と、通常の動作を分ける',[
        ('構築用の接続',['提供済みmigrationを適用','初期データを準備','アプリ管理者を作成']),
        ('通常用権限を準備',['表・列の必要な操作','シーケンスのUSAGE','接続ロールを分ける']),
        ('通常サービスの起動',['runtime設定で起動','必要な画面操作を使う','構築用接続は後で終了'])],
        ['OSの起動のたびに、表や初期データを作り直す構成ではない。'])
    rows(11,2,'service','サービスの定義と、起動する対象',[
        (['User と WorkingDirectory'],['OSユーザー catalog','/opt/jdu-catalog/app']),
        (['EnvironmentFile'],['管理側がroot専用設定を読む','必要な値をプロセスへ渡す']),
        (['ExecStart と Nginxの転送先'],['venv内のGunicornでアプリを実行','HTTP：127.0.0.1の8000番ポート'])],
        ['ユニット読込み、アプリの起動、Nginx設定の反映は対象が異なる。'])


def chapter12():
    purple='#7354a0'
    red='#ad3842'
    s=Scene(2400,1900,'クライアントPCからAWSのIGW、踏み台・Web・DBサーバーへの経路と、SG・Nginx・OS・アプリ・DBMSのアクセス制御を境界へ向く注釈矢印で示す')
    s.text(40,20,'図12-1  どのコンポーネントで、何を制限するか',43)
    s.rect(390,145,1970,1680,'#fafbfe','#8298ad')
    s.text(425,168,'AWS',35)
    s.rect(660,225,1655,1555,'#f7f9fc','#8298ad')
    s.text(700,247,'今回のVPC（内部ネットワーク）',33)
    s.text(190,675,'インターネット側',31,center=True)
    s.rect(50,770,280,230,'#ffffff',BLUE)
    s.text(190,795,'一般利用者のPC',29,BLUE,center=True)
    s.text(190,865,'ブラウザ',30,center=True)
    s.text(190,935,'備品一覧を見る',28,center=True)
    s.rect(50,1200,280,230,'#ffffff',GREEN)
    s.text(190,1225,'アプリ管理者のPC',28,GREEN,center=True)
    s.text(190,1300,'RDPで遠隔操作',29,center=True)
    s.text(190,1370,'踏み台へ接続',28,center=True)
    s.rect(425,800,180,600,'#ffffff','#8298ad')
    for y,line in [(1005,'Internet'),(1065,'Gateway'),(1145,'AWS IGW')]:s.text(515,y,line,27,center=True)
    s.rect(1110,650,640,750,'#f6f0fc',purple)
    s.text(1430,663,'SG-Web',31,purple,center=True)
    s.rect(1140,710,580,650,'#ffffff',BLUE)
    s.text(1430,725,'EC2',29,center=True)
    s.text(1430,777,'Webサーバー',36,BLUE,center=True)
    s.rect(1170,855,230,245,'#edf5fc',BLUE)
    s.text(1285,878,'Nginx',34,BLUE,center=True)
    s.text(1285,946,'80番／8080番',27,center=True)
    s.text(1285,1018,'HTTPの受付',28,center=True)
    s.rect(1450,855,240,245,'#edf7f0',GREEN)
    s.text(1570,878,'提供アプリ',32,GREEN,center=True)
    s.text(1570,946,'Gunicornで実行',26,center=True)
    s.text(1570,1018,'認証・操作権限',27,center=True)
    s.arrow([(1400,980),(1450,980)],GREEN)
    s.text(1430,1113,'同じWeb内：TCP・8000番ポート',27,GREEN,center=True)
    s.rect(700,1040,360,360,'#f6f0fc',purple)
    s.text(880,1054,'SG-Bastion',29,purple,center=True)
    s.rect(730,1110,300,255,'#ffffff',GREEN)
    s.text(880,1127,'EC2',28,center=True)
    s.text(880,1176,'踏み台サーバー',32,GREEN,center=True)
    s.text(880,1245,'10.20.1.10',27,center=True)
    s.text(880,1315,'この中のブラウザ',28,center=True)
    s.rect(1860,800,450,430,'#f6f0fc',purple)
    s.text(2085,814,'SG-DB',30,purple,center=True)
    s.rect(1890,865,390,325,'#ffffff',AMBER)
    s.text(2085,884,'EC2',28,center=True)
    s.text(2085,932,'DBサーバー',35,AMBER,center=True)
    s.rect(1930,990,310,175,'#fff8ed',AMBER)
    s.text(2085,1015,'PostgreSQL',34,AMBER,center=True)
    s.text(2085,1110,'備品・利用者などの表',27,center=True)
    s.arrow([(330,890),(425,890)],BLUE)
    s.arrow([(605,890),(1080,890),(1080,920),(1170,920)],BLUE)
    s.text(845,800,'HTTP：TCP・80番ポート',28,BLUE,center=True)
    s.arrow([(330,1320),(425,1320)],GREEN)
    s.arrow([(605,1320),(730,1320)],GREEN)
    s.arrow([(1030,1280),(1080,1280),(1080,1050),(1170,1050)],GREEN)
    s.text(850,1460,'HTTP：TCP・8080番ポート',27,GREEN,center=True)
    s.arrow([(1690,1050),(1930,1050)],AMBER)
    s.text(1840,941,'TCP',28,AMBER,center=True)
    s.text(1840,994,'5432番ポート',25,AMBER,center=True)

    def bubble(x,y,w,h,title,lines,points=(),color=purple,size=29):
        if points:s.arrow(points,purple,True,6)
        s.rect(x,y,w,h,'#fff9e9',color,36)
        s.text(x+w/2,y+23,title,31,color,center=True)
        for i,line in enumerate(lines):s.text(x+w/2,y+88+i*56,line,size,center=True)

    bubble(1140,315,610,290,'通信：SG-Web（AWS）',[
        '80番は一般利用者向け',
        '8080番・22番は踏み台から',
        '接続元・ポートで通信を制限'],[(1430,605),(1430,650)],size=29)
    bubble(700,325,380,375,'Web側：Nginx',[
        '公開80番の入口では',
        '/admin/ を拒否',
        '入口ラベルを上書き',
        '管理側は踏み台のみ'],[(990,700),(990,750),(1190,750),(1190,855)],size=28)
    bubble(1810,315,500,355,'DBMS：PostgreSQL',[
        '接続元・DB・ロールを確認',
        'HBAと認証で接続を判定',
        '表ごとにSQL権限を設定',
        '番号の発行権限も用途別に'],[(2110,660),(2328,660),(2328,1050),(2240,1050)],size=28)
    bubble(1175,1190,510,155,'OS：catalogで実行',[
        'コードはroot管理／秘密設定は0600'],[(1670,1190),(1705,1190),(1705,1080),(1690,1080)],color=GREEN,size=26)
    bubble(1130,1520,620,235,'アプリ：ログインと操作権限',[
        '認証した管理者に閲覧・追加・変更',
        '備品削除・利用者管理は許可しない'],[(1670,1520),(1755,1520),(1755,920),(1690,920)],color=GREEN,size=29)
    bubble(1830,1400,480,330,'通信：SG-DB（AWS）',[
        '5432番ポートへの接続は',
        'Webサーバーからだけ',
        'インターネットからDBへ',
        '直接接続させない'],[(2100,1400),(2100,1230)],size=28)
    bubble(430,1520,630,235,'通信：SG-Bastion（AWS）',[
        'RDPは許可した接続元のみ',
        '踏み台サーバーのTCP・3389番ポート'],[(620,1520),(620,1430),(720,1430),(720,1400)],size=28)
    s.text(55,1845,'紫の枠：SG　　紫の破線矢印：注釈から制御する境界へ　　実線矢印：利用する通信',32)
    s.save('ch12-fig01-boundaries')

    s=Scene(2400,1340,'構築時と通常運用時は四角、移行時の対策は矢印形で示す。構築用の高い権限の悪用リスクと、ログイン無効化・認証情報消去・接続終了・一時設定削除を示す')
    s.text(40,20,'図12-2  構築用の強い権限を、通常運用へ残さない',43)
    s.rect(40,210,620,870,'#f7f9fc',BLUE)
    s.text(350,240,'構築時',43,BLUE,center=True)
    s.text(350,350,'構築用の高い権限で接続',35,center=True)
    s.text(350,440,'表の作成・変更ができる',34,center=True)
    s.text(350,515,'DB・表の所有者になる',34,center=True)
    s.rect(80,650,540,355,'#fff1f2',red,36)
    s.text(350,676,'接続できる状態を残すリスク',31,red,center=True)
    s.text(350,760,'認証情報を盗まれると、',31,center=True)
    s.text(350,828,'攻撃者にも強い操作を許す',31,center=True)
    s.text(350,905,'表の変更・削除などの被害',31,red,center=True)
    points=[(730,320),(1480,320),(1725,645),(1480,970),(730,970),(850,645)]
    s.draw.polygon(points,fill='#fff1d2',outline=AMBER,width=3)
    poly=' '.join(f'{x},{y}' for x,y in points)
    s.svg.append(f'<polygon points="{poly}" fill="#fff1d2" stroke="{AMBER}" stroke-width="3"/>')
    s.text(1200,368,'構築用の強い権限の利用を終了',32,AMBER,center=True)
    s.text(1200,485,'DBロールのログインを無効化',31,center=True)
    s.text(1200,590,'パスワードを消去',32,center=True)
    s.text(1200,675,'既存の構築用接続を終了',31,center=True)
    s.text(1200,790,'構築用の一時設定を削除',31,center=True)
    s.text(1200,878,'使える経路と認証情報を残さない',29,AMBER,center=True)
    s.rect(1770,210,590,870,'#edf7f0',GREEN)
    s.text(2065,240,'通常運用時',43,GREEN,center=True)
    s.text(2065,350,'通常運用用ロールで接続',34,center=True)
    s.text(2065,440,'備品の閲覧・追加・変更',34,center=True)
    s.text(2065,560,'必要な権限だけを利用する',32,GREEN,center=True)
    s.text(2065,730,'構築用のDBロールでは',31,center=True)
    s.text(2065,800,'新しい直接ログインをしない',30,center=True)
    s.text(2065,930,'通常の設定とデータは保持',31,GREEN,center=True)
    s.text(55,1140,'今回のDB：構築用ロールはDB・表の所有者として残し、ログインを無効化する。',34)
    s.text(55,1225,'通常運用用ロールへ所有権を移したり、DB・表を削除したりして終了する構成ではない。',32)
    s.save('ch12-fig02-retirement')


def chapter13():
    # The operational chapter uses one continuous case and comparison tables.
    # Remove the former mappings that did not show the actual processing flow.
    pass


BUILDERS={7:chapter07,8:chapter08,9:chapter09,10:chapter10,
          11:chapter11,12:chapter12,13:chapter13}
