# 9-bob. DB security sozlamalari

<!-- jdu:top:start -->
[日本語](../ja/09-postgresql-connections.md) · **O‘zbekcha** · [Русский](../ru/09-postgresql-connections.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Jihozlar application'i Web server'dan DB'ga ulanadi va o‘qish, qo‘shish yoki o‘zgartirish SQL'ini yuboradi. Kim ulanishi va qaysi data uchun qaysi amalni bajarishi mumkinligini belgilash kerak.

PostgreSQL 16 security sozlamalarini o‘rganamiz. Avval DB, schema va table, keyin OS foydalanuvchisi, DB role, owner va privilege'larni ajratamiz. So‘ng Web server access configuration'i, uni qo‘llash va ulanishni tekshirishga o‘tamiz.

## 9.1 PostgreSQL'dagi DB, schema va table

### Privilege beriladigan obyektlarni tashqaridan ichkariga o‘qish

**DB server** — Ubuntu OS ishlaydigan kompyuter. Ichida DBMS **PostgreSQL** process sifatida ishlaydi va client yuborgan SQL'ni bajaradi.

PostgreSQL bir yoki bir nechta **database**'ni boshqaradi. Practice uchun `jdu_catalog_practice`, Mission uchun `jdu_catalog` ishlatiladi. Ulanishda DB nomi tanlanadi va uning data'si bilan ishlanadi.

**Schema** DB ichida table nomlarini tartiblovchi bo‘lim. Masalan, `public` schema'sida jihozlar `catalog_item` table'i bo‘lishi mumkin. Har table'da C8 dagi row va column'larda data yoziladi. [DB, schema va table](https://www.postgresql.org/docs/16/ddl-schemas.html)

![Ubuntu'dagi PostgreSQL Practice va Mission DB'larini boshqaradi. Har bir public schema'da jihoz table'i va boshqaruv amallari yozuvi bor.](../../assets/figures/ch09-fig01-objects-uz.svg)

**9-1-rasm. DB server, PostgreSQL, DB, schema va table.** Table'lar tayyorlangach, asosiy ikki table ko‘rsatilgan. `public.catalog_item` — public schema'dagi catalog_item table'i. public bo‘lim nomi. Network access 9.4 dan boshlab.

DB'ga ulanish, schema ishlatish va table o‘qish turli obyektlarda sozlanadi. 9.3 uch privilege doirasini tushuntiradi. Owner yoki privilege belgilaganda DB, schema va table'ni aniq ajrating.

### Lab'dagi 16/main ma’nosi

**Database cluster** — PostgreSQL boshqaradigan database'lar guruhi hamda ularga umumiy DB role'lar kabi obyektlar. 9-1 dagi ikki DB bitta cluster'da.

Ubuntu'da PostgreSQL 16 cluster nomi `main`. `pg_lsclusters` versiya 16, nom main, port, holat va data path'ni ko‘rsatadi. `16/main` shu juftlikni bildiradi.

OS'da PostgreSQL'ni boshlovchi va to‘xtatuvchi service `postgresql@16-main`. Service va fayl yo‘llaridagi 16 va main shu cluster'ni tanlaydi.

## 9.2 OS foydalanuvchisi va DB role

### 1. Ubuntu boshqaradigan OS foydalanuvchilari

OS foydalanuvchisi fayl va process'lar uchun amal huquqlarini belgilaydi. DB server configuration'ini tahrirlash va service restart ham OS amallari.

| OS foydalanuvchisi | Server'dagi vazifasi |
| --- | --- |
| `ssm-user` | Session Manager terminal'ida ishlaydi, ruxsat etilgan boshqaruv amallarida sudo ishlatadi |
| `root` | Fayl tahrirlash va service boshqaruvi kabi keng OS huquqlari |
| `postgres` | PostgreSQL process'ini ishga tushiradi, data file'lari bilan ishlaydi |

### 2. PostgreSQL boshqaradigan DB role'lar

**DB role** — PostgreSQL'da ulanish va data privilege'lari uchun birlik. Login attribute'i bor role DB foydalanuvchisi sifatida ishlatiladi. Role'lar cluster'da umumiy, har DB uchun ruxsatlar alohida. [DB role'lar](https://www.postgresql.org/docs/16/database-roles.html)

| DB role | PostgreSQL'dagi vazifasi |
| --- | --- |
| `postgres` | DB va role yaratish, privilege sozlash uchun boshqaruv role'i |
| `catalog_practice_app` | Practice DB'siga ulanadigan application role'i |
| `catalog_app` | Mission DB'siga ulanadigan application role'i |

![OS foydalanuvchilari va DB role'lar alohida. PostgreSQL process'i OS postgres huquqlari bilan ishlaydi.](../../assets/figures/ch09-fig02-identities-uz.svg)

**9-2-rasm. OS foydalanuvchilari va DB role'lar qayerda boshqariladi.** OS postgres va DB postgres bir nomli alohida identifikatorlar. Birinchisi OS fayl va process, ikkinchisi PostgreSQL privilege'i uchun.

Web server OS foydalanuvchisi `ssm-user` psql'ni ishga tushirib `-U catalog_practice_app` bilan ulansa, SQL catalog_practice_app DB role'ida bajariladi. Web server OS foydalanuvchisini DB server'da yaratish shart emas.

### LOGIN va SUPERUSER role attribute'lari

`LOGIN` va `SUPERUSER` DB role **attribute** nomlari. Ular foydalanuvchi nomlari emas. [Role attribute'lari](https://www.postgresql.org/docs/16/role-attributes.html)

- **LOGIN / NOLOGIN.** Role nomi bilan DB'ga bevosita kirish mumkinligini belgilaydi. LOGIN bo‘lsa ham authentication va DB shartlari bajariladi.
- **SUPERUSER / NOSUPERUSER.** PostgreSQL'dagi privilege tekshiruvlarini, login'dan tashqari, chetlab o‘ta oladigan administratorni belgilaydi. Application NOSUPERUSER va faqat zarur privilege'larni oladi.

Quyidagi SQL qismi role uchun ikki attribute'ni belgilaydi.

```sql
CREATE ROLE catalog_practice_app LOGIN NOSUPERUSER;
```

catalog_practice_app role'i yaratiladi, shu nom bilan kirishga ruxsat bor, DB superuser huquqi berilmaydi.

`CREATE ROLE` da ikkala attribute yozilmasa, default NOLOGIN va NOSUPERUSER. `CREATE USER` yozuvi LOGIN'ni o‘z ichiga oladi. Role nomini attribute'dan ajrating.

Application sahifasiga kiruvchi odam ham DB role'dan alohida. Odam sahifada amal bajarganda, application DB'ga o‘z sozlangan role'i bilan ulanadi.

## 9.3 DB role ownership'i va operation privilege'lari

### Har DB obyektining owner'i

DB, schema va table uchun **owner DB role** ro‘yxatga olinadi. Owner tuzilmani o‘zgartirish yoki obyektni o‘chirish kabi amallarni bajaradi. Odatda yaratuvchi role owner bo‘ladi. [Owner va privilege'lar](https://www.postgresql.org/docs/16/ddl-priv.html)

Bu OS fayl ownership'idan alohida. DB, schema va table har biri owner'ga ega. DB va ichidagi table owner'lari turli role bo‘lishi mumkin.

Practice DB va public schema owner'i `catalog_practice_setup`. Keyingi table'lar ham shu role bilan tayyorlanadi. Application `catalog_practice_app` orqali ulanib, faqat kerakli privilege'larni oladi.

### Web application sozlangan DB role bilan ulanadi

Application uchun server manzili, DB nomi, role va password sozlanadi. PostgreSQL shu role credential'ini tekshiradi hamda SQL privilege'larini baholaydi.

Application process'ining OS foydalanuvchisi boshqa. Web server'da u `catalog` sifatida ishlaydi, DB'ga application role'i bilan ulanadi. DB server ulanishda client OS foydalanuvchisiga o‘tmaydi.

![catalog OS foydalanuvchisi application'ni ishlatadi. U catalog_practice_app role'ida ulanadi. PostgreSQL privilege'ni tekshiradi. catalog_practice_setup table owner'i.](../../assets/figures/ch09-fig03-owner-privileges-uz.svg)

**9-3-rasm. Application process'i, DB role va table owner.** SQL privilege'i DB ulanish role'i bo‘yicha tekshiriladi. Table owner bo‘lish va uni o‘qishga ruxsat olish alohida.

### Boshqa role'larga zarur amallarni berish

**GRANT** privilege beradi, **REVOKE** olib tashlaydi. Owner bo‘lmagan role'ga ham table o‘qish, row qo‘shish yoki o‘zgartirish ruxsatlari beriladi.

DB'ga ulanib table o‘qishda uch obyektni ajrating.

- **DB uchun CONNECT.** Belgilangan database'ga ulanish.
- **Schema uchun USAGE.** Schema ichidagi table va boshqa obyektlarga murojaat qilish.
- **Table uchun SELECT.** Table data'sini o‘qish.

**SQL misoli: 9-1 dagi tayyor jihoz table'i uchun o‘qish privilege'lari.**

```sql
GRANT CONNECT ON DATABASE jdu_catalog_practice TO catalog_practice_app;
GRANT USAGE ON SCHEMA public TO catalog_practice_app;
GRANT SELECT ON TABLE public.catalog_item TO catalog_practice_app;
```

Avval DB, keyin schema, oxirida table. O‘qish ruxsati catalog_practice_app'ni owner qilmaydi. Qo‘shish va o‘zgartirishga INSERT va UPDATE kabi qo‘shimcha privilege'lar kerak. [GRANT obyektlari va privilege'lari](https://www.postgresql.org/docs/16/sql-grant.html)

GRANT oldingi privilege'larni olib tashlamaydi. Faqat read uchun mavjud grant'larni tekshirib REVOKE bilan cheklang. Application privilege loyihasi 12-bobda.

## 9.4 Web server ulanishi va SQL qayerda cheklanadi?

Nom orqali Web server ichki DNS'dan DB IP'si `10.20.2.20` ni oladi. Practice nomi `practice-db.lab.test`, Mission nomi `db.lab.test`. Keyin TCP orqali DB 5432'ga ulanadi.

Aloqa bir necha joyda nazorat qilinadi. 9-4-rasmdagi ①–④ ga qarang.

![Web–DB sxemasida AWS SG, PostgreSQL tinglashi, HBA authentication va DB/schema/table privilege tekshiruvlari strelka bilan ko‘rsatilgan.](../../assets/figures/ch09-fig04-security-uz.svg)

**9-4-rasm. Security tekshiruvlari joyi.** Strelkalar nazorat qilinadigan chegara yoki obyektni ko‘rsatadi. ① AWS'da, ②–④ DB server PostgreSQL'ida.

### ① SG'da server'lar orasidagi traffic cheklovi

DB SG'sida Web server'dan DB 5432'ga traffic ruxsat etiladi. Bu AWS network sozlamasi. SQL qaysi role bilan bajarilishini PostgreSQL hal qiladi.

### ② PostgreSQL tinglaydigan IP va port

PostgreSQL `10.20.2.20` ning 5432-port'ini tinglaydi. `listen_addresses` DB server'ning tinglash IP'si, `port` port'ini belgilaydi. Ulanadigan Web server IP'si ③ da. [Tinglash sozlamasi](https://www.postgresql.org/docs/16/runtime-config-connection.html)

### ③ Source, DB va role asosida authentication

PostgreSQL source IP, DB va role'ni `pg_hba.conf` qoidalari bilan solishtiradi. Mos qoida password kabi authentication usulini belgilaydi. Ruxsatsiz yoki authentication xatoli ulanish rad etiladi.

### ④ DB, schema va table privilege'larini tekshirish

PostgreSQL DB uchun CONNECT va SQL ishlatadigan schema/table privilege'larini tekshiradi. To‘g‘ri password table SELECT'ini o‘zi bermaydi.

① AWS'da, ②–③ keyingi PostgreSQL configuration file'larida, ④ 9.3 dagi GRANT va REVOKE bilan. Hammasi birga Web server'ga kerakli DB va amallarni ochadi.

## 9.5 PostgreSQL configuration file'larini tahrirlash va qo‘llash

9.4 nazorat joylarini ko‘rsatdi. Bu yerda ② tinglash va ③ authentication'ni qaysi faylga yozish va qo‘llashni o‘rganamiz.

Fayllar DB server'da. Ularni **PostgreSQL** o‘qib ishlatadi. OS boshqaruv command'lari fayl tahriri yoki PostgreSQL restart'i uchun.

| Configuration file | Vazifasi | 9-4-rasm |
| --- | --- | --- |
| `postgresql.conf` | PostgreSQL sozlamalari, jumladan listen IP, port va password ma’lumotini saqlash usuli | ② tinglash |
| `pg_hba.conf` | Connection turi, source, DB va role asosidagi ruxsat va authentication | ③ shart va authentication |

### PostgreSQL tinglashini postgresql.conf'da sozlash

Lab fayli `/etc/postgresql/16/main/postgresql.conf`. Quyidagi configuration misolini ko‘ring.

```text
listen_addresses = '10.20.2.20'
port = 5432
password_encryption = 'scram-sha-256'
```

Dastlabki ikki qator DB private IP va port'ni belgilaydi. Oxirgi qator yangi password ma’lumotining saqlash usulini tanlaydi. Mavjud password ma’lumoti faqat shu qator bilan avtomatik o‘zgarmaydi.

### Ulanish shartlari va authentication'ni pg_hba.conf'da yozish

Lab fayli `/etc/postgresql/16/main/pg_hba.conf`. HBA — **Host-Based Authentication**, ulanuvchi tomon authentication'ini boshqaradi.

Quyida P3'da Web server'dan application role'i bilan ulanish uchun ishlatiladigan qator bor.

```text
host jdu_catalog_practice catalog_practice_app 10.20.1.20/32 scram-sha-256
```

Chapdan o‘ngga o‘qing.

- `host` — TCP/IP ulanishi.
- `jdu_catalog_practice` — ruxsat etilgan DB nomi.
- `catalog_practice_app` — ulanadigan DB role.
- `10.20.1.20/32` — yagona Web server source IP'si.
- `scram-sha-256` — password authentication usuli.

`listen_addresses` dagi `10.20.2.20` DB server'ning o‘z IP'si. HBA'dagi `10.20.1.20/32` ulanadigan Web server IP'si. Qaysi server nazarda tutilganini ajrating.

HBA yuqoridan o‘qilib, **birinchi mos shartli qator** ishlatiladi. Authentication muvaffaqiyatsiz bo‘lsa, ulanish shu yerda rad etiladi va keyingi qator sinalmaydi. Mos qoida bo‘lmasa yoki usul `reject` bo‘lsa ham ulanish rad etiladi. [HBA qoidalarini moslash](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)

DB server ichidagi boshqaruv ulanishi uchun bunday qator ishlatiladi.

```text
local all postgres peer
```

`local` shu DB server'dagi Unix-domain socket'ni tanlaydi. `peer` OS bergan foydalanuvchi nomini tekshiradi. OS postgres psql'ni ishga tushirib DB postgres role'ida ulanadi. Bir xil nom aynan shu qoida orqali moslanadi. Web server TCP ulanishida yuqoridagi host va password ishlatiladi. [peer authentication](https://www.postgresql.org/docs/16/auth-peer.html)

### Saqlangan configuration'ni PostgreSQL'ga qayta o‘qitish

Faylni tahrirlash va saqlash bilan ishlayotgan PostgreSQL'ning qayta o‘qishi alohida. `listen_addresses` va `port` restart orqali qo‘llanadi.

**Bajarish joyi: DB server OS terminal'i.**

```bash
sudo systemctl restart postgresql@16-main
systemctl is-active postgresql@16-main
```

Birinchi qator systemd orqali PostgreSQL'ni restart qiladi. Yangi process fayllarni o‘qib, masalan, yangi tinglash sozlamasini ishlatadi. Keyingi qator `active` holatini tekshiradi.

Faqat HBA o‘zgarganda service to‘xtamasdan `sudo systemctl reload postgresql@16-main` bilan reload mumkin. P3 tinglashni ham o‘zgartiradi, shuning uchun ikkisini saqlab restart qilinadi. [Configuration reload va restart talablari](https://www.postgresql.org/docs/16/config-setting.html)

### Web server'dan DB manzili va role'ni tekshirish

Configuration qo‘llangach Web server'da psql ishga tushirib, belgilangan manzil, DB va role bilan ulaning.

**Bajarish joyi: Web server OS terminal'i.**

```bash
psql -h practice-db.lab.test -p 5432 \
  -U catalog_practice_app -d jdu_catalog_practice -W
```

`-h` manzil, `-p` port, `-U` DB role, `-d` DB nomini belgilaydi. `-W` password kiritishni so‘raydi. Terilgan belgilar ekranda chiqmaydi.

**Bajarish joyi: ulangandan keyin psql ichida.**

```sql
SELECT current_database(), current_user;
```

**Misol: Practice DB'si va role'i bilan ulanish.**

```text
   current_database   |     current_user
----------------------+----------------------
 jdu_catalog_practice | catalog_practice_app
(1 row)
```

Natija joriy DB va SQL bajarayotgan role'ni ko‘rsatadi. Bu OS foydalanuvchisi yoki application login'i emas. Mission'da DB `jdu_catalog`, role `catalog_app`.

## Bob yakunidagi savollar

### 1-savol

public schema va catalog_item table'i qanday bog‘langan?

### 2-savol

OS postgres va DB postgres qaysi huquqlarni boshqaradi?

### 3-savol

LOGIN va SUPERUSER foydalanuvchi nomlarimi? LOGIN'li application role'iga SUPERUSER kerakmi?

### 4-savol

Application jihozlar table'ini o‘qishi uchun role shu table owner'i bo‘lishi shartmi?

### 5-savol

listen_addresses 10.20.2.20 va HBA 10.20.1.20/32 qaysi server'lar IP'si? Fayllarni qaysi software o‘qib ulanishni boshqaradi?

### 6-savol

Birinchi mos HBA qatorida password xato bo‘ldi. Quyi qator sinovdan o‘tadimi? To‘g‘ri password barcha table uchun UPDATE beradimi?

## Bob savollariga javoblar

### 1-savol

Schema table va boshqa obyekt nomlari uchun bo‘lim. catalog_item public ichida. Uni public.catalog_item bilan belgilang.

### 2-savol

OS foydalanuvchisi Ubuntu fayl va process huquqlari uchun. DB role PostgreSQL DB va table privilege'lari uchun. Nom bir xil bo‘lsa ham alohida boshqariladi.

### 3-savol

Ikkalasi role attribute'i. LOGIN shu nom bilan bevosita ulanish uchun. SUPERUSER kerak emas. Application NOSUPERUSER va alohida kerakli privilege'larni oladi.

### 4-savol

Owner bo‘lish shart emas. DB CONNECT, schema USAGE va table SELECT kabi privilege'larni bering. O‘qish huquqi tuzilmani o‘zgartira oladigan owner huquqidan farq qiladi.

### 5-savol

10.20.2.20 — tinglovchi DB server, 10.20.1.20/32 — ulanadigan bitta Web server. PostgreSQL bu fayllarni o‘qiydi. OS boshqaruv command'i, masalan restart, qayta yuklatadi.

### 6-savol

Keyingi qatorlar sinalmaydi. Authentication o'tgach amallar role privilege'lariga bog‘liq. UPDATE ruxsatisiz table yangilanmaydi.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（C8）](08-databases-and-sql.md) · **C9** · [Keyingi sahifa（P3）](../../../labs/docs/uz/p3.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-11-30. Misollar P3/M3 va application konfiguratsiyasi hamda SQL bilan solishtirilgan. Sxema va privilege'lar keyin table'lar tayyorlangan holatni ham ko‘rsatadi. Natijalar tushuntirish uchun namuna, ushbu tahrirda server'dan olingan chiqish emas.

- [DB, schema va table](https://www.postgresql.org/docs/16/ddl-schemas.html)
- [DB role'lar](https://www.postgresql.org/docs/16/database-roles.html)
- [Role attribute'lari](https://www.postgresql.org/docs/16/role-attributes.html)
- [Owner va privilege'lar](https://www.postgresql.org/docs/16/ddl-priv.html)
- [GRANT](https://www.postgresql.org/docs/16/sql-grant.html)
- [Tinglash sozlamasi](https://www.postgresql.org/docs/16/runtime-config-connection.html)
- [HBA](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)
- [peer authentication](https://www.postgresql.org/docs/16/auth-peer.html)
- [Configuration yuklash](https://www.postgresql.org/docs/16/config-setting.html)
- [psql](https://www.postgresql.org/docs/16/app-psql.html)
- [Practice P3](../../../labs/docs/uz/p3.md)
