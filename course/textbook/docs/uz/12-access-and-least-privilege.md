# 12-bob. Ochiq kirish doirasi va eng kam huquq

## Bu bobda nimalarni o‘rganamiz

Jihozlar ilovasida oddiy foydalanuvchi ro‘yxatni ko‘radi. Administrator alohida kirishdan jihozlarni qo‘shib, o‘zgartiradi. Buning uchun tarmoq ruxsatlari, ilovani ishga tushiradigan OS foydalanuvchisi, DB amallari va boshqaruv sahifasi huquqlari o‘z joylarida sozlanadi.

Huquq yetishmasa, kerakli funksiya ishlamaydi. Ortiqcha huquqlar esa nosozlik yoki zararli amal oqibatini kengaytiradi. Bu bobda nimaga qayerda ruxsat berish ko‘rsatiladi.

## 12.1 Kirishni boshqarish joylari

Foydalanuvchi PC sidan DB yozuvigacha turli server va dasturlar qatnashadi. Har biri o‘zi nazorat qiladigan obyektga mos cheklovni qo‘llaydi.

| Joy | Nimani belgilaydi |
| --- | --- |
| AWS tarmog‘i | Qaysi manba qaysi EC2 portiga ulana olishi |
| Nginx | Qaysi kirish va URL ni qabul qilish, qaysi so‘rovni ilovaga uzatish |
| OS | Qaysi OS foydalanuvchisi jarayonni ishga tushirishi va fayllarni o‘qib yozishi |
| DBMS (PostgreSQL) | Ulanishni autentifikatsiya qilish, DB rollari bo‘yicha jadval amallariga ruxsat berish |
| Jihozlar ilovasi | Kim kirishi, jihozlarni ko‘rishi, qo‘shishi, o‘zgartirishi va o‘chirishi |

![PC, AWS gateway va VPC, bastion, Web va DB serverlari hamda kirish nazorati chegaralari.](../../assets/figures/ch12-fig01-boundaries-uz.svg)

**12-1-rasm. Trafik yo‘llari va nazorat joylari.** Binafsha ramkalar EC2 ga biriktirilgan SG lar. Binafsha punktir strelkalar izohdan SG, Nginx, OS, ilova yoki DBMS dagi tegishli chegaraga yo‘naladi. Ko‘k, yashil va jigarrang uzluksiz strelkalar haqiqiy trafikni bildiradi.

SG EC2 ga keladigan va undan chiqadigan trafikni boshqaradi. Masalan, Web serverning 8080-portiga faqat bastiondan, DB serverning 5432-portiga faqat Web serverdan ruxsat beriladi. [AWS Security Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

Trafik yetib kelgach Nginx kirish va URL ni, ilova foydalanuvchi va amal huquqini, PostgreSQL esa SQL shu DB roliga ruxsat etilganini tekshiradi. Ilova administratori avtomatik ravishda OS yoki DBMS administratori bo‘lmaydi.

## 12.2 Huquqlarni rejalash

Avval kim, nima uchun va qaysi amalni bajarishini belgilang. Oddiy foydalanuvchi ochiq ro‘yxatni ko‘radi. Administrator jihozlarni ko‘radi, qo‘shadi, o‘zgartiradi va o‘chiradi. Boshqa foydalanuvchilarning ruxsatlari alohida boshqariladi.

Ro‘yxat uchun SELECT, qo‘shish uchun INSERT, miqdor yoki joyni o‘zgartirish uchun UPDATE, yozuvni o‘chirish uchun DELETE kerak. Faqat o‘qish huquqi ro‘yxatni chiqaradi, lekin qo‘shish va o‘zgartirish ishlamaydi.

Miqdorni yangilaydigan jarayonga butun jadvalni o‘chirish huquqi kerak emas. Ortiqcha huquqlar nosozlik yoki hujum vaqtida zarar doirasini oshiradi.

Kerakli funksiyalar ishlashi uchun yetarli eng kam huquq berish **eng kam huquq tamoyili** deyiladi. Amal va undan ko‘zlangan maqsadni birga ko‘rib chiqing.

## 12.3 Web server va ilova xavfsizligi

Oddiy foydalanuvchi ro‘yxatni Web serverning 80-portida ko‘radi. Administrator bastion brauzeridan ichki IP ning 8080-portidagi boshqaruv sahifasini ochadi.

Ommaviy 80-portga kelgan `/admin/` so‘roviga Nginx 404 qaytaradi. 8080-port faqat bastionning ichki IP manzilidan ulanishni qabul qiladi.

Nginx ilovaga yuboradigan HTTP so‘roviga kirishni bildiruvchi **header** qo‘shadi. Bu tizimda `X-JDU-Entry` ishlatiladi.

| Nginx kirishi | Uzatishda qo‘yiladigan qiymat | Ma’nosi |
| --- | --- | --- |
| 80-port | X-JDU-Entry: public | Ommaviy kirish |
| 8080-port | X-JDU-Entry: admin | Boshqaruv kirishi |

**Qiymatni Web serverdagi Nginx qayta belgilaydi.** Klient yuborgan qiymat o‘rniga haqiqiy kirish belgisi yoziladi. Bu jihoz nomi yoki miqdor kabi forma qiymatlarini o‘zgartirmaydi. [Nginx proxy_set_header](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header)

**Ilova kirish belgisini tekshiradi.** Boshqaruv so‘rovi shu Web serverdagi Nginx orqali va boshqaruv belgisi bilan kelishi kerak. Keyin ilova administratorning login holati va amal huquqini tekshiradi.

11-bobdagi kabi ilova catalog nomidan ishlaydi, kod va venv ni root boshqaradi. Catalog kodni o‘zgartirmaydi. Root ga tegishli maxfiy fayl 0600 bilan himoyalanadi va HTTP uzatish katalogiga qo‘yilmaydi.

Ilova administratori jihozlarni ko‘rishi, qo‘shishi, o‘zgartirishi va o‘chirishi mumkin. Foydalanuvchilar va guruhlarni boshqarish uchun alohida ruxsatlar kerak. Odamga berilgan ilova huquqlari bilan DB roliga berilgan SQL huquqlari alohida sozlanadi.

## 12.4 PostgreSQL xavfsizligi

PostgreSQL manba, DB va rolni HBA qoidalari bilan solishtirib, belgilangan usulda autentifikatsiya qiladi. Ulanishdan keyin SQL faqat rolga ruxsat etilgan doirada bajariladi. Ulanish sozlamalari 9-bobda ko‘rilgan.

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

## 12.5 Ishga tushgach sozlash huquqlarini yopish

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

![Sozlash huquqlari bilan bog‘liq xavf, ularni yopish va odatiy rolga o‘tish.](../../assets/figures/ch12-fig02-retirement-uz.svg)

**12-2-rasm. Odatiy ishga o‘tishda xavfni kamaytirish.** Chapda sozlash, o‘ngda ish rejimi, o‘rtadagi strelkada o‘tish choralari. Vaqtinchalik fayl olib tashlanadi, rol esa egasi sifatida qoladi. Uning kirishi yopiladi va paroli o‘chiriladi.

Odatiy ulanish sozlamasi, DB, jadvallar, jihozlar va kod saqlanadi. Vaqtinchalik faylni tozalashda odatiy sozlamaga tegmang. Egalik odatiy rolga o‘tkazilmaydi, chunki unga ortiqcha keng huquqlar berilgan bo‘lardi.

Oltinchi mashq va topshiriq mavzusida odatiy funksiyalar saqlangan holda sozlash ulanishi va vaqtinchalik sozlamalar tugatiladi.

## Bob yakunidagi savollar

### Savol 1

Odatiy DB roli faqat o‘qisa, barcha kerakli funksiyalar ishlaydimi?

### Savol 2

Rolga bevosita GRANT da DELETE bo‘lmasa, o‘chirish mutlaqo mumkin emasmi?

### Savol 3

Sozlash rolining kirishi qolsa qanday xavf bor? NOLOGIN oldingi ulanishni uzadimi?

### Savol 4

Kirish header’ini qaysi dastur qayta yozadi? Ilova nimani tekshiradi?

## Bob savollariga javoblar

### Savol 1

Yo‘q. Qo‘shish, o‘zgartirish va yordamchi amallar ham bor. Huquqlar jadval va vazifaga mos bo‘ladi.

### Savol 2

Yo‘q. Egalik, PUBLIC va boshqa rollardan kelgan amaldagi huquqlarni ham tekshiring.

### Savol 3

Parol sizib chiqsa, kuchli huquqlar bilan jadvallarni o‘zgartirish yoki o‘chirish mumkin. NOLOGIN faqat yangi bevosita kirishni yopadi, mavjud seanslarni alohida tugatish kerak.

### Savol 4

Nginx haqiqiy kirishga qarab qayta yozadi. Ilova boshqaruv kirishi orqali Nginx dan kelganini, administrator kirganini va amalga huquqi borligini tekshiradi.

## Manbalar

Asl matn tekshirilgan sana: 2026-11-17. Sozlamalar Nginx, kirish tekshiruvi, DB huquqlari SQL i va sozlash ulanishini tugatish amali bilan solishtirilgan.

- [AWS Security Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Nginx proxy_set_header](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_set_header)
- [PostgreSQL huquqlari](https://www.postgresql.org/docs/16/ddl-priv.html)
- [GRANT](https://www.postgresql.org/docs/16/sql-grant.html)
- [ALTER ROLE](https://www.postgresql.org/docs/16/sql-alterrole.html)
- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [P5 mashqi](../../../labs/docs/uz/p5.md)
- [M5 topshirig‘i](../../../labs/docs/uz/m5.md)
