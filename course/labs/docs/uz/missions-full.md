# Web Infrastructure: M0-M5 mustaqil topshiriqlar

O‘qituvchi tekshiruvi uchun birinchi nashr. Talabaning qo‘llanma bo‘yicha boshidan oxirigacha o‘tishi hali tekshirilmagan.

Ruscha va o‘zbekcha matn yaponcha asl nusxa bilan bir xil qadam va shartlarga ega. Ona tili mutaxassisi tahriri hali bajarilmagan.

[日本語](../ja/missions-full.md) · [Русский](../ru/missions-full.md) · [O‘zbekcha](../uz/missions-full.md)

[Mashqlar P0–P5](practice.md) · [Topshiriqlar M0–M5](missions.md)

## Qo‘llanmadan foydalanish

P da mashq qilingan usul bilan shu muhitga topshiriq fayllari va sozlamalarini qo‘shing. Har bir M dagi qiymatlar va mos P qadamlariga qarang.

P0 → M0 → P1 → M1 → P2 → M2 → P3 → M3 → P4 → P5 → M4 → M5

P5 da mashq sozlamalarini yakunlang. Keyin M4 da ayni ilovani topshiriq bazasiga ulang.

## M0 Shaxsiy muhit va buyruqlarni bajarish joyi (4)

### Tayyor holat talablari

**Bajarish muhiti:**

- **DB server** (jdu-web-infrastructure-student-xxxxx-**db**)
- **DNS server** (jdu-web-infrastructure-student-xxxxx-**dns**)
- **Repo server** (jdu-web-infrastructure-student-xxxxx-**repo**)
- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)

EC2 ro‘yxatida serverni nomining qalin yozilgan oxirgi qismiga qarab tanlang. `xxxxx` o‘rnida o‘z Lab ID ingiz bo‘ladi.

P0 dagi ulanish tartibini qo‘llab, to‘rtta server uchun Session Manager’ni oching. EC2 ro‘yxatida kerakli serverning **Instance ID** sini, so‘ng **Connect** yonidagi strelkani va **Connect with SSM Session Manager** bandini bosing. Har bir serverga ulangach, uy katalogingizda `m0-connection.txt` faylini yarating va jadvaldagi qiymatni bitta qatorga yozing.

| Server | EC2 dagi nomining oxiri | Fayl mazmuni |
| --- | --- | --- |
| DB server | `-db` | `db` |
| DNS server | `-dns` | `dns` |
| Repo server | `-repo` | `repo` |
| Bastion server | `-bastion` | `bastion` |

Topshiriqlar sahifasida **M0** ni tanlang. Har bir to‘g‘ri fayl uchun 1 ball beriladi. Jami 4 ball.

### Ulaniladigan serverlar

![Yashil strelkalar M0 da ulaniladigan to‘rtta serverga olib boradi.](../../assets/uz/m0-ssm.png)

Yashil strelkalar M0 da ulaniladigan to‘rtta serverga olib boradi.

![EC2 dagi Instances ro‘yxati. P0 uchun nomi `-web`, M0 uchun `-db`, `-dns`, `-repo` va `-bastion` bilan tugaydigan qatorlarni navbat bilan tanlang.](../../assets/shared/ec2-session-manager-instances.png)

EC2 dagi Instances ro‘yxati. P0 uchun nomi `-web`, M0 uchun `-db`, `-dns`, `-repo` va `-bastion` bilan tugaydigan qatorlarni navbat bilan tanlang.

![EC2 tafsilot oynasi. Connect yonidagi o‘ng strelkadan Connect with SSM Session Manager ni tanlang. Rasmda Web server ko‘rsatilgan.](../../assets/shared/ec2-session-manager-connect.png)

EC2 tafsilot oynasi. Connect yonidagi o‘ng strelkadan Connect with SSM Session Manager ni tanlang. Rasmda Web server ko‘rsatilgan.

### Tekshirish va yuborish

1. P0 da ishlatgan topshiriqlar sahifasiga ta’lim muassasasining Google hisobi bilan kiring va o‘z Lab muhitingiz hamda **M0** ni tanlang.
2. Tanlangan topshiriq tekshiruvini boshlang.
3. Ishlov davom etsa natijani yangilab kuting. Nechta band bajarilganini ko‘ring. Tuzatish kerak bo‘lgan bandlarni tuzatib, yana tekshiring. Natija avtomatik saqlanadi.

## M1 HTTP orqali statik faylni qaytarish (8)

### Tayyor holat talablari

**Bajarish muhiti:**

- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)
- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)

P1 dagi Web serverda `/var/www/jdu-mission/mission.txt` ni TCP 80 orqali `/mission.txt` sifatida tarqating. P1 fayli va sozlamasini saqlang: `/practice.txt` ham ochilsin.

1. **Fayl (P1.2).** `/var/www/jdu-mission` katalogini yarating va quyidagi matnli `mission.txt` ni joylang. Egasi `root`, guruhi `www-data`, ruxsati `0640` bo‘lsin.
2. **Nginx sozlamasi (P1.3).** `/etc/nginx/sites-available/default` ichidagi 80-portni qabul qiladigan mavjud `server` ga `/mission.txt` bilan aniq mos keladigan `location` qo‘shing. Uning root qiymati `/var/www/jdu-mission` bo‘lsin. P1 blokini saqlang, sintaksisni tekshiring va sozlamani qayta yuklang.
3. **HTTP va log (P1.4-P1.6).** Web va Bastiondan `/mission.txt` ni oching: HTTP 200 va quyidagi matn qaytsin. `/practice.txt` ham ochilishini va so‘rovlar access log ga yozilishini tekshiring.

### Topshiriq diagrammasi

![Kompyuter va Bastiondan Web serverdagi mission.txt ga HTTP yo‘llari.](../../assets/uz/m1.png)

- **Tarqatiladigan fayl** `/var/www/jdu-mission/mission.txt`
- **URL yo‘li** `/mission.txt`

```text
JDU WEB-02 mission: independent HTTP delivery.
```

### Baholash mezonlari

Har bir mezon 1 ball.

| № | Shart |
| --- | --- |
| 1 | Nginx ishlaydi (active). |
| 2 | nginx -t muvaffaqiyatli; /mission.txt location ichida root /var/www/jdu-mission. M1 da P1 sozlamasi ham saqlangan. |
| 3 | 80 port private IP/barcha interface da tinglaydi, faqat loopback emas. |
| 4 | /var/www/jdu-mission/mission.txt: oddiy fayl, belgilangan matn, egasi root, guruhi www-data, ruxsati 0640. |
| 5 | Web serverning o‘zi HTTP 200 va belgilangan matnni oladi. |
| 6 | Bastion private IP orqali HTTP 200 va aniq matn oladi. |
| 7 | CloudShell public IP orqali HTTP 200 va aniq matn oladi. |
| 8 | Access log aynan shu tekshiruv nonce li so‘rovni saqlaydi. |

### Tekshirish va yuborish

1. Baholash sahifasini oching va **M1** ni tanlang.
2. Tanlangan topshiriq tekshiruvini boshlang.
3. Tekshiruv tugagach, bajarilgan mezonlar soni va har bir natija chiqadi. «Tuzating» deb belgilangan sozlamani to‘g‘rilab, yana tekshiring. «Tekshirilmagan» band natijasi aniqlanmagan. Ballarni topshiriqlar ro‘yxatidan ko‘ring.

## M2 Ichki DNS va odatiy nom yechimi (13)

### Tayyor holat talablari

**Bajarish muhiti:**

- **DNS server** (jdu-web-infrastructure-student-xxxxx-**dns**)
- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Boshlashdan oldin baholash sahifasida [M1](m1.md) uchun to‘liq ball olinganini tekshiring.

P2 da sozlangan ichki DNS da jadvaldagi oltita nom ro‘yxatdan o‘tgan bo‘lsin. Bastion serveridan `http://web.lab.test/mission.txt` ochilsin.

1. **DNS server (P2.2-P2.4).** Mavjud `lab.test` zonasiga A yozuvlarini qo‘shing. Zona seriya raqamini oshiring, sintaksisni tekshiring va sozlamani qayta yuklang. P2 nomlarini saqlash mumkin.
2. **Bastion va Web serverlari (P2.5-P2.8).** Ichki DNS ga to‘g‘ridan to‘g‘ri so‘rovni va OS ning odatiy nom yechimini tekshiring. Bastionda `web.lab.test` orqali M1 matnini oching. Web serverda `db.lab.test` manzili `10.20.2.20` bo‘lishini tekshiring.

Jadvaldagi IP lar nom orqali ulaniladigan serverlarning ichki IP manzillaridir. Barcha so‘rovlar uchun DNS manzili `10.20.2.10` bo‘lib qoladi: masalan, DB nomini `dig @10.20.2.10 db.lab.test A` bilan tekshiring. `admin.lab.test` va `web.lab.test` bir Web serverni ko‘rsatadi. P2 da yaratilgan `dns.lab.test` yozuvini takroran qo‘shmang; qiymati `10.20.2.10` ekanini tekshiring.

### Topshiriq diagrammasi

![So‘rov manbalari - ochiq subnetdagi Bastion 10.20.1.10 va Web server 10.20.1.20. Yopiq subnetdagi DNS server 10.20.2.10 UDP va TCP 53-portda tinglaydi; tashqi nomlar forwarders dagi AWS DNS 10.20.0.2 ga yuboriladi.](../../assets/uz/m2.png)

| DNS name | Ulaniladigan server | A / IPv4 |
| --- | --- | --- |
| admin.lab.test | Web server | 10.20.1.20 |
| bastion.lab.test | Bastion server | 10.20.1.10 |
| db.lab.test | DB server | 10.20.2.20 |
| dns.lab.test | DNS server | 10.20.2.10 |
| repo.lab.test | Repo server | 10.20.2.30 |
| web.lab.test | Web server | 10.20.1.20 |

### Baholash mezonlari

Har bir mezon 1 ball.

| № | Shart |
| --- | --- |
| 1 | DNS serverda BIND ishlab turibdi. |
| 2 | BIND sozlamasi va lab.test zona fayli sintaksis tekshiruvidan o‘tadi. |
| 3 | Ichki DNS o‘zi boshqaradigan lab.test zonasi uchun javob beradi; SOA va NS dagi DNS server nomi dns.lab.test. |
| 4 | M2 da berilgan oltita nom vazifa jadvalidagi ichki IP manzillarni qaytaradi. |
| 5 | Bastion va Web serverlarining har biridan ichki DNS (10.20.2.10) ning UDP 53 portiga M2 dagi oltita nom so‘ralganda, barchasi belgilangan ichki IP ni qaytaradi. |
| 6 | Bastion va Web serverlarining har biridan ichki DNS (10.20.2.10) ning TCP 53 portiga M2 dagi oltita nom so‘ralganda, barchasi belgilangan ichki IP ni qaytaradi. |
| 7 | Bastion va Web serverlarining OS i faqat ichki DNS (10.20.2.10) dan foydalanadi; vazifadagi nomlar hosts fayli yoki brauzerning alohida DNS i orqali almashtirilmagan. |
| 8 | Bastion serveridan http://web.lab.test/mission.txt ochilganda HTTP 200 va M1 da yozilgan matn qaytadi. |
| 9 | Web serverda OS orqali nom yechilganda db.lab.test uchun 10.20.2.20 chiqadi. |
| 10 | Ichki DNS tashqi nomlarni faqat AWS DNS (10.20.0.2) ga uzatadi va aws.amazon.com ning IP manzilini qaytaradi. |
| 11 | Ichki DNS lab.test dagi ro‘yxatdan o‘tmagan nomga NXDOMAIN («bunday nom mavjud emas») qaytaradi. |
| 12 | BIND so‘rovlarni, tashqi nomlarni qidirishni va cache dan foydalanishni faqat DNS serverning o‘zi, Bastion va Web serverlariga ruxsat beradi. |
| 13 | Bastion va Web serverlarining har birida oddiy nom yechish ishlaydi, lab.test zonasini to‘liq uzatish (AXFR) esa DNS server tomonidan rad etiladi. |

### Tekshirish va yuborish

1. Baholash sahifasini oching va **M2** ni tanlang.
2. Tanlangan topshiriq tekshiruvini boshlang.
3. Tekshiruv tugagach, bajarilgan mezonlar soni va har bir natija chiqadi. «Tuzating» deb belgilangan sozlamani to‘g‘rilab, yana tekshiring. «Tekshirilmagan» band natijasi aniqlanmagan. Ballarni topshiriqlar ro‘yxatidan ko‘ring.

## M3 PostgreSQL ga autentifikatsiya bilan ulanish (9)

### Tayyor holat talablari

**Bajarish muhiti:**

- **DB server** (jdu-web-infrastructure-student-xxxxx-**db**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Boshlashdan oldin baholash sahifasida [M2](m2.md) uchun to‘liq ball olinganini tekshiring.

1. **Rollar va DB ni yarating, sxema egasini belgilang (DB server)** P3.5 dagi misol asosida `psql` da `catalog_setup` va `catalog_app` rollarini yarating. `jdu_catalog` DB sini yaratib, egasi sifatida `catalog_setup` ni belgilang. Topshiriq DB siga o‘ting va `ALTER SCHEMA` ni kiritib, `public` sxemasining egasini ham `catalog_setup` ga o‘zgartiring. Egasini `\dn public` bilan tekshiring.
2. **Ilovaga `public` sxemasidan foydalanish huquqini bering (DB server)** `\q` buyrug‘i bilan terminalga qayting. P3.5 dagi 9- va 10-qadamlarni topshiriq DB si uchun bajaring. `profile_sql.py` uchun `--profile mission`, `|` belgisidan keyingi `psql` uchun esa `-d jdu_catalog` ni ko‘rsating. `02_prepare_schema.sql` ni qo‘llang. Shunda `catalog_app` roli `public` sxemasidan foydalanish huquqini (`USAGE`) oladi. Natijaning oxirgi ikki qatorida `ALTER ROLE` chiqishini tekshiring.
3. **Parollar va ulanish qoidalarini sozlang (DB server)** P3.6 dagidek ikkala rolga parol belgilang. P3.3 dagi `pg_hba.conf` ni oching, mashq qoidalarini saqlang va Web serverdan (`10.20.1.20/32`) topshiriq DB siga jadvaldagi ikkita rol bilan SCRAM orqali ulanish uchun ikkita qoida qo‘shing. Ularni oxirgi `reject` qatorlaridan yuqoriga joylang. Sozlamani qo‘llash uchun PostgreSQL ni P3.4 dagidek qayta ishga tushiring.
4. **Ulanishni tekshiring (Web server)** P3.7 dagidek `catalog_app` roli bilan `db.lab.test` ga ulaning. `SELECT` natijasida `jdu_catalog`, `catalog_app` va `1` chiqishini tekshiring.
5. **Baholash uchun parolni saqlang (Web server)** P3.8 dagi saqlash buyrug‘ida `--profile mission` ni ko‘rsating. 4-qadamda ishlatgan `catalog_app` parolini ikki marta kiriting. Saqlash tugagani haqida xabar chiqqach, baholashni boshlang.

Ilova jadvallari M4 da yaratiladi.

### Topshiriq diagrammasi

![Ochiq subnetdagi Web server yopiq subnetdagi DNS orqali DB server nomini aniqlaydi va yopiq subnetdagi DB ga ulanadi.](../../assets/uz/m3.png)

| Sozlama | Qiymat |
| --- | --- |
| Baza nomi | `jdu_catalog` |
| Sozlash roli | `catalog_setup` |
| Oddiy ish rejimi roli | `catalog_app` |

![M3 dan keyin: topshiriq DB si uchun ikkita ruxsat qatori mashq qoidalaridan keyin, reject qatorlaridan oldin turadi.](../../assets/shared/postgresql-hba-after.png)

M3 dan keyin: topshiriq DB si uchun ikkita ruxsat qatori mashq qoidalaridan keyin, reject qatorlaridan oldin turadi.

### Baholash mezonlari

Har bir mezon 1 ball.

| № | Shart |
| --- | --- |
| 1 | PostgreSQL 16/main ishlaydi (active). |
| 2 | 16/main sozlamasi, standart data directory va OS postgres socket/peer to‘g‘ri. |
| 3 | PostgreSQL 10.20.2.20:5432 da tinglaydi. |
| 4 | jdu_catalog DB si va public sxemasining egasi catalog_setup. catalog_app roliga public sxemasi uchun USAGE huquqi bevosita berilgan. |
| 5 | catalog_app DB roli bilan kirish mumkin. catalog_setup va catalog_app da administrator huquqi va boshqa rollar orqali huquq oshirish imkoniyati yo‘q. |
| 6 | pg_hba.conf Web serverdan (10.20.1.20) jdu_catalog bazasiga catalog_setup va catalog_app rollari bilan scram-sha-256 orqali ulanishga ruxsat beradi. |
| 7 | Web serverdan db.lab.test ga catalog_app DB roli bilan ulanish mumkin; SELECT natijasida jdu_catalog bazasi, catalog_app roli va 1 qiymati qaytadi. |
| 8 | Web serverdan jdu_catalog bazasiga catalog_app rolining to‘g‘ri paroli bilan ulanish ishlaydi, noto‘g‘ri parol bilan ulanish rad etiladi. |
| 9 | Web serverdan postgres DB roli, postgres boshqaruv bazasi va boshqa jdu_catalog_practice bazasiga ulanish rad etiladi. |

### Tekshirish va yuborish

1. Baholash sahifasini oching va **M3** ni tanlang.
2. Tanlangan topshiriq tekshiruvini boshlang.
3. Tekshiruv tugagach, bajarilgan mezonlar soni va har bir natija chiqadi. «Tuzating» deb belgilangan sozlamani to‘g‘rilab, yana tekshiring. «Tekshirilmagan» band natijasi aniqlanmagan. Ballarni topshiriqlar ro‘yxatidan ko‘ring.

## M4 Berilgan app ni Web va DB bilan bog‘lash (13)

### Tayyor holat talablari

**Bajarish muhiti:**

- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)
- **DB server** (jdu-web-infrastructure-student-xxxxx-**db**)
- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)

Boshlashdan oldin baholash sahifasida [M2](m2.md), [M3](m3.md) uchun to‘liq ball olinganini tekshiring.

P4 dagi jihozlar ilovasini M3 da tayyorlangan topshiriq bazasiga ulang. Profilni almashtirishdan oldin P5 da mashq sozlamasini yakunlang. P4 da `--profile practice` ko‘rsatilgan amallarda endi `--profile mission` ni ishlating. `--phase` ulanish sozlamasining vazifasini tanlaydi. Dastlabki sozlash uchun `setup`, odatiy ish uchun `runtime` ni ishlating.

1. **Web server (P5.3, P4.4-P4.5).** Ilovani to‘xtating. `configuration.py` dasturining `create-runtime`, `activate` va `create-setup` amallarida `--profile mission` ni ko‘rsating. Odatiy ish uchun M3 da belgilangan `catalog_app` parolidan, dastlabki sozlash uchun `catalog_setup` parolidan foydalaning. `manage_secure.py` dasturi `--phase setup` bilan yaratilgan vaqtinchalik sozlamani o‘qiydi. Shu dastur yordamida topshiriq DB sida jadvallar, boshlang‘ich ma’lumotlar va `lab_admin` administratorini yarating. Kamida to‘rt belgili administrator parolini ikki marta bir xil kiriting. Bu Labning DB paroli bilan bir xil bo‘lishi mumkin.
2. **DB va Web serverlari (P4.6-P4.8).** DB serverda `03_runtime_grants.sql` ni ko‘rish va qo‘llash uchun `profile_sql.py` da `--profile mission` ni, SQLni qo‘llaydigan `psql` da esa `-d jdu_catalog` ni ko‘rsating. Web serverga qayting, `manage_secure.py` orqali `collectstatic` amalini `--phase runtime` bilan bajaring va ilovani ishga tushiring. Ochiq sahifa, boshqaruv sahifasi, `/practice.txt` va `/mission.txt` ni tekshiring.
3. **Bastion serveri (P4.9).** `http://admin.lab.test:8080/admin/` manziliga `lab_admin` bilan kiring va jadvaldagi ikki yozuvni kiriting. Ochiq sahifada e’lon qilingan yozuvni tekshiring.

| Kod | Nomi | Soni | Saqlash joyi | Ochiq |
| --- | --- | --- | --- | --- |
| `M5-PUBLIC-001` | Mission monitor | 6 | Lab cabinet C | Ha |
| `M5-PRIVATE-001` | Mission router | 1 | Lab cabinet D | Yo‘q |

### Topshiriq diagrammasi

![Foydalanuvchi ochiq subnetdagi Web serverga, administrator esa shu subnetdagi Bastion orqali ulanadi. Web server yopiq subnetdagi DB ga ulanadi.](../../assets/uz/m4.png)

### Baholash mezonlari

Har bir mezon 1 ball.

| № | Shart |
| --- | --- |
| 1 | Kod va bog‘liqliklar berilgan aniq versiyaga mos. |
| 2 | jdu-catalog active va enabled, catalog nomidan ishlaydi. |
| 3 | Gunicorn faqat 127.0.0.1:8000 da tinglaydi. |
| 4 | Faol process kerakli profile DB va runtime role dan foydalanadi. |
| 5 | Belgilangan migrations, 11 jadval va zarur sequence tanlangan DB da mavjud. |
| 6 | Ikkala majburiy yozuv profile qiymatlariga mos; boshqa to‘g‘ri yozuvlar mumkin. |
| 7 | Odatiy ochiq URL ishlayotgan DB dan to‘g‘ri yozuvlarni oladi. |
| 8 | Bastiondan odatiy DNS orqali admin.lab.test:8080/admin/ haqiqiy login shakli ochiladi. |
| 9 | Static resurslar belgilangan yo‘l orqali ochiladi. |
| 10 | Funksional rejim haqiqiy password/CSRF/cookie login dan o‘tadi, autentifikatsiya chetlab o‘tilmaydi. |
| 11 | Shu tekshiruvda admin HTTP orqali bitta CK yozuv yaratilib, DB va ochiq sahifa qiymatlari mos keladi. |
| 12 | Aynan shu CK yozuv miqdori o‘zgartiriladi; DB va ochiq sahifa o‘zgarishni tasdiqlaydi. |
| 13 | POST logout session ni tugatadi: eski cookie bilan yana login talab etiladi. |

### Tekshirish va yuborish

1. Baholash sahifasini oching va **M4** ni tanlang.
2. Funksiya/huquq tekshiruvini tanlang, lab_admin mavjud parolini app administratorining yashirin maydoniga kiritib, shu parol bilan tekshiring. Bu RDP paroli emas. Faqat sozlama tekshiruvi funksiyalarni tasdiqlamaydi.
3. Tekshiruv tugagach, bajarilgan mezonlar soni va har bir natija chiqadi. «Tuzating» deb belgilangan sozlamani to‘g‘rilab, yana tekshiring. «Tekshirilmagan» band natijasi aniqlanmagan. Ballarni topshiriqlar ro‘yxatidan ko‘ring.

## M5 Eng kam huquq va ochiq kirish chegarasi (16)

### Tayyor holat talablari

**Bajarish muhiti:**

- **DB server** (jdu-web-infrastructure-student-xxxxx-**db**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)
- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)

Boshlashdan oldin baholash sahifasida [M4](m4.md) uchun to‘liq ball olinganini tekshiring.

M4 ilovasini P5 dagi usul bilan oddiy ish rejimiga o‘tkazing. Faqat sozlashda kerak bo‘lgan kirishni yoping, ilova va administrator uchun zarur huquqlarni qoldiring.

1. **DB server (P5.1-P5.2).** `catalog_app` huquqlarini tekshiring. Sozlash roli `catalog_setup` uchun kirishni yoping, parolini olib tashlang va qolgan ulanishlarini yakunlang.
2. **Web server (P5.3-P5.4).** Vaqtinchalik sozlamalarni (`/etc/jdu-catalog/setup.env` va `/etc/jdu-catalog/profiles/mission.setup.env`) olib tashlang va ilovani oddiy ish uchun `mission` profili bilan ishga tushiring. Xizmat foydalanuvchisi kodni o‘zgartira olmasin. Maxfiy sozlamalar `root:root` ga tegishli bo‘lsin va `0600` ruxsatiga ega bo‘lsin.
3. **Ochiq va boshqaruv sahifalari (P5.4 va P5.8).** 80-portda M4 dagi faqat ochiq yozuv ko‘rinsin. Bastion orqali 8080-portdagi boshqaruv sahifasini oching. `lab_admin` jihozlarni ko‘rishi, qo‘shishi, o‘zgartirishi va o‘chirishi mumkinligini tekshiring.

#### Bastiondan DB ga keraksiz ulanishni yoping

P5.5 dagi usulni qo‘llang va o‘z AWS konsolingizda `JDU-M5-exercise` nomli ikkita qoidani toping. **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**) Session Manager terminalida DB ning TCP 5432 portiga ulanishni tekshiring. Tegishli kirish va chiqish qoidalarini o‘chiring. Yangi ulanish o‘tmasligini va Web server DB orqali jihozlar ro‘yxatini avvalgidek ko‘rsatishini tekshiring. P5 da yopilgan ulanish ham yopiq qolsin.

Baholashda vaqtinchalik qoidalar o‘chirilgani va normal ulanishlar uchun kerakli qoidalar saqlangani ham tekshiriladi.

### Topshiriq diagrammasi

![Web va Bastion ochiq subnetda, DB yopiq subnetda joylashgan. Tashqaridan boshqaruv sahifasiga kirish rad etiladi; DB ni sozlash roli NOLOGIN qilinadi.](../../assets/uz/m5.png)

### Baholash mezonlari

Har bir mezon 1 ball.

| № | Shart |
| --- | --- |
| 1 | Ochiq 80 soxta Host/header bilan ham admin ni ochmaydi; private yo‘l esa ishlaydi. |
| 2 | Maxfiy fayllar oddiy root:root 0600, link va qiymat ochilishi yo‘q. |
| 3 | Login/sudo siz catalog kod, venv va ularning boshqaruv kataloglarini o‘zgartira olmaydi. |
| 4 | Tekshiriladigan env/maxfiy path lar HTTP yoki static orqali ochilmaydi. |
| 5 | Setup role NOLOGIN/password NULL, session lari yopilgan, vaqtinchalik setup.env lar o‘chirilgan. |
| 6 | catalog_item: SELECT, INSERT, UPDATE va DELETE. Jadvalni butunlay tozalash va huquq uzatishga ruxsat yo‘q. |
| 7 | auth_user: SELECT va faqat last_login/password UPDATE; user yaratish/o‘chirish yo‘q. |
| 8 | Guruh, permission, bog‘lanish va content type jadvallari faqat SELECT uchun. |
| 9 | django_session: faqat kerakli SELECT/INSERT/UPDATE/DELETE; ortiqcha huquq yo‘q. |
| 10 | django_admin_log: faqat SELECT/INSERT. |
| 11 | Runtime da django_migrations huquqi, schema CREATE, obyekt egaligi va belgilanmagan qo‘shimcha huquq yo‘q. |
| 12 | USAGE faqat jihoz va admin-log sequence lariga; ortiqcha SELECT/UPDATE/GRANT yo‘q. |
| 13 | Faol ilova administratori jihozlarni ko‘rishi, qo‘shishi, o‘zgartirishi va o‘chirishi mumkin. Foydalanuvchilarni boshqarish huquqi yo‘q. |
| 14 | Nazorat login o‘tgan holda anonim add/change DB ni o‘zgartirmay rad etiladi; faqat CSRF-403 yetmaydi. |
| 15 | Bitta noto‘g‘ri app paroli rad etiladi, ayni paytda to‘g‘ri login ishlaydi. |
| 16 | DB ishlagan holda topilgan barcha yopiq kodlar ochiq sahifada ko‘rinmaydi. |

### Tekshirish va yuborish

1. Baholash sahifasini oching va **M5** ni tanlang.
2. Funksiya/huquq tekshiruvini tanlang, lab_admin mavjud parolini app administratorining yashirin maydoniga kiritib, shu parol bilan tekshiring. Bu RDP paroli emas. Faqat sozlama tekshiruvi funksiyalarni tasdiqlamaydi.
3. Tekshiruv tugagach, bajarilgan mezonlar soni va har bir natija chiqadi. «Tuzating» deb belgilangan sozlamani to‘g‘rilab, yana tekshiring. «Tekshirilmagan» band natijasi aniqlanmagan. Ballarni topshiriqlar ro‘yxatidan ko‘ring.
