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

Trafik yetib kelgach Nginx kirish va URL ni, ilova foydalanuvchi va amal huquqini, PostgreSQL esa SQL shu DB roliga ruxsat etilganini tekshiradi.

## 12.2 Huquqlarni rejalash

Avval kim, nima uchun va qaysi amalni bajarishini belgilang. Oddiy foydalanuvchi ochiq ro‘yxatni ko‘radi. Administrator jihozlarni ko‘radi, qo‘shadi, o‘zgartiradi va o‘chiradi. Boshqa foydalanuvchilarning ruxsatlari alohida boshqariladi.

Ro‘yxat uchun SELECT, qo‘shish uchun INSERT, miqdor yoki joyni o‘zgartirish uchun UPDATE, yozuvni o‘chirish uchun DELETE kerak.

Miqdorni yangilash uchun kerakli ma’lumotga UPDATE huquqi kifoya. Ortiqcha huquqlar xato yoki hujum oqibatini kengaytiradi.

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

SG qanday ishlashini DB ga ulanish misolida ko‘ramiz.

![AWS VPC ichida Web server DB serverga TCP 5432 orqali ulanadi. Izohlar manba va manzildagi SG larni ko‘rsatadi.](../../assets/figures/ch12-fig02-security-groups-uz.svg)

**12-2-rasm.** DB ga ulanish misoli. Izohlardan Web serverning chiqish qoidasini va DB serverning kirish qoidasini qaysi SG qo‘llashini ko‘rish mumkin.

### 2. Public va Private Subnet uchun yo‘nalishlar

Bu laboratoriyada AWS VPC ichida Public Subnet va Private Subnet yaratiladi. Har biriga IP manzillar diapazoni va route table biriktiriladi. Public Subnet jadvalida Internet Gateway ga yo‘nalish bor. Private Subnet dagi DNS, DB va paket serverlariga VPC ichidagi yo‘nalishlar orqali ulaniladi.

| Joylashuv | EC2 serverlar | Route va manzillar |
| --- | --- | --- |
| Public Subnet `10.20.1.0/24` | Bastion va Web | Internet Gateway ga default route bor va ikkala serverda ommaviy IPv4 mavjud. Kirish portlarini SG cheklaydi |
| Private Subnet `10.20.2.0/24` | DNS, DB va paket serveri | Ommaviy IPv4 hamda Internet Gateway ga bevosita route yo‘q. Kerakli aloqa VPC ichida ishlaydi |

![Tashqi trafik Internet Gateway orqali Public Subnet ga kiradi. DNS, DB va paket serveri Private Subnet da joylashgan.](../../assets/figures/ch12-fig03-subnet-routes-uz.svg)

**12-3-rasm.** Tashqi HTTP 80 va RDP 3389 Public Subnet tomon boradi. DNS, DB va paket serveriga VPC ichida murojaat qilinadi.

Misolda tashqi PC Web serverning ommaviy IPv4 manziliga HTTP 80 orqali ulanadi. SG 8080-portga faqat Bastiondan ulanishga ruxsat beradi. Web server Private Subnet dagi DB ga VPC ichida TCP 5432 orqali ulanadi. [AWS Subnet](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

## 12.4 Nginx kirishlari va Gunicorn ga uzatiladigan header

Nginx Internetdagi foydalanuvchi PC sidan HTTP so‘rovini ochiq TCP 80-portda qabul qiladi. Ochiq ro‘yxat `/` uchun so‘rov Gunicorn ga uzatiladi. Shu kirishda `/admin/` so‘ralsa, **Nginx so‘rovni shu yerda to‘xtatadi va Gunicorn ga uzatmay, brauzerga `404 Not Found` (sahifa topilmadi) javobini o‘zi qaytaradi**. Boshqaruv sahifasi ochiq kirishda shu tarzda yopiladi.

Boshqaruv sahifasiga AWS dagi Public Subnet ichidagi Bastion brauzeridan kiriladi. Nginx Web serverning ichki IPv4 manzili `10.20.1.20:8080` da Bastionning ichki `10.20.1.10` manzilidan kelgan so‘rovlarni qabul qiladi.

![Tashqi PC Internet Gateway orqali Nginx ning 80-portiga ulanadi. Ochiq ro‘yxat Gunicorn ga uzatiladi, boshqaruv so‘roviga Nginx 404 qaytaradi. Bastion esa boshqaruv sahifasiga ichki 8080-portdan kiradi.](../../assets/figures/ch12-fig04-nginx-entry-uz.svg)

**12-4-rasm.** Ko‘k yo‘l ochiq ro‘yxatga olib boradi. Qizil yo‘l boshqaruv so‘rovi to‘xtashi va 404 javobi qaytishini ko‘rsatadi. Yashil yo‘l AWS ichidagi Bastiondan boshqaruv sahifasiga olib boradi.

| Nginx qabul qilgan so‘rov | Nginx amali | Gunicorn ga uzatiladigan header |
| --- | --- | --- |
| Ochiq 80-portdagi `/` | Gunicorn ga uzatadi | `X-JDU-Entry: public` |
| Ochiq 80-portdagi `/admin/` | 404 qaytarib, so‘rovni tugatadi | Uzatilmaydi |
| Bastiondan 8080-portdagi `/admin/` | Gunicorn ga uzatadi | `X-JDU-Entry: admin` |

**HTTP header** so‘rov haqida ma’lumot beradi. Nginx so‘rovni uzatganda `proxy_set_header` bilan `X-JDU-Entry` qiymatini kirishga moslab belgilaydi. Gunicorn so‘rovni shu Web serverdagi `127.0.0.1:8000` manzilida qabul qiladi. Django boshqaruv URL i uchun `127.0.0.1` manzili va `X-JDU-Entry: admin` header qiymatini tekshiradi. [Nginx sozlamasi](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header) · [404 Not Found](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/404)

## 12.5 Web serverdagi OS user va fayl huquqlari

Web server misolida odam ishlatadigan hisoblar va Nginx hamda ilovani ishga tushiradigan servis hisoblarini ko‘rib chiqamiz.

| OS user | Turi | Lab dagi vazifasi |
| --- | --- | --- |
| `ssm-user` | Odam foydalanadigan hisob | Session Manager terminalida ishlaydi, kerak bo‘lsa `sudo` ishlatadi |
| `ubuntu` | Odam foydalanadigan hisob | Bastiondan ichki SSH orqali kirishda ishlatiladi |
| `root` | OS boshqaruv hisobi | `sudo` orqali o‘zgarish, kod va sozlamalar egaligi, systemd boshqaruv amallari |
| `www-data` | Nginx servis user’i | Nginx worker jarayoni HTTP bilan ishlaydi va CSS kabi tarqatiladigan fayllarni o‘qiydi |
| `catalog` | Ilova servis user’i | Gunicorn orqali Django ni ishlatadi. `/usr/sbin/nologin` interaktiv loginni yopadi |

Mode ning oxirgi uch raqami **egasi, fayl guruhi va boshqa foydalanuvchilar** huquqlarini shu tartibda ko‘rsatadi. Fayl uchun `6` — o‘qish va yozish, `4` — faqat o‘qish, `0` — o‘qish ham, yozish ham yopiq. Katalog uchun `7` ro‘yxatni ko‘rish, ichiga kirish, yozuv yaratish va o‘chirishga ruxsat beradi. `5` ro‘yxatni ko‘rish va ichiga kirishga ruxsat beradi.

| Web serverdagi joy | Egasi va mode | Egasi huquqlari | Guruh va boshqa foydalanuvchilar huquqlari (sudo ishlatmasdan) |
| --- | --- | --- |
| Ilova kodi `/opt/jdu-catalog/app` | `root:root` / katalog `0755` | `root` ro‘yxatni ko‘radi, ichiga kiradi, yozuv yaratadi va o‘chiradi | `catalog` va boshqalar ro‘yxatni ko‘radi va ichiga kiradi. Yozuv yaratish va o‘chirish yopiq |
| Statik fayllar `/var/lib/jdu-catalog/static` | `catalog:catalog` / katalog `0755` | `catalog` ro‘yxatni ko‘radi, ichiga kiradi, CSS va boshqa fayllarni joylaydi yoki o‘chiradi | `www-data` va boshqalar ro‘yxatni ko‘radi va ichiga kiradi. Yozuv yaratish va o‘chirish yopiq |
| Maxfiy sozlama `/etc/jdu-catalog/app.env` | `root:root` / fayl `0600` | `root` o‘qiydi va yozadi | `catalog`, `www-data`, `ssm-user` va boshqalar na o‘qiydi, na yozadi |
| Nginx sayt sozlamasi va `jdu-catalog.service` | `root:root` / fayllar `0644` | `root` o‘qiydi va yozadi | `catalog`, `www-data`, `ssm-user` va boshqalar faqat o‘qiy oladi |

`www-data` katalog ichidagi o‘qish mumkin bo‘lgan CSS va boshqa fayllarni tarqatadi. Har bir faylni o‘qish va yozish ruxsati uning o‘z mode qiymatiga bog‘liq. Ilova ishga tushganda systemd `app.env` ni `root` huquqi bilan o‘qiydi va qiymatlarni muhit o‘zgaruvchilari sifatida `catalog` jarayoniga uzatadi. [systemd ish muhiti](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

## 12.6 PostgreSQL da ulanish autentifikatsiyasi va amal huquqlari

PostgreSQL manba, DB va rolni HBA qoidalari bilan solishtirib, belgilangan usulda autentifikatsiya qiladi. Ulanishdan keyin SQL faqat rolga ruxsat etilgan doirada bajariladi. Ulanish sozlamalari 9-bobda ko‘rilgan.

![PostgreSQL Web serverdan TCP 5432 ulanishini pg_hba.conf va SCRAM orqali tasdiqlaydi, so‘ng SQL amaliga rol huquqini tekshiradi.](../../assets/figures/ch12-fig05-postgresql-uz.svg)

**12-5-rasm.** PostgreSQL ulanishda manba, DB nomi, rol va parolni tekshiradi. Ulangandan keyin rol qaysi SQL amallarini bajara olishini tekshiradi.

Ilova `jdu_catalog` topshiriq DB siga `catalog_app` roli bilan ulanadi. `jdu_catalog_practice` mashq DB siga esa `catalog_practice_app` roli bilan ulanadi. Jadvalda shu ikki rol o‘z DB sidagi jadvallarda bajara oladigan SQL amallari ko‘rsatilgan.

| DB jadvali | `catalog_app` va `catalog_practice_app` uchun SQL amallari | Maqsadi |
| --- | --- | --- |
| Jihozlar (catalog_item) | SELECT, INSERT, UPDATE, DELETE | Ro‘yxat, qo‘shish, o‘zgartirish va o‘chirish |
| Ilova foydalanuvchilari (auth_user) | SELECT va faqat last_login, password ustunlariga UPDATE | Autentifikatsiya, oxirgi kirish va ruxsatli yordamchi amallar |
| Huquqlar va guruhlar (`auth_permission`, `auth_group` va boshqalar) | SELECT | Ruxsat etilgan amallarni o‘qish |
| Vaqtinchalik seans (django_session) | SELECT, INSERT, UPDATE, DELETE | Seans ma’lumotlarini yuritish va tozalash |
| Boshqaruv logi (django_admin_log) | SELECT, INSERT | Yozish va o‘qish |
| Migratsiya tarixi (django_migrations) | Ruxsat yo‘q | Tuzilma tayyorgarligi tarixini saqlash |

DELETE muddati tugagan seans yozuvlarini yoki tanlangan jihoz yozuvlarini o‘chiradi. TRUNCATE bilan butun jadvalni bo‘shatish uchun alohida ruxsat kerak.

Foydalanuvchi jadvalida faqat zarur ustunlar, masalan oxirgi kirish vaqti, yangilanadi. Butun jadvalga UPDATE berilsa administrator xususiyatlari va huquqlariga ta’sir qilishi mumkin. Migratsiya tarixi sozlash uchun ishlatiladi va odatiy jihoz amallarida yangilanmaydi.

**Sequence** yangi qatorga, masalan jihozga, navbatdagi ID ni beradi. Jadval huquqlaridan tashqari `catalog_app` va `catalog_practice_app` rollariga kerakli sequence lar uchun `USAGE` beriladi. [PostgreSQL GRANT](https://www.postgresql.org/docs/16/sql-grant.html)

### DB dagi amaldagi huquqlar

Jadval egasi jadvalni o‘zgartirish va o‘chirish huquqiga ega. Rol boshqa rolga a’zo bo‘lsa, uning huquqlarini meros qilib olishi mumkin.

PostgreSQL da **PUBLIC** ga berilgan huquqlar barcha DB rollariga tegishli.

Ulanishda rol ishlata oladigan ruxsatlar **amaldagi huquqlar** deyiladi. Berilgan SQL PUBLIC va ustunlardagi ortiqcha huquqlarni olib tashlaydi, so‘ng `catalog_app` va `catalog_practice_app` rollariga kerakli huquqlarni beradi.

**Bajarish joyi: DB serverdagi maqsad bazaga ulangan boshqaruv psql oynasi.**

```text
\du
\dp public.*
```

`\du` rol atributlarini, `\dp` obyekt huquqlarini ko‘rsatadi. `r` — SELECT, `a` — INSERT, `w` — UPDATE, `d` — DELETE. Jadval va ustun ruxsatlarini ajrating, egalik hamda boshqa ruxsat manbalarini ham hisobga oling. [Egalik va huquqlar](https://www.postgresql.org/docs/16/ddl-priv.html), [psql](https://www.postgresql.org/docs/16/app-psql.html)

## 12.7 Ilova user’lari va amal huquqlari

Jihozlarni boshqarish ilovasi **oddiy foydalanuvchi** va **ilova administratori** imkoniyatlarini ajratadi. Oddiy foydalanuvchi tizimga kirmasdan ochiq ro‘yxatni ko‘radi. Ilova faqat ochiq belgilangan jihozlarni ko‘rsatadi. Administrator Bastion brauzeridan boshqaruv sahifasini ochadi va ilova hisobi bilan kiradi.

| Foydalanuvchi | Kirish va autentifikatsiya | Ilovada mumkin bo‘lgan amallar |
| --- | --- | --- |
| Oddiy foydalanuvchi | Ochiq sahifa, HTTP 80, login kerak emas | E’lon qilingan jihozlar ro‘yxatini ko‘rish |
| Ilova administratori | Bastiondan boshqaruv sahifasi, HTTP 8080, `practice_admin` yoki `lab_admin` orqali login | Ochiq va yopiq jihozlarni ko‘rish, qo‘shish, o‘zgartirish va o‘chirish |

Bu huquqlar ilovaning o‘zida amalga oshirilgan. Django server tomonda boshqaruv sahifasiga kirishni va jihozni ko‘rish, qo‘shish, o‘zgartirish yoki o‘chirish huquqini tekshiradi. Masalan, miqdorni o‘zgartirish uchun tahrirlash huquqi kerak.

Ikkala kirishda ham bitta ishchi DB roli ishlatiladi. Ochiq ro‘yxat faqat e’lon qilingan yozuvlarni oladi, boshqaruv sahifasi esa tizimga kirgan administratorga ruxsat etilgan amallarni bajaradi. `practice_admin` va `lab_admin` — ilova user’lari, `catalog` — OS user’i, `catalog_app` — topshiriq DB siga ulanuvchi rol.

[Django autentifikatsiyasi va huquqlari](https://docs.djangoproject.com/en/5.2/topics/auth/default/)

## Bob yakunidagi savollar

### Savol 1

Odatiy DB roli faqat o‘qisa, barcha kerakli funksiyalar ishlaydimi?

### Savol 2

Ilova topshiriq DB siga qaysi rol bilan ulanadi? Amaldagi huquqlarni aniqlashda rolga bevosita berilgan huquqlardan tashqari nimalar tekshiriladi?

### Savol 3

Web server va DB server qaysi subnet larda joylashgan? Public Subnet uchun qanday yo‘nalish belgilangan?

### Savol 4

Foydalanuvchi PC si ochiq 80-portdan `/admin/` ni so‘rasa, qanday javob oladi va javobni kim qaytaradi?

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

Topshiriq DB si uchun `catalog_app` ishlatiladi. PUBLIC, meros olingan huquqlar va egalik huquqlari ham tekshiriladi.

### Savol 3

Web server Public Subnet da, DB server Private Subnet da joylashgan. Public Subnet jadvalida Internet Gateway ga yo‘nalish bor.

### Savol 4

Nginx so‘rovni to‘xtatib, brauzerga 404 javobini o‘zi qaytaradi.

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

- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [P5 mashqi](../../../labs/docs/uz/p5.md)
- [M5 topshirig‘i](../../../labs/docs/uz/m5.md)
