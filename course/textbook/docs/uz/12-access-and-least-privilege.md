# 12-bob. Ochiq kirish doirasi va eng kam huquq

## Bu bobda nimalarni o‘rganamiz

Jihozlar ilovasida oddiy foydalanuvchi ro‘yxatni ko‘radi. Administrator alohida boshqaruv sahifasida jihozlarni ko‘radi, qo‘shadi, o‘zgartiradi va o‘chiradi. Buning uchun tarmoq ruxsatlari, ilovani ishga tushiradigan OS foydalanuvchisi, DB amallari va boshqaruv sahifasi huquqlari o‘z joylarida sozlanadi.

Huquq yetishmasa, kerakli funksiya ishlamaydi. Ortiqcha huquqlar esa nosozlik yoki zararli amal oqibatini kengaytiradi. Bu bobda nimaga qayerda ruxsat berish ko‘rsatiladi.

## 12.1 Kirishni boshqarish joylari

Foydalanuvchi kompyuteridan DB dagi jihoz yozuvigacha bir nechta server va dastur ishlaydi. **Ko‘p qatlamli himoya** (defense in depth) tarmoq, OS, ilova va boshqa qatlamlarda alohida nazorat o‘rnatishni anglatadi. So‘rov bir nazoratdan o‘tsa, keyingi qatlam amalni cheklashi mumkin. Har bir qatlamda faqat kerakli ulanish va amallarga ruxsat berish — **least privilege** prinsipi va xavfsizlikning asosidir.

| Joy | Nimani belgilaydi |
| --- | --- |
| AWS tarmog‘i (12.3) | Qaysi manba qaysi EC2 portiga ulana olishi |
| Nginx (12.4) | Qaysi kirish va URL ni qabul qilish, qaysi so‘rovni ilovaga uzatish |
| OS (12.5) | Qaysi OS foydalanuvchisi jarayonni ishga tushirishi va fayllarni o‘qib yozishi |
| DBMS (PostgreSQL) (12.6) | Ulanishni autentifikatsiya qilish, DB rollari bo‘yicha jadval amallariga ruxsat berish |
| Jihozlar ilovasi (12.7) | Kim kirishi, jihozlarni ko‘rishi, qo‘shishi, o‘zgartirishi va o‘chirishi |

![PC, AWS gateway va VPC, bastion, Web va DB serverlari hamda kirish nazorati chegaralari.](../../assets/figures/ch12-fig01-boundaries-uz.svg)

**12-1-rasm. Trafik yo‘llari va nazorat joylari.** Binafsha ramkalar EC2 ga biriktirilgan SG lar. Binafsha punktir strelkalar izohdan SG, Nginx, OS, ilova yoki DBMS dagi tegishli chegaraga yo‘naladi. Ko‘k, yashil va jigarrang uzluksiz strelkalar haqiqiy trafikni bildiradi.

SG EC2 ga keladigan va undan chiqadigan trafikni boshqaradi. Masalan, Web serverning 8080-portiga faqat bastiondan, DB serverning 5432-portiga faqat Web serverdan ruxsat beriladi. [AWS Security Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

Trafik yetib kelgach Nginx kirish va URL ni, ilova foydalanuvchi va amal huquqini, PostgreSQL esa SQL shu DB roliga ruxsat etilganini tekshiradi. Ilova administratori avtomatik ravishda OS yoki DBMS administratori bo‘lmaydi.

## 12.2 Huquqlarni rejalash

Avval kim, nima uchun va qaysi amalni bajarishini belgilang. Oddiy foydalanuvchi ochiq ro‘yxatni ko‘radi. Administrator jihozlarni ko‘radi, qo‘shadi, o‘zgartiradi va o‘chiradi. Boshqa foydalanuvchilarning ruxsatlari alohida boshqariladi.

Ro‘yxat uchun SELECT, qo‘shish uchun INSERT, miqdor yoki joyni o‘zgartirish uchun UPDATE, yozuvni o‘chirish uchun DELETE kerak. Faqat o‘qish huquqi ro‘yxatni chiqaradi, lekin qo‘shish va o‘zgartirish ishlamaydi.

Miqdorni yangilaydigan jarayonga butun jadvalni o‘chirish huquqi kerak emas. Ortiqcha huquqlar nosozlik yoki hujum vaqtida zarar doirasini oshiradi.

Kerakli funksiyalar ishlashi uchun yetarli eng kam huquq berish **eng kam huquq tamoyili** deyiladi. Amal va undan ko‘zlangan maqsadni birga ko‘rib chiqing.

## 12.3 Tarmoqda faqat kerakli ulanishlarga ruxsat berish

AWS da Subnet route’i trafik qayergacha yetib borishini belgilaydi. **Security Group (SG)** esa har bir EC2 qaysi trafikni qabul qilishi va yuborishini belgilaydi. DB server Private Subnet’da turadi. Hatto bir VPC ichida ham PostgreSQL ga faqat Web server ulana oladi.

### 1. SG da manba, nishon va portni cheklash

SG qoidalarida protokol (TCP yoki UDP), port hamda manba yoki nishon ko‘rsatiladi. Tashqi RDP uchun ruxsat berilgan IP diapazoni (CIDR), VPC ichidagi aloqa uchun esa boshqa serverning SG si ko‘rsatilishi mumkin. DB serverga TCP 5432 kirishi faqat SG-Web orqali, Web serverdan shu portga chiqish esa faqat SG-DB tomon ruxsat etilgan. SG ulanish holatini kuzatadi va ruxsat etilgan so‘rov javobini qaytaradi.

| Maqsad | Manba → nishon | Ruxsat berilgan aloqa |
| --- | --- | --- |
| Ochiq sahifani ko‘rish | Internet → Web server | HTTP, TCP 80, tashqi IPv4 lar (`0.0.0.0/0`) |
| Bastionga masofadan kirish | Ruxsat berilgan tarmoq → Bastion | RDP, TCP 3389, faqat belgilangan manba CIDR lari |
| Serverlarni ichkaridan boshqarish | Bastion → Web, DNS, DB, paket serveri | SSH, TCP 22, nishon SG-Bastion dan qabul qiladi |
| Boshqaruv sahifasidan foydalanish | Bastion → Web server | HTTP, TCP 8080, Web server SG-Bastion dan qabul qiladi |
| Ichki nomni yechish | Bastion va Web → DNS server | DNS, UDP/TCP 53 |
| PostgreSQL ga ulanish | Web server → DB server | TCP 5432, DB server SG-Web dan qabul qiladi |
| Dars fayllarini olish | Bastion, Web, DNS va DB → paket serveri | HTTP, TCP 80, VPC ichidagi aloqa |
| Session Manager | Barcha beshta EC2 dagi SSM Agent → VPC ichidagi SSM endpoint’lari | HTTPS, TCP 443, ulanishni EC2 boshlaydi |
| Belgilangan baholash tizimiga ulanish | Bastion → belgilangan tashqi IPv4 | HTTPS, TCP 443, bitta nishon manzili (`/32`) |

![TCP 5432 uchun Web serverning chiqish qoidasi va DB serverning kirish qoidasi birga ishlaydi. Boshqa manbalar DB dagi shu portga ulana olmaydi.](../../assets/figures/ch12-fig02-security-groups-uz.svg)

**12-2-rasm.** Web va DB Security Group qoidalari PostgreSQL ga TCP 5432 orqali ulanishni cheklaydi. Bastiondan DB ga SSH ruxsati faqat TCP 22 uchun.

### 2. Public va Private Subnet marshrutlarini ajratish

| Joylashuv | EC2 serverlar | Route va manzillar |
| --- | --- | --- |
| Public Subnet `10.20.1.0/24` | Bastion va Web | Internet Gateway ga default route bor va ikkala serverda ommaviy IPv4 mavjud. Kirish portlarini SG cheklaydi |
| Private Subnet `10.20.2.0/24` | DNS, DB va paket serveri | Ommaviy IPv4 hamda Internet Gateway ga bevosita route yo‘q. Kerakli aloqa VPC ichida ishlaydi |

![Tashqi trafik Internet Gateway orqali Public Subnet ga kiradi. DNS, DB va paket serveri Private Subnet da joylashgan.](../../assets/figures/ch12-fig03-subnet-routes-uz.svg)

**12-3-rasm.** Tashqi HTTP 80 va RDP 3389 Public Subnet tomon boradi. DNS, DB va paket serveriga VPC ichida murojaat qilinadi.

P4.10 da o‘z kompyuteringizdan Web serverning ommaviy IPv4 manziliga HTTP 80 orqali ulanasiz. Shu Web serverdagi 8080-port boshqaruv sahifasiga Bastiondan kirasiz. DB ga Internet orqali bevosita route yo‘q va hatto VPC ichida ham uning 5432-portiga faqat Web server ulana oladi. Kirish mumkinligini bilish uchun **route va SG ni birga** tekshiring. Private Subnet dagi terminalga Session Manager orqali VPC endpoint’idan yoki Bastion orqali ichki SSH’dan ulanish mumkin. [AWS Subnet](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html) · [AWS Security Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

## 12.4 Nginx kirishlari va Gunicorn ga uzatiladigan header

Web serverda Nginx ommaviy va boshqaruv HTTP so‘rovlarini turli kirishlarda qabul qiladi. Ommaviy TCP 80 orqali `/admin/` so‘ralsa, Nginx HTTP 404 qaytaradi. Boshqaruv kirishi ichki IPv4 `10.20.1.20:8080` da tinglaydi va Bastionning ichki IPv4 manzili `10.20.1.10` dan ulanishga ruxsat beradi.

![Nginx 80 va 8080 portlarini ajratadi, X-JDU-Entry ni qo‘yadi va so‘rovni shu serverdagi Gunicorn ga uzatadi.](../../assets/figures/ch12-fig04-nginx-entry-uz.svg)

**12-4-rasm.** Nginx so‘rovni uzatishda kirish qiymatini belgilaydi. Gunicorn shu Web serverdagi `127.0.0.1:8000` da tinglaydi.

| Nginx kirishi | Uzatishdagi header | Asosiy so‘rovlar |
| --- | --- | --- |
| Ommaviy TCP 80 | `X-JDU-Entry: public` | Ochiq jihozlar ro‘yxati. `/admin/` uchun 404 |
| Boshqaruv TCP 8080 | `X-JDU-Entry: admin` | Bastiondan `/admin/` ga so‘rov |

HTTP **header** so‘rovga oid qo‘shimcha ma’lumotni uzatadi. `X-JDU-Entry` so‘rov qaysi kirishdan o‘tganini ko‘rsatadi. Nginx qiymatni `proxy_set_header` orqali belgilaydi. Mijoz shu nomdagi header yuborgan bo‘lsa ham, ilovaga Nginx belgilagan qiymat keladi. Jihoz nomi va miqdor kabi forma maydonlari o‘zgarishsiz uzatiladi.

Gunicorn faqat loopback manzilida tinglaydi. Tashqi HTTP so‘rovlarini Nginx qabul qiladi. Django boshqaruv URL iga kelgan so‘rovning `127.0.0.1` dan uzatilgani va `X-JDU-Entry: admin` qiymatiga egaligini tekshiradi. Administrator kimligi va qaysi amallarga ruxsat borligi 12.7 da tushuntiriladi. [Nginx proxy_set_header](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header)

## 12.5 Web serverdagi OS user va fayl huquqlari

Misol sifatida bitta Web serverni olamiz. Odam ish bajaradigan hisoblar Nginx va jihozlar ilovasini ishlatadigan servis hisoblaridan ajratiladi. Ilova doimiy ishlashi uchun odamning administrator huquqlari kerak emas.

| OS user | Turi | Lab dagi vazifasi |
| --- | --- | --- |
| `ssm-user` | Odam foydalanadigan hisob | Session Manager terminalida ishlaydi, kerak bo‘lsa `sudo` ishlatadi |
| `ubuntu` | Odam foydalanadigan hisob | Bastiondan ichki SSH orqali kirishda ishlatiladi |
| `root` | OS boshqaruv hisobi | `sudo` orqali o‘zgarish, kod va sozlamalar egaligi, systemd boshqaruv amallari |
| `www-data` | Nginx servis user’i | Nginx worker jarayoni HTTP bilan ishlaydi va CSS kabi tarqatiladigan fayllarni o‘qiydi |
| `catalog` | Ilova servis user’i | Gunicorn orqali Django ni ishlatadi. `/usr/sbin/nologin` interaktiv loginni yopadi |

| Web serverdagi joy | Egasi va mode | Sozlama nimaga ruxsat beradi |
| --- | --- | --- |
| `/opt/jdu-catalog/app` | `root:root`, katalog `0755` | `catalog` katalogni o‘qiydi va ichiga kira oladi, lekin yoza olmaydi. Kod va `venv` ni `root` boshqaradi |
| `/var/lib/jdu-catalog/static` | `catalog:catalog`, katalog `0755` | Tayyorlashda `catalog` CSS va boshqa statik fayllarni yig‘adi. Nginx worker o‘qish mumkin bo‘lgan fayllarni tarqatadi |
| `/etc/jdu-catalog/app.env` | `root:root`, fayl `0600` | Faqat egasi faylni o‘qiydi va yozadi. systemd faylni o‘qib, qiymatlarni ilova ishga tushganda uzatadi |
| Nginx sayt sozlamasi va `jdu-catalog.service` | `root:root`, fayllar `0644` | User’lar o‘qiy oladi, faqat egasi o‘zgartira oladi. Maxfiy qiymatlar alohida faylda turadi |

![systemd faqat root o‘qiy oladigan app.env faylini o‘qib, qiymatlarni catalog sifatida ishlaydigan Gunicorn ga beradi.](../../assets/figures/ch12-fig05-os-permissions-uz.svg)

**12-5-rasm.** systemd `app.env` ni o‘qiydi va ilovaga muhit o‘zgaruvchilarini beradi. `catalog` user’iga faylni bevosita o‘qish huquqi kerak emas.

Katalogdagi `x` ichidagi fayllarga o‘tishga, `w` esa uning ichida yozuv yaratish yoki o‘chirishga xizmat qiladi. P5.3 da `catalog` uchun ilova kodi ichida yozish mumkin bo‘lgan joylar qidiriladi va natija bo‘sh bo‘lishi tekshiriladi. Statik fayllar va maxfiy sozlamalar joyi hamda huquqlari bilan ajratiladi. [systemd ish muhiti](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

## 12.6 PostgreSQL da ulanish autentifikatsiyasi va amal huquqlari

PostgreSQL manba, DB va rolni HBA qoidalari bilan solishtirib, belgilangan usulda autentifikatsiya qiladi. Ulanishdan keyin SQL faqat rolga ruxsat etilgan doirada bajariladi. Ulanish sozlamalari 9-bobda ko‘rilgan.

![PostgreSQL Web serverdan TCP 5432 ulanishini pg_hba.conf va SCRAM orqali tasdiqlaydi, so‘ng SQL amaliga rol huquqini tekshiradi.](../../assets/figures/ch12-fig06-postgresql-uz.svg)

**12-6-rasm.** PostgreSQL ulanishda manba, DB nomi, rol va parolni tekshiradi. Ulangandan keyin rol qaysi SQL amallarini bajara olishini tekshiradi.

DB da jihozlardan tashqari autentifikatsiya ma’lumotlari va boshqaruv amallari yozuvi ham bor. Har jadval uchun saqlangan ma’lumot maqsadiga mos amallar tanlanadi.

| Obyekt | Odatiy rol ruxsati | Nima uchun |
| --- | --- | --- |
| Jihozlar (catalog_item) | SELECT, INSERT, UPDATE, DELETE | Ro‘yxat, qo‘shish, o‘zgartirish va o‘chirish |
| Ilova foydalanuvchilari (auth_user) | SELECT va faqat last_login, password ustunlariga UPDATE | Autentifikatsiya, oxirgi kirish va ruxsatli yordamchi amallar |
| Huquqlar bog‘lanish jadvallari | SELECT | Ruxsat etilgan amallarni o‘qish |
| Vaqtinchalik seans (django_session) | SELECT, INSERT, UPDATE, DELETE | Seans ma’lumotlarini yuritish va tozalash |
| Boshqaruv logi (django_admin_log) | SELECT, INSERT | Yozish va o‘qish |
| Migratsiya tarixi (django_migrations) | Ruxsat yo‘q | Tuzilma tayyorgarligi tarixini saqlash |
| Sequence | Kerakli obyektlarga USAGE | Yangi jihoz va loglarga ID berish |

DELETE muddati tugagan seans yozuvlarini yoki tanlangan jihoz yozuvlarini o‘chiradi. TRUNCATE bilan butun jadvalni bo‘shatish uchun alohida ruxsat kerak.

Foydalanuvchi jadvalida faqat zarur ustunlar, masalan oxirgi kirish vaqti, yangilanadi. Butun jadvalga UPDATE berilsa administrator xususiyatlari va huquqlariga ta’sir qilishi mumkin. Migratsiya tarixi sozlash uchun ishlatiladi va odatiy jihoz amallarida yangilanmaydi.

**Sequence** yangi qatorlarga ketma-ket raqam beradi, masalan yangi jihoz ID sini. Odatiy rol kerakli raqamni olish uchun USAGE oladi. Raqam holatini erkin o‘zgartirish huquqi kerak emas. Tekshirishda raqamni o‘zgartirish o‘rniga ruxsat ma’lumotini o‘qing. [PostgreSQL GRANT](https://www.postgresql.org/docs/16/sql-grant.html)

### DB dagi amaldagi huquqlar

Rolga bevosita berilgan ruxsatlar doim yetarli dalil bo‘lavermaydi. Jadval egasi uni o‘zgartirish va o‘chirish huquqiga ega. A’zo bo‘lgan rol orqali ham huquq olinishi mumkin.

PostgreSQL dagi **PUBLIC** barcha DB rollarini bildiradi. Bu Internetga ochiqlik emas. Bevosita ruxsat bo‘lmasa ham PUBLIC orqali amal mumkin bo‘lishi mumkin.

Ulanishda haqiqatan mavjud ruxsatlar **amaldagi huquqlar** deyiladi. Berilgan SQL odatiy rol egasi yoki superuser emasligini tekshiradi, PUBLIC va oldingi ustun darajasidagi ortiqcha huquqlarni tartibga soladi va keraklisini beradi.

**Bajarish joyi: DB serverdagi maqsad bazaga ulangan boshqaruv psql oynasi.**

```text
\du
\dp public.*
```

`\du` rol atributlarini, `\dp` obyekt huquqlarini ko‘rsatadi. `r` — SELECT, `a` — INSERT, `w` — UPDATE, `d` — DELETE. Jadval va ustun ruxsatlarini ajrating, egalik hamda boshqa ruxsat manbalarini ham hisobga oling. [Egalik va huquqlar](https://www.postgresql.org/docs/16/ddl-priv.html), [psql](https://www.postgresql.org/docs/16/app-psql.html)

### Sozlash rolining login huquqini yopish

**Sozlash roli ulanishi ochiq qolsa, parol sizib chiqishida uning keng huquqlari ishlatilishi mumkin.** Rol jadvallar egasi va ularni yaratishi, o‘zgartirishi yoki o‘chirishi mumkin.

Faqat tayyorlashda kerak bo‘lgan hisob va rollardan foydalanish tugatiladi. Keraksizlari olib tashlanadi. Egalik uchun qoldiriladigan rollarning kirishi yopiladi. Ilova zarur amallarga ega **odatiy rol** bilan ishlaydi.

Bu DB da setup roli DB va jadvallar egasi. Rol egalik uchun qoladi. Ulanish va paroldan foydalanishni tugatish uchun quyidagi choralar birga qo‘llanadi.

| Nima tugatiladi | Chora |
| --- | --- |
| Sozlash rolining yangi kirishi | NOLOGIN yangi bevosita kirishni yopadi |
| Sozlash paroli | PASSWORD NULL saqlangan parol ma’lumotini o‘chiradi |
| Mavjud sozlash ulanishlari | Kuchli amallarni davom ettirmasligi uchun uziladi |
| Web serverdagi vaqtinchalik sozlama | Sozlash paroli bor vaqtinchalik fayl o‘chiriladi |

**NOLOGIN** mavjud seansni avtomatik tugatmaydi. Uni alohida yoping. Odatiy rol sozlash huquqlarini meros olmasligi uchun rol a’zoligini ham tekshiring. [ALTER ROLE](https://www.postgresql.org/docs/16/sql-alterrole.html)

![Sozlash roli egasi sifatida qoladi. Yangi login yopiladi, parol o‘chiriladi, mavjud ulanishlar tugatiladi va vaqtinchalik sozlama tozalanadi.](../../assets/figures/ch12-fig07-setup-retirement-uz.svg)

**12-7-rasm.** Sozlash rolidan foydalanish tugatiladi. Ilova ishchi rol bilan ulanadi.

Odatiy ulanish sozlamasi, DB, jadvallar, jihozlar va kod saqlanadi. Vaqtinchalik faylni tozalashda odatiy sozlamaga tegmang. Egalik odatiy rolga o‘tkazilmaydi, chunki unga ortiqcha keng huquqlar berilgan bo‘lardi.

## 12.7 Ilova user’lari va amal huquqlari

Jihozlarni boshqarish ilovasi **oddiy foydalanuvchi** va **ilova administratori** imkoniyatlarini ajratadi. Oddiy foydalanuvchi tizimga kirmasdan ochiq ro‘yxatni ko‘radi. Ilova faqat ochiq belgilangan jihozlarni ko‘rsatadi. Administrator Bastion brauzeridan boshqaruv sahifasini ochadi va ilova hisobi bilan kiradi.

| Foydalanuvchi | Kirish va autentifikatsiya | Ilovada mumkin bo‘lgan amallar |
| --- | --- | --- |
| Oddiy foydalanuvchi | Ochiq sahifa, HTTP 80, login kerak emas | E’lon qilingan jihozlar ro‘yxatini ko‘rish |
| Ilova administratori | Bastiondan boshqaruv sahifasi, HTTP 8080, `practice_admin` yoki `lab_admin` orqali login | Ochiq va yopiq jihozlarni ko‘rish, qo‘shish, o‘zgartirish va o‘chirish |

Bu huquqlar ilovaning o‘zida amalga oshirilgan. Django server tomonda boshqaruv sahifasiga kirishni va jihozni ko‘rish, qo‘shish, o‘zgartirish yoki o‘chirish huquqini tekshiradi. Masalan, miqdorni o‘zgartirish uchun tahrirlash huquqi kerak. Server tugma ko‘rinishidan qat’i nazar ruxsatni tekshiradi.

Ikkala kirishda ham bitta ishchi DB roli ishlatiladi. Ochiq ro‘yxat faqat e’lon qilingan yozuvlarni oladi, boshqaruv sahifasi esa tizimga kirgan administratorga ruxsat etilgan amallarni bajaradi. `practice_admin` va `lab_admin` — ilova user’lari, `catalog` — OS user’i, `catalog_app` — topshiriq DB siga ulanuvchi rol.

P5 va M5 da ochiq kirish chegaralari va inventar funksiyalari tekshiriladi. Odatiy ishga o‘tishdan oldin sozlash ulanishlari va vaqtinchalik sozlamalar olib tashlanadi. [Django autentifikatsiyasi va huquqlari](https://docs.djangoproject.com/en/5.2/topics/auth/default/)

## Bob yakunidagi savollar

### Savol 1

Odatiy DB roli faqat o‘qisa, barcha kerakli funksiyalar ishlaydimi?

### Savol 2

Rolga bevosita GRANT da DELETE bo‘lmasa, o‘chirish mutlaqo mumkin emasmi?

### Savol 3

Sozlash rolining kirishi qolsa qanday xavf bor? NOLOGIN oldingi ulanishni uzadimi?

### Savol 4

Kirish header’ini qaysi dastur qayta yozadi? Ilova nimani tekshiradi?

### Savol 5

Web serverning 80-portiga tashqaridan ulansa bo‘ladi. 8080-port ham tashqaridan ochiqmi?

### Savol 6

app.env root ga tegishli va mode 0600 bo‘lsa, catalog sifatida ishlaydigan ilova DB qiymatlarini qanday oladi?

### Savol 7

Bitta ilovada oddiy foydalanuvchi va administrator nimalar qila oladi?

## Bob savollariga javoblar

### Savol 1

Yo‘q. Qo‘shish, o‘zgartirish va yordamchi amallar ham bor. Huquqlar jadval va vazifaga mos bo‘ladi.

### Savol 2

Yo‘q. Egalik, PUBLIC va boshqa rollardan kelgan amaldagi huquqlarni ham tekshiring.

### Savol 3

Parol sizib chiqsa, kuchli huquqlar bilan jadvallarni o‘zgartirish yoki o‘chirish mumkin. NOLOGIN faqat yangi bevosita kirishni yopadi, mavjud seanslarni alohida tugatish kerak.

### Savol 4

Nginx haqiqiy kirishga qarab qayta yozadi. Ilova boshqaruv kirishi orqali Nginx dan kelganini, administrator kirganini va amalga huquqi borligini tekshiradi.

### Savol 5

SG portlarni alohida tekshiradi. Ommaviy IPv4 va Internet Gateway ga route bo‘lsa ham, 8080-portga faqat Bastiondan ruxsat etiladi.

### Savol 6

systemd ishga tushirishda faylni o‘qib, qiymatlarni ilova jarayoniga muhit o‘zgaruvchilari sifatida uzatadi.

### Savol 7

Oddiy foydalanuvchi login qilmasdan ochiq ro‘yxatni ko‘radi. Administrator tizimga kirib, ochiq va yopiq jihozlarni ko‘radi, qo‘shadi, o‘zgartiradi va o‘chiradi.

## Manbalar

Misollar 2026-12-11 kuni laboratoriya sozlamalari bilan solishtirildi.

- [NIST: ko‘p qatlamli himoya (Defense in Depth)](https://csrc.nist.gov/glossary/term/defense_in_depth)
- [AWS Security Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Nginx proxy_set_header](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header)
- [PostgreSQL huquqlari](https://www.postgresql.org/docs/16/ddl-priv.html)
- [GRANT](https://www.postgresql.org/docs/16/sql-grant.html)
- [ALTER ROLE](https://www.postgresql.org/docs/16/sql-alterrole.html)
- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [P5 mashqi](../../../labs/docs/uz/p5.md)
- [M5 topshirig‘i](../../../labs/docs/uz/m5.md)
