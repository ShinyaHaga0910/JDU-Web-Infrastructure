# 8-bob. Relational database va SQL asoslari

<!-- jdu:top:start -->
[日本語](../ja/08-databases-and-sql.md) · **O‘zbekcha** · [Русский](../ru/08-databases-and-sql.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Jihozlar tizimi nom, son, joylashuv va public ko‘rinishini saqlaydi. Web server ro‘yxat tuzganda kerakli jihozlarni saqlangan data'dan olishi kerak.

Avval database'dan foydalanish sababini, DBMS va client, table va constraint, SQL bilan o‘qish va yozishni o‘rganamiz. Pul o‘tkazish va jihoz qoldig‘i orqali qisman muvaffaqiyatsiz yoki bir vaqtda bajarilgan amallarni ko‘ramiz. Transaction, lock va data ko‘rinishi integrity'ni saqlashga yordam beradi.

## 8.1 Jihozlar ma’lumotini birgalikda boshqarish

Oz sonli jihozlar uchun text file yoki spreadsheet yetadi. Bir nechta odam bir vaqtda yozganda, kod takrorlanmasligi va kerakli row tez topilishi uchun yozuvlar bilan birga amallar tartibi va data integrity'ni boshqarish kerak.

**Database** (DB) bog‘liq data'ni tartibli boshqaradi. **Relational database** data'ni table'larda saqlaydi va kerak bo‘lganda ularni bog‘laydi.

Son numeric bo‘lsa, roppa-rosa 6 dona bor jihozni topish yoki sonni o‘zgartirish mumkin. Kod takroriga constraint qo‘yilsa, xuddi shu kodli ikkinchi jihoz rad etiladi.

**Integrity** — data belgilangan shartlarga mosligi: kod takrorlanmaydi, beriladigan son 0 dan kam emas, transfer'dan oldin va keyin ikki balans yig‘indisi o‘zgarmaydi. Yozish muvaffaqiyati bu shartlarni o‘zi kafolatlamaydi.

Qoidalarni loyihalovchi belgilaydi. DBMS constraint, transaction va concurrency control orqali ularni ta’minlash vositalarini beradi. Qaysi SQL amallarini birlashtirish va ziddiyatli update'larni boshqarish loyihaning qismi.

## 8.2 DB boshqaruvchisi va client

**DBMS** (Database Management System) — DB'ni boshqaruvchi software. DB server'da **PostgreSQL** ishlaydi. U client ulanishini qabul qiladi va data'ni o‘qiydi yoki yozadi.

Bitta PostgreSQL Practice va Mission kabi bir nechta database'ni boshqaradi. Ulanishda database'ni tanlang. DB server — kompyuter, PostgreSQL — boshqaruvchi software, database — uning ichida alohida baza.

**psql** terminal'dan PostgreSQL'ga ulanadi, SQL kiritadi va natija ko‘rsatadi. U chaqirilgan kompyuterda process sifatida ishlaydi. [psql](https://www.postgresql.org/docs/16/app-psql.html)

Lab'da psql Web server terminal'ida ishga tushiriladi va boshqa DB server'dagi PostgreSQL'ga ulanadi. SQL DB server'ga ketib o‘sha yerda o‘qish yoki o‘zgartirish bajariladi. Natija psql orqali Web server terminal'ida chiqadi.

Service'ga ulanuvchi software — **client**. psql DB'dan foydalanadi, PostgreSQL uni boshqaradi va SQL bajaradi. Web application ham SQL yuborganda DB client'i bo‘ladi.

Web application odatda PostgreSQL'ga **DB connection library** (driver) orqali SQL yuboradi. Dastur shu library orqali ulanish va data almashishni bajaradi. psql esa odam terminal'da SQL kiritishi uchun. [Dasturdan PostgreSQL ishlatish](https://www.psycopg.org/psycopg3/docs/basic/usage.html)

Jihozlar application'i ham driver ishlatadi va har sahifa uchun psql ishga tushirmaydi. Lab'da psql o‘zingiz SQL kiritib ulanish va natijani tekshirishingiz uchun. Amalda ham boshqaruv va SQL file bajarishda ishlatiladi.

![Web server'dagi psql va application driver'i DB server PostgreSQL'iga SQL yuboradi va natija oladi.](../../assets/figures/ch08-fig01-clients-uz.svg)

**8-1-rasm. psql va application orqali DB yo‘llari.** psql hamda application Web server'da, SQL bo‘yicha o‘qish va o‘zgartirishni PostgreSQL DB server'da bajaradi. Pastda keyin joylanadigan application yo‘li.

Bir application'ga ko‘p foydalanuvchi bir vaqtda kiradi. Bir DB'ga bir nechta ulanish ochilishi mumkin. DBMS har connection SQL'ini qabul qiladi, shu sabab o‘qish va yozish bir table'da ustma-ust tushadi. Keyin integrity qanday saqlanishini ko‘ramiz.

## 8.3 Table, row, column va data type

Quyida `lesson_item` namuna **table**'i. Gorizontal yozuv — **row**, vertikal maydon — **column**.

| id | name | quantity | is_public |
| --- | --- | --- | --- |
| 1 | Desk | 6 | true |
| 2 | Monitor | 1 | false |
| 3 | Keyboard | 4 | true |

Bir row — bitta jihoz. `name` nomi, `quantity` soni, `is_public` public ko‘rinishi. `true` va `false` rost va yolg‘on qiymatlar.

Column'ga **data type** beriladi: nomga string, songa integer, ko‘rinishga Boolean. 6 va '6' ko‘rinishda o‘xshaydi, lekin operation va comparison ma’nosi type'ga bog‘liq. [Table va data type](https://www.postgresql.org/docs/16/tutorial-table.html)

## 8.4 Primary key va constraint'lar bilan integrity

**Primary key** row'ni yakka aniqlovchi column yoki column'lar guruhi. Bu yerda id. Bir nomli jihozlar boshqa id bo‘lsa, alohida. Primary key takror va NULL qabul qilmaydi.

**Constraint** qiymat sharti: takror yo‘q, kiritish majburiy, son ruxsat doirasida. NULL qiymat yo‘qligini bildiradi, 0 yoki bo‘sh string'dan farq qiladi. [Constraint'lar](https://www.postgresql.org/docs/16/ddl-constraints.html)

Integer -1'ni ham qabul qiladi. `NOT NULL` sonni majburiy, `CHECK (quantity >= 0)` 0 yoki undan katta qiladi. DBMS kiritilmagan yoki manfiy qiymatni rad etadi. Type qiymat turini, constraint ruxsat etilgan qiymatni belgilaydi.

![id 1 mavjud. Takror id, manfiy son va kiritilmagan sonni primary key, CHECK va NOT NULL rad etadi.](../../assets/figures/ch08-fig02-constraints-uz.svg)

**8-2-rasm. DBMS qiymatni constraint bilan tekshiradi.** Uchta mustaqil o‘zgarish misoli. Bildirishnomalar × belgisidagi rad sababini ko‘rsatadi. Saqlangan row noto‘g‘ri holatga o‘tmaydi.

**Foreign key** boshqa table key'iga murojaat qiladi. Saqlash joylari alohida table'da bo‘lsa, jihoz row'i joy id'sini ko‘rsatadi va mavjud bo‘lmagan joyga bog‘lanmaydi.

![Joylar id 1 va 2. location_id 1 bog‘lanadi, mavjud bo‘lmagan 9 foreign key tufayli rad etiladi.](../../assets/figures/ch08-fig03-foreign-key-uz.svg)

**8-3-rasm. Boshqa table'dagi joyga bog‘lash.** Jihoz table'iga `location_id` qo‘shilgan. Joy nomini har row'da yozish o‘rniga id saqlanadi. Joy 9 ro‘yxatda bo‘lmasa, DBMS bog‘lashni rad etadi.

**Sequence** avtomatik raqam beradi. Table'ga row qo‘shish va sequence'dan raqam olish privilege'lari alohida. Raqamlar orasida bo‘shliqlar bo‘lishi mumkin; raqam row soni emas. [Sequence'lar](https://www.postgresql.org/docs/16/functions-sequence.html)

Sonning 0 dan kam bo‘lmasligi ijara amallarini to‘liq himoyalamaydi. Ikki operation bir qoldiqni o‘qib, ikkalasi ham berishga qaror qilishi mumkin. Bu 8.7 va keyingi bo‘limlarda.

## 8.5 SQL bilan kerakli column va row'larni olish

**SQL** (Structured Query Language) DB'ga o‘qish va o‘zgartirish buyruqlarini beradi. O‘qish uchun asosiy statement — **SELECT**.

**SQL namunasi: public jihoz nomi va sonini olish. psql ichiga kiriting.**

```sql
SELECT name, quantity
FROM lesson_item
WHERE is_public = true
ORDER BY name;
```

`SELECT` dan keyin column'lar, `FROM` bilan table, `WHERE` bilan row sharti beriladi. `ORDER BY` tartibni belgilaydi, bu yerda nom bo‘yicha o‘sish. SQL statement nuqtali vergul bilan tugaydi.

**Misol: namuna table'dan qaytgan natija.**

```text
   name   | quantity
----------+----------
 Desk     |        6
 Keyboard |        4
(2 rows)
```

Monitor'da public qiymati false va natijaga kirmaydi. Ikki column, ikki row. SQL tanlagan column'lar va WHERE tanlagan row'larni ajrating. [SELECT orqali olish](https://www.postgresql.org/docs/16/tutorial-select.html)

Natija tartibi ORDER BY bilan beriladi. Saqlash yoki oldingi ko‘rsatish tartibi keyingi natijada kafolatlanmaydi.

## 8.6 SQL bilan data'ni o‘zgartirish

**INSERT** row qo‘shadi, **UPDATE** o‘zgartiradi, **DELETE** o‘chiradi. UPDATE va DELETE uchun WHERE sharti kerakli row'larni tanlaydi. Shartsiz barcha row'lar o‘zgarishi yoki o‘chishi mumkin.

**SQL namunasi: jihoz qo‘shish, sonini o‘zgartirish va o‘chirish. Joyi psql.**

```sql
INSERT INTO lesson_item (id, name, quantity, is_public)
VALUES (4, 'Mouse', 3, true);

UPDATE lesson_item SET quantity = 2 WHERE id = 4;

DELETE FROM lesson_item WHERE id = 4;
```

`INSERT` column va qiymatlarini beradi. `UPDATE` dagi `SET` yangi qiymatni, bu yerda Mouse sonini 3 dan 2 ga belgilaydi. `DELETE` shartga mos row'ni o‘chiradi. DBMS constraint va foydalanuvchi privilege'larini tekshiradi.

Application boshqaruv sahifasidagi qo‘shish va o‘zgartirishlarni SQL'ga aylantiradi. Ro‘yxat ko‘rish va ma’lumotni o‘zgartirish uchun har xil DB privilege kerak.

## 8.7 O‘zgarishlarni transaction'ga birlashtirish

### Bitta vazifada bir nechta SQL operation

Misolda application'ga aloqasi bo‘lmagan xayoliy `lesson_account` hisoblar table'i bor. `account_id` primary key, `balance` balans. Balans 0 yoki undan yuqori bo‘lishi shart.

| account_id | Hisob | balance |
| --- | --- | --- |
| 1 | A | 1000 |
| 2 | B | 500 |

A'dan B'ga 100 yuborish uchun A'dan 100 ayirib, B'ga 100 qo‘shing. A 900 bo‘lgandan keyin, B oshmasdan jarayon buzilsa, jami 1500 dan 1400 ga tushadi. Alohida commit bir tomonni saqlab qolishi mumkin.

**Transaction** bitta ishga tegishli DB operation'larini birlashtiradi va ularning hammasini commit yoki rollback qiladi. Transfer'da ikki balans update'i bir transaction ichida.

### BEGIN, COMMIT va ROLLBACK vazifalari

**SQL namunasi: bir connection'da ikkita update'ni bitta transfer sifatida commit qilish.**

```sql
BEGIN;
UPDATE lesson_account SET balance = balance - 100 WHERE account_id = 1;
UPDATE lesson_account SET balance = balance + 100 WHERE account_id = 2;
COMMIT;
```

`BEGIN` transaction'ni boshlaydi. Ikki `UPDATE` hali commit qilinmagan. Shu connection yangi qiymatni ko‘radi, boshqalari uncommitted balansni ko‘rmaydi. `COMMIT` muvaffaqiyatli bo‘lsa, A 900 va B 600 birga saqlanadi.

Xato yoki bekor qilishda `COMMIT` o‘rniga `ROLLBACK` bajaring. Transaction table o‘zgarishlari bekor bo‘ladi. A kamaygan bo‘lsa ham A 1000 va B 500 tiklanadi. Commit'dan oldin connection uzilsa, uning uncommitted o‘zgarishlari rollback qilinadi. [Transaction boshlash, commit va rollback](https://www.postgresql.org/docs/16/tutorial-transactions.html)

![Ikki update bir transaction'da. Muvaffaqiyatda COMMIT, ikkinchi SQL xatosida ROLLBACK.](../../assets/figures/ch08-fig04-transaction-uz.svg)

**8-4-rasm. Transfer update'larini birga commit yoki rollback qilish.** O‘ngda ikkinchi SQL xatosi; ROLLBACK oldingi A kamayishini ham bekor qiladi. Ramkadagi SQL bir connection'da bajariladi.

Muvaffaqiyatli `COMMIT` dan keyin `ROLLBACK` commit qilingan transfer'ni qaytarmaydi. Biznes qoidalariga mos yangi reverse transfer kerak bo‘lishi mumkin. DB rollback berilgan naqd pul yoki yuborilgan email'ni bekor qilmaydi.

PostgreSQL bitta SQL'ni ham transaction'da bajaradi. psql default autocommit holatida `BEGIN` siz har muvaffaqiyatli statement o‘zi commit bo‘ladi. Bir nechtasini birlashtirganda boshlanish va tugashni belgilang.

Qoldiqni kamaytirish va berish yozuvini qo‘shish bitta transaction bo‘lsa, yozuv xatosi qoldiqni ham bekor qiladi. Bu loyihalash misoli. Kursda berilgan application bu misolda nazarda tutilmagan.

## 8.8 Bitta data'ga bir vaqtda murojaat qilish

Bir necha SQL'ni transaction'ga qo‘shish barcha concurrency ziddiyatlarini o‘zi hal qilmaydi. Transfer'dan alohida misol: balans 1000, ikki connection har biri 700 yechmoqchi.

Application balansni o‘qib, o‘zi ayirib, natijani DB'ga yozsa, quyidagi tartib mumkin.

| Qadam | A connection | B connection |
| --- | --- | --- |
| 1 | 1000 balansni o‘qiydi | |
| 2 | | Shu 1000 balansni o‘qiydi |
| 3 | 700 ni ayirib 300 oladi | 700 ni ayirib 300 oladi |
| 4 | Balansni 300 qilib commit qiladi | |
| 5 | | Eski 1000 dan hisoblangan 300 ni yozib commit qiladi |

Balans 300 va 0 dan kam emas. Ikkala yechim muvaffaqiyatli deb olinsa, 1400 yechilib faqat 700 kamaygan bo‘ladi. Keyingi yozuv avvalgi ta’sirni yo‘qotsa, bu **lost update**.

B yozuvi A'dan keyin bo‘lishi yetmaydi. B'dagi 300 A commit'idan oldingi 1000 dan hisoblangan. O‘qish va qarorni ham muvofiqlashtiring yoki joriy balansni DB'da shartli yangilang.

Xuddi shunday, ikki amal qoldiqda bitta Monitor o‘qib, ikkalasi berishga qaror qilib 0 yozishi mumkin. Son manfiy emas, lekin bitta jihoz ikki marta berilgan hisoblanadi.

## 8.9 Ziddiyatli update'larni lock orqali muvofiqlashtirish

8.8 dagi ziddiyatlarni boshqarishda DBMS lock ishlatadi. Faqat yozishdagi lock eski balansdan hisoblangan natijani to‘xtatmaydi. Avval kutish, keyin shartli UPDATE va lock'dan keyin o‘qish, qaror, update'ni ko‘ramiz.

### Row'ni kim o‘zgartirayotganini nazorat qilish

**Lock** bitta data'ga ziddiyatli amallarni muvofiqlashtiradi. A row'ni update qilib transaction'ni tugatmaganida B o‘sha row'ni update qilsa, odatda A commit yoki rollback qilguncha kutadi. PostgreSQL `UPDATE` kerakli row lock'larni avtomatik oladi.

Faqat ziddiyatli ish kutadi; butun DB bitta navbatga tushmaydi. Boshqa row update'i parallel bajarilishi mumkin. Row update bilan row lock aloqasini ajrating. [PostgreSQL row lock](https://www.postgresql.org/docs/16/explicit-locking.html#LOCKING-ROWS)

### 1-usul. Balans sharti va ayirishni bitta UPDATE qilish

Eski misoldagi 300 ni yozish o‘rniga DB'ga quyidagi SQL yuborish mumkin.

```sql
UPDATE lesson_account
SET balance = balance - 700
WHERE account_id = 1 AND balance >= 700
RETURNING balance;
```

`balance >= 700` balans kamida 700 bo‘lishi sharti. `balance - 700` DB'dagi balansdan 700 ayiradi. `RETURNING balance` haqiqatan yangilangan row'ning yangi balansini beradi. [UPDATE va RETURNING](https://www.postgresql.org/docs/16/sql-update.html)

PostgreSQL default isolation level'da shu hisob uchun ikki SQL kelsa, birinchisi row'ni yangilayotganda ikkinchisi kutadi. Birinchi 300 ni commit qilgach, keyingi yangilangan row shartini qayta baholaydi. 300 < 700, row yangilanmaydi. [Raqobatli UPDATE'da shartni qayta tekshirish](https://www.postgresql.org/docs/16/transaction-iso.html#XACT-READ-COMMITTED)

Birinchi 300 beradi, ikkinchisi row qaytarmaydi va psql `UPDATE 0` ko‘rsatadi. **Application yangilangan row sonini tekshirib, 0 bo‘lsa muvaffaqiyat deb hisoblamaydi.** Shartga mos row yo‘qligi SQL xatosi emas.

Jihoz qoldig‘i uchun `quantity = quantity - 1` o‘zgarishi va `quantity >= 1` shartini bitta `UPDATE` ga qo‘shing. Berish yozuvi kerak bo‘lsa, update va insert'ni 8.7 dagi bitta transaction'ga birlashtiring.

### 2-usul. Row'ni lock qilib o‘qish, keyin qaror va update

Bir nechta qiymatni o‘qib application'da qaror qilish kerak bo‘lsa, yangilanadigan row'ni lock qilib o‘qing. Bu 1-usuldan alohida misol va balans yana 1000.

**SQL namunasi: balans tekshirilganda shu row'dagi raqobatli update'lar kutadi.**

```sql
BEGIN;
SELECT balance FROM lesson_account WHERE account_id = 1 FOR UPDATE;
```

`FOR UPDATE` tanlangan row'ni update uchun lock qiladi. A 1000 ni o‘qib lock'ni ushlaganda, B shu row'ni `FOR UPDATE` bilan o‘qishda kutadi. A 700 yechish mumkin deb, shu connection'da update va commit qiladi.

```sql
UPDATE lesson_account SET balance = balance - 700 WHERE account_id = 1;
COMMIT;
```

A commit qilgach lock ochiladi va B o‘qiydi. Default isolation level'da u yangi 300 ni oladi. B 700 yechmaydi va update'siz `ROLLBACK` bilan tugaydi.

![Ikki connection bitta hisob row'ini update uchun o‘qiydi. Ikkinchisi commit'ni kutib, balans 300 ni oladi.](../../assets/figures/ch08-fig05-row-lock-uz.svg)

**8-5-rasm. Lock qarorda ishlatiladigan balansni ham muvofiqlashtiradi.** Chap va o‘ngda bir Web server'dagi ikki DB connection. A avval lock olgan. Vaqt yuqoridan pastga, B A commit'idan keyin davom etadi.

Read, qaror va update ayni connection va transaction ichida bo‘lsin. O‘qishdan keyingi darhol commit keyingi qaror va update'ni himoyasiz qoldiradi. Faqat `BEGIN` bilan odatiy `SELECT` ishlatish `SELECT ... FOR UPDATE` dagi row lock'ni olmaydi.

### Kutish va deadlock

Lock uzoq ushlansa, shu row'ni yangilaydigan boshqa ish ham kutadi. Lock'dan keyin odamning ekrandagi input'ini kutish DB kutishini uzaytiradi. Update uchun amallarni qisqa tutib tez commit yoki rollback qiling.

Ikki amal bir-birining lock'ini kutsa, **deadlock** yuz beradi. A hisob 1'ni va B hisob 2'ni lock qilib, biri ikkinchisini kutishi mumkin. PostgreSQL buni aniqlab, bir transaction'ni xatoga chiqaradi va kutishni tugatadi.

Bir nechta row'ni bir xil tartibda, masalan ID o‘sishi bo‘yicha lock qilish xavfni kamaytiradi. Retry kerak bo‘lsa, bekor bo‘lgan butun transaction'ni qayta bajaring. [Deadlock va lock tartibi](https://www.postgresql.org/docs/16/explicit-locking.html#LOCKING-DEADLOCKS)

## 8.10 Data ko‘rinishi va DB kafolatlari

### Lock paytida oddiy read

PostgreSQL bir data'ning bir nechta versiyasini **MVCC** (Multiversion Concurrency Control) orqali boshqaradi. Odatiy `SELECT` ko‘rishga ruxsat etilgan committed versiyani o‘qiydi. Boshqa connection row update'i tugashini har gal kutmaydi. [MVCC yordamida concurrency control](https://www.postgresql.org/docs/16/mvcc-intro.html)

A 1000 ni 300 ga almashtirib hali commit qilmagan bo‘lsa, B ning odatiy `SELECT` so‘rovi 300 ni ko‘rmaydi. Default isolation'da o‘qish boshlanishidan oldin committed 1000 ko‘rinadi. 8.9 dagi `SELECT ... FOR UPDATE` esa kutadi.

### Isolation level va concurrency

**Isolation level** boshqa transaction o‘zgarishlari qachon ko‘rinishi va qanday ziddiyatlar mumkinligini belgilaydi. PostgreSQL default — **Read Committed**. Odatiy `SELECT` statement boshlanishida committed data'ni o‘qiydi. Ikki o‘qish orasida boshqa connection commit qilsa, bir transaction ichida ham natija o‘zgaradi.

Qattiqroq **Serializable** muvaffaqiyatli transaction'lar natijasini qandaydir ketma-ket bajarishga teng qiladi. Barcha amallar kelish tartibida ishlashi shart emas; ziddiyatda xato va butun transaction retry kerak bo‘lishi mumkin. Kafolatni retry loyihasi bilan birga tanlang. [Transaction isolation level'lari](https://www.postgresql.org/docs/16/transaction-iso.html)

### Transaction'ning to‘rt xususiyati

Transaction'ning to‘rt xususiyati birga **ACID** deyiladi. [PostgreSQL ACID lug‘ati](https://www.postgresql.org/docs/16/glossary.html#GLOSSARY-ACID)

| Xususiyat | Ma’nosi | Hisob misoli |
| --- | --- | --- |
| Atomicity | O‘zgarishlarning hammasi commit yoki rollback | Faqat yuboruvchi kamayishi saqlanmaydi |
| Consistency | Qoidalarga mos bir holatdan boshqasiga o‘tish | Balans shartlari va o‘tkazishdan oldin-keyin teng jami |
| Isolation | Ko‘rinish va ziddiyatlar tanlangan isolation level bilan boshqariladi | Uncommitted balansni boshqa connection ko‘rmaydi, raqobatli update boshqariladi |
| Durability | To‘g‘ri persistence sozlamalarida committed o‘zgarishlar nosozlikdan keyin saqlanadi | DBMS restart'i committed transfer'ni yo‘qotmaydi |

Constraint ruxsatli qiymatni, transaction birga commit qilinadigan doirani belgilaydi. Lock va versiyalar concurrency'ni muvofiqlashtiradi. Application row sonini tekshiradi, mablag‘ yetishmasligi va xato retry'ini boshqaradi. DBMS va application birga integrity'ni saqlaydi.

## 8.11 SQL kiritish joyi va DB ulanishi natijasi

Shell'dagi `psql` SQL client'ni ishga tushiradi. psql process shu kompyuterda ishlaydi, SELECT kabi SQL uning ichiga kiritiladi. Connection nomli psql prompt'ini OS shell prompt'idan ajrating.

psql'da `\conninfo` va `\q` kabi **metacommand** bor. `\conninfo` ulanish ma’lumotini, `\q` chiqishni beradi. SQL'dan farqli o‘laroq oxirgi nuqtali vergul kerak emas.

Application table'i hali bo‘lmasa ham, DB va joriy DB foydalanuvchisini tekshirish mumkin.

**Bajarish joyi: DB'ga ulangan psql ichida.**

```sql
SELECT current_database(), current_user;
SELECT 1;
```

Birinchi SQL joriy DB nomi va DB user'ini beradi. Ikkinchisi konstantani qaytaradi, table'siz ham SQL ishlashini tekshiradi. Ulanish bilan jihoz table'ini o‘qish privilege'i alohida.

Practice va Mission 3'da Web server'dan DB server'ga authentication bilan ulanish va SQL bajarish quriladi. 9-bobda ulanish va DB privilege'lari batafsil.

## Bob yakunidagi savollar

### 1-savol

PostgreSQL, alohida database va psql vazifalari qanday?

### 2-savol

Soni 6 bo‘lgan jihozlarning faqat nomi uchun SELECT, FROM va WHERE'da nima yoziladi?

### 3-savol

Nega primary key ekran qator raqami emas, yozuvni aniqlovchi qiymat?

### 4-savol

DB'ga ulanib SELECT 1 ishlasa, jihoz table'iga UPDATE ruxsati bormi?

### 5-savol

A kamayganidan keyin, B oshmasdan transfer buzildi. Nega ikkala update bir transaction'da bo‘lishi kerak?

### 6-savol

Ikkala connection 1000 ni o‘qib 700 ni ayirgach 300 yozadi. Nega yozish tartibi yetarli emas?

### 7-savol

Connection 1 hisob A row'ini FOR UPDATE bilan lock qildi. Default isolation'da ikkinchi connection'ning FOR UPDATE va oddiy SELECT o‘qishi qanday farqlanadi?

### 8-savol

Kamida 1 qoldiq bo‘lsa 1 ayiradigan UPDATE 0 row o‘zgartirdi. Application berishni muvaffaqiyat deb hisoblashi mumkinmi?

## Bob savollariga javoblar

### 1-savol

PostgreSQL DBMS, database boshqariladigan data majmuasi, psql ulanuvchi va SQL jo‘natuvchi client.

### 2-savol

SELECT'da name, FROM'da lesson_item va WHERE'da quantity = 6.

### 3-savol

Ko‘rinadigan joy filter va tartibga qarab o‘zgaradi. Primary key row'ni joyidan qat’i nazar yakka aniqlaydi.

### 4-savol

Yo‘q. Ulanish va konstantali SQL tekshirildi. Table mavjudligi va update privilege'i alohida talab qilinadi.

### 5-savol

Bitta tomon commit bo‘lsa jami o‘zgaradi. Bir transaction xatoda ROLLBACK orqali barcha o‘zgarishlarni bekor qiladi.

### 6-savol

Ikkinchi connection birinchi commit'dan oldingi 1000 dan hisoblagan 300 ni yozadi. 1400 yechilsa ham faqat 700 kamayadi. DB'da shartli update yoki row lock bilan birga read, qaror va update kerak.

### 7-savol

FOR UPDATE lock ochilguncha kutadi, keyin row'ni o‘qib lock qiladi. Oddiy SELECT row update lock sabab kutmaydi va ko‘rinadigan committed versiyani o‘qiydi, uncommitted data'ni emas.

### 8-savol

Yo‘q. Shartga mos row yangilanmadi, qoldiq ajratilmadi. 0 row SQL xatosi bo‘lishi shart emas. Natijani application row soni orqali ajratadi.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（M2）](../../../labs/docs/uz/m2.md) · **C8** · [Keyingi sahifa（C9）](09-postgresql-connections.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-11-30. Transaction, row lock, isolation, MVCC va shartli UPDATE PostgreSQL 16 rasmiy hujjatidan tekshirilgan. lesson_item va lesson_account topshiriq data'sidan alohida namuna table'lar. SQL va natijalar tushuntirish uchun.

- [PostgreSQL table va type'lari](https://www.postgresql.org/docs/16/tutorial-table.html)
- [SELECT](https://www.postgresql.org/docs/16/tutorial-select.html)
- [Constraint'lar](https://www.postgresql.org/docs/16/ddl-constraints.html)
- [Transaction'lar](https://www.postgresql.org/docs/16/tutorial-transactions.html)
- [Sequence'lar](https://www.postgresql.org/docs/16/functions-sequence.html)
- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [Dastur orqali PostgreSQL (Psycopg)](https://www.psycopg.org/psycopg3/docs/basic/usage.html)
- [UPDATE va RETURNING](https://www.postgresql.org/docs/16/sql-update.html)
- [Row lock va deadlock](https://www.postgresql.org/docs/16/explicit-locking.html)
- [Transaction isolation level'lari](https://www.postgresql.org/docs/16/transaction-iso.html)
- [MVCC](https://www.postgresql.org/docs/16/mvcc-intro.html)
- [ACID va transaction xususiyatlari](https://www.postgresql.org/docs/16/glossary.html#GLOSSARY-ACID)
