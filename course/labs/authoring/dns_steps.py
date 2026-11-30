"""Practice 2 stage diagrams and explanations tied to the settings being edited."""
def T(ja, ru, uz):
    return dict(zip(('ja','ru','uz'), (ja,ru,uz)))

BLUE = '#306d9d'
GREEN = '#126e70'

ZONE_DECLARATION_NOTES = T(
    '`zone "lab.test"` は、このDNSサーバーが扱う名前の範囲を指定する。`type primary` は、名前とIPの登録内容をこのサーバーが保持する設定である。`file` は、その登録内容を保存するゾーンファイルのパスを指定する。`allow-transfer` と `allow-update` の `none` は、それぞれゾーン全体の転送と外部からの自動更新を許可しない設定である。',
    '`zone "lab.test"` задаёт область имён этого DNS-сервера. `type primary` означает, что сервер хранит исходные записи имён и IP. `file` указывает путь к файлу этих записей. Значение `none` у `allow-transfer` запрещает передачу всей зоны, а у `allow-update` — автоматическое обновление извне.',
    '`zone "lab.test"` ushbu DNS server boshqaradigan nomlar sohasini belgilaydi. `type primary` nom va IP yozuvlari shu serverda saqlanishini bildiradi. `file` yozuvlar saqlanadigan zona faylining yo‘lini ko‘rsatadi. `allow-transfer` va `allow-update` uchun `none` mos ravishda butun zonani uzatish va tashqaridan avtomatik yangilashga ruxsat bermaydi.')

ZONE_RECORD_NOTES = T(
    '''このファイルには、`lab.test` の管理情報と、名前に対応するIPアドレスを記載した。`guide` は `guide.lab.test`、`practice-db` は `practice-db.lab.test` として扱われる。

| 記載した項目 | 設定した内容 |
| --- | --- |
| `$TTL 300` | 回答をキャッシュして再利用できる時間を300秒にする |
| `@ IN SOA ...` | `lab.test` の管理情報。`dns.lab.test.` はDNSサーバー名、`hostmaster.lab.test.` は管理者の連絡先 `hostmaster@lab.test` を表す |
| `2026102301` | ゾーンの更新を区別するシリアル番号。レコードを変更したら、現在の値より大きい番号へ更新する |
| `@ IN NS dns.lab.test.` | このゾーンを扱うDNSサーバーを指定する |
| `dns IN A 10.20.2.10` | `dns.lab.test` をDNSサーバーの内部IPに対応させる |
| `guide IN A 10.20.1.20` | `guide.lab.test` をWebサーバーの内部IPに対応させる |
| `practice-db IN A 10.20.2.20` | `practice-db.lab.test` をDBサーバーの内部IPに対応させる |''',
    '''В файле записаны сведения о зоне `lab.test` и IP для имён. Короткие имена `guide` и `practice-db` означают `guide.lab.test` и `practice-db.lab.test`.

| Запись | Что настроено |
| --- | --- |
| `$TTL 300` | Ответ можно хранить в кэше и повторно использовать 300 секунд |
| `@ IN SOA ...` | Сведения о зоне `lab.test`: `dns.lab.test.` — имя DNS-сервера, `hostmaster.lab.test.` — адрес администратора `hostmaster@lab.test` |
| `2026102301` | Серийный номер версии зоны. После изменения записей увеличьте его относительно текущего значения |
| `@ IN NS dns.lab.test.` | DNS-сервер, обслуживающий эту зону |
| `dns IN A 10.20.2.10` | Имя `dns.lab.test` связано с внутренним IP DNS-сервера |
| `guide IN A 10.20.1.20` | Имя `guide.lab.test` связано с внутренним IP Web-сервера |
| `practice-db IN A 10.20.2.20` | Имя `practice-db.lab.test` связано с внутренним IP сервера БД |''',
    '''Faylga `lab.test` zonasining boshqaruv ma’lumotlari va nomlarga mos IP manzillar yozildi. Qisqa `guide` va `practice-db` nomlari `guide.lab.test` va `practice-db.lab.test` sifatida ishlatiladi.

| Yozuv | Kiritilgan sozlama |
| --- | --- |
| `$TTL 300` | Javobni cache da 300 soniya saqlab, qayta ishlatish mumkin |
| `@ IN SOA ...` | `lab.test` zona ma’lumotlari: `dns.lab.test.` — DNS server nomi, `hostmaster.lab.test.` — administratorning `hostmaster@lab.test` manzili |
| `2026102301` | Zona versiyasining seriya raqami. Yozuvlar o‘zgartirilganda joriy qiymatdan kattaroq raqamga yangilang |
| `@ IN NS dns.lab.test.` | Ushbu zonaga xizmat ko‘rsatadigan DNS server |
| `dns IN A 10.20.2.10` | `dns.lab.test` DNS serverning ichki IP manziliga moslanadi |
| `guide IN A 10.20.1.20` | `guide.lab.test` Web serverning ichki IP manziliga moslanadi |
| `practice-db IN A 10.20.2.20` | `practice-db.lab.test` DB serverning ichki IP manziliga moslanadi |''')

BROWSER_GUIDE = T(
    '''P0の手順で踏み台サーバーへRDP接続し、デスクトップを開く。この演習では **Firefox** を使う。

1. デスクトップ左上の **Applications** をクリックする。
2. **Internet → FireFox** を選ぶ。下の赤枠が押す場所を示している。

![踏み台でApplications、Internet、FireFoxの順に選んでFirefoxを起動する。](../../assets/shared/firefox-launch-menu.png)

Firefoxが開いたことを確認する。既定のブラウザにするか尋ねられた場合は **Not now** を選ぶ。

Firefoxで `http://10.20.1.20/practice.txt`、次に `http://guide.lab.test/practice.txt` を開く。最後に自分のPCの採点ページでP2を確認する。''',
    '''Подключитесь к бастиону по RDP как в P0 и откройте рабочий стол. В этой работе используйте **Firefox**.

1. Нажмите **Applications** в левом верхнем углу рабочего стола.
2. Выберите **Internet → FireFox**. Красные рамки показывают нужные пункты.

![Запуск Firefox на бастионе через Applications, Internet и FireFox.](../../assets/shared/firefox-launch-menu.png)

Убедитесь, что Firefox открылся. Если предлагается сделать его браузером по умолчанию, нажмите **Not now**.

В Firefox откройте `http://10.20.1.20/practice.txt`, затем `http://guide.lab.test/practice.txt`. На своём компьютере запустите проверку P2 на странице оценок.''',
    '''P0 dagidek Bastion serveriga RDP orqali ulanib, desktop ni oching. Ushbu mashqda **Firefox** ishlating.

1. Desktop ning chap yuqori burchagidagi **Applications** ni bosing.
2. **Internet → FireFox** ni tanlang. Qizil ramkalar bosiladigan joylarni ko‘rsatadi.

![Bastionda Applications, Internet va FireFox orqali Firefox ni ochish.](../../assets/shared/firefox-launch-menu.png)

Firefox ochilganini tekshiring. Uni standart brauzer qilish taklif etilsa, **Not now** ni tanlang.

Firefox da `http://10.20.1.20/practice.txt`, keyin `http://guide.lab.test/practice.txt` ni oching. O‘z kompyuteringizdagi baholash sahifasida P2 ni tekshiring.''')

P2_STEP_DIAGRAMS = {
    1: T('DNSサーバーにBINDを導入し、3つの設定ファイルを用意する。',
         'На DNS-сервере устанавливают BIND и подготавливают три файла конфигурации.',
         'DNS serverga BIND o‘rnatiladi va uchta sozlama fayli tayyorlanadi.'),
    4: T('DNSサーバー内のシェルから127.0.0.1へ問い合わせ、BINDの回答を確認する。',
         'Из оболочки DNS-сервера обращаются к 127.0.0.1 и проверяют ответ BIND.',
         'DNS server shell idan 127.0.0.1 ga so‘rov yuborilib, BIND javobi tekshiriladi.'),
    5: T('踏み台・Webサーバーのdigから内部DNSへ問い合わせ、回答を受け取る。',
         'dig на бастионе и Web-сервере отправляет запросы внутреннему DNS и получает ответы.',
         'Bastion va Web serverlaridagi dig ichki DNS ga so‘rov yuboradi va javob oladi.'),
    6: T('踏み台・WebサーバーのNetplan設定で、それぞれのUbuntu OSが使うDNSを指定する。',
         'В Netplan бастиона и Web-сервера задают DNS для соответствующей Ubuntu OS.',
         'Bastion va Web serverlarining Netplan sozlamasida har bir Ubuntu OS ishlatadigan DNS belgilanadi.'),
    7: T('踏み台のcurlとFirefoxは、それぞれDNSでIPを得てからWebサーバーへHTTPリクエストを送る。',
         'curl и Firefox на бастионе сначала получают IP через DNS, затем отправляют HTTP-запрос Web-серверу.',
         'Bastiondagi curl va Firefox avval DNS orqali IP ni oladi, keyin Web serverga HTTP so‘rov yuboradi.'),
}

P2_ROUTE_NOTE = T(
    '青はcurl、緑はFirefoxの経路である。どちらも図の1でDNSからIPを得て、2でそのIPのWebサーバーへHTTPリクエストを送る。図は踏み台側の例であり、P2.7のコマンドはWebサーバーでも実行する。',
    'Синий маршрут относится к curl, зелёный — к Firefox. На этапе 1 оба получают IP через DNS, на этапе 2 отправляют HTTP-запрос Web-серверу по этому IP. На рисунке показан бастион; команды P2.7 выполните также на Web-сервере.',
    'Ko‘k yo‘l curl ga, yashil yo‘l Firefox ga tegishli. Har ikkalasi 1-bosqichda DNS dan IP ni oladi, 2-bosqichda shu IP dagi Web serverga HTTP so‘rov yuboradi. Diagrammada Bastion tomoni ko‘rsatilgan; P2.7 buyruqlarini Web serverda ham bajaring.')


def _private_frame(s):
    s.rect(224,65,790,595,fill='#f1f7fc',stroke='#7e9cb3',width=2)
    s.text(247,77,'AWS',20)
    s.rect(386,120,603,520,stroke='#7e9cb3',width=2)
    s.text(417,135,'VPC  10.20.0.0/16',19)
    s.rect(410,172,553,456,fill='#fcf6ec',stroke='#b1956c',width=2)
    s.text(428,183,T('非公開サブネット','Приватная подсеть','Yopiq subnet')[s.lang]+'  10.20.2.0/24',19)


def _box(s,x,y,w,h,label,color=GREEN,size=16):
    s.rect(x,y,w,h,fill='white',stroke=color)
    s.text(x+w/2,y+9,label,size,center=True,color=color,max_width=w-12)


def draw_dns_step(s,step):
    from diagrams import subnet_frame
    lang=s.lang
    titles={
        1:T('DNSサーバーにBINDと設定ファイルを用意する',
            'Подготовка BIND и файлов DNS-сервера',
            'DNS serverda BIND va sozlama fayllarini tayyorlash'),
        4:T('DNSサーバー自身から回答を確かめる',
            'Проверка ответа на самом DNS-сервере',
            'DNS serverning o‘zida javobni tekshirish'),
        5:T('踏み台・WebサーバーからDNSへ問い合わせる',
            'DNS-запросы с бастиона и Web-сервера',
            'Bastion va Web serverdan DNS ga so‘rov yuborish'),
        6:T('Ubuntu OSのDNS問い合わせ先を設定する',
            'Настройка DNS для Ubuntu OS',
            'Ubuntu OS uchun DNS manzilini sozlash'),
        7:T('名前解決で得たIPを使ってWebページを開く',
            'Открытие страницы по IP, полученному от DNS',
            'DNS dan olingan IP orqali Web sahifani ochish'),
    }
    s.text(25,15,titles[step][lang],25)
    if step in (1,4):
        _private_frame(s)
        s.node('dns',428,215,True,w=525,h=230 if step==1 else 300)
        if step==1:
            s.simple(35,310,'PC',w=150)
            s.path([(185,342),(300,342),(300,360),(428,360)],'Session Manager',(296,303),color=BLUE)
            s.rect(450,310,480,113,fill='white')
            for y,name in ((321,'/etc/bind/named.conf.options'),
                           (354,'/etc/bind/named.conf.local'),
                           (387,'/etc/bind/zones/db.lab.test')):
                s.text(465,y,name,16,max_width=450)
            s.node('repo',714,501,w=239)
            s.path([(834,501),(834,445)],'BIND / HTTP / TCP 80',(690,462))
        else:
            _box(s,450,355,160,60,'Shell / dig',BLUE,18)
            _box(s,760,355,170,60,'BIND 9',GREEN,18)
            s.path([(610,378),(760,378)],'UDP + TCP 53',(685,319),color=BLUE)
            s.text(685,345,'127.0.0.1',15,center=True,color=BLUE)
            s.path([(845,415),(845,451),(530,451),(530,415)])
            s.text(690,470,'NOERROR / 10.20.1.20',17,center=True)
        return

    subnet_frame(s)
    if step==5:
        s.node('web',714,215,w=239)
        s.node('bastion',428,347,w=216)
        s.node('dns',714,501,True,w=239,h=112)
        s.text(930,224,'dig',14,center=True,color=BLUE)
        s.text(617,356,'dig',14,center=True,color=BLUE)
        s.text(834,590,'UDP + TCP 53',14,center=True)
        s.path([(814,301),(814,501)],'UDP + TCP 53',(834,390),color=BLUE)
        s.path([(854,501),(854,301)],'A / IPv4',(910,349),color=GREEN)
        s.path([(644,375),(680,375),(680,530),(714,530)],'UDP + TCP 53',(548,450),color=BLUE)
        s.path([(714,563),(700,563),(700,411),(644,411)],'A / IPv4',(735,450),color=GREEN)
    elif step==6:
        s.node('web',714,215,True,w=239,h=223)
        s.node('bastion',428,247,True,w=239,h=191)
        s.node('dns',714,501,w=239,h=112)
        _box(s,730,308,207,35,'/etc/netplan/*.yaml',BLUE,13)
        s.path([(834,343),(834,367)],color=BLUE)
        s.rect(730,367,207,61,fill='white',stroke=BLUE)
        s.text(834,378,'DNS: 10.20.2.10',14,center=True,color=BLUE)
        s.text(834,404,'use-dns: false',13,center=True,color=BLUE)
        _box(s,444,337,207,30,'/etc/netplan/*.yaml',BLUE,12)
        s.path([(547,367),(547,389)],color=BLUE)
        _box(s,444,389,207,39,'DNS: 10.20.2.10',BLUE,14)
        s.text(834,590,'UDP + TCP 53',14,center=True)
    else:
        s.node('web',714,215,w=239)
        s.node('bastion',428,247,True,w=239,h=191)
        s.node('dns',714,501,w=239,h=112)
        _box(s,444,340,207,30,'curl',BLUE,16)
        _box(s,444,390,207,30,'Firefox',GREEN,16)
        s.path([(651,355),(675,355),(675,530),(714,530)],'1 DNS / UDP + TCP 53',(530,451),color=BLUE)
        s.path([(651,405),(695,405),(695,565),(714,565)],'1 DNS / UDP + TCP 53',(833,451),color=GREEN)
        s.path([(651,350),(685,350),(685,258),(714,258)],'2 HTTP / TCP 80',(585,216),color=BLUE)
        s.path([(651,400),(705,400),(705,285),(714,285)],'2 HTTP / TCP 80',(833,317),color=GREEN)
        s.text(834,590,'guide.lab.test → 10.20.1.20',12,center=True,max_width=225)
