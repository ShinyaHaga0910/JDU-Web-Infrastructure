# 11-bob. Tayyor ilovani joylashtirish va dastlabki sozlash

## Bu bobda nimalarni o‘rganamiz

Jihozlar ilovasi ishlashi uchun dasturni Web serverga ko‘chirgach, uning ish muhitini tayyorlash kerak. Ilova DB manzilini bilmasa, ro‘yxatni ololmaydi. Ulanish mavjud bo‘lsa ham, jadval yoki huquqlar yetishmasa, jihoz qo‘shib yoki o‘zgartirib bo‘lmaydi.

Sozlamalar OS va ilovaga qaysi dasturdan foydalanish, ma’lumotni qayerdan olish va qaysi huquqlar bilan ishlashni bildiradi. Shu sabab ishga tushmayotgan ilova bilan ishlayotgan, ammo DB ga ulanmayotgan ilovada turli joylar tekshiriladi.

10-bobda brauzer, Nginx, Gunicorn, ilova va DB birga qanday ishlashini ko‘rdik. Bu bobda ularni tayyorlashdan maqsadni va sabablarni tushuntiramiz. P4 va M4 da tayyor ilovani DB bilan ishlaydigan qilib sozlaysiz.

## 11.1 Kod, bog‘liqliklar, sozlamalar va ma’lumotlar

Jihoz miqdorini 4 dan 6 ga o‘zgartirish uchun DB dagi qiymat yangilanadi. Mashq DB sidan topshiriq DB siga o‘tish uchun ilovaning ulanish sozlamasi o‘zgaradi. Ikkala holatda ham ro‘yxatni tuzadigan kod o‘zgarmaydi. Qaysi qismga murojaat qilish maqsadga bog‘liq.

![Kod, Python muhiti va ulanish sozlamalari Web serverda, jihoz yozuvlari esa DB serverda saqlanadi.](../../assets/figures/ch11-fig01-placement-uz.svg)

**11-1-rasm.** Kod, Python muhiti va ulanish sozlamalari Web serverda, jihoz yozuvlari esa DB serverda saqlanadi.

**Kod** ro‘yxat olish va saqlash kabi amallarni yozadi. **Bog‘liq paketlar** — Django va DB ulanish kutubxonasi kabi kod ishlatadigan komponentlar. **Sozlamalar** — ulanish manzili va ishlash vaqtida kerakli qiymatlar. **Ma’lumotlar** — DB da saqlangan jihoz va administrator yozuvlari.

Ularni ajratish orqali bir xil kod bilan boshqa DB ga ulanish va boshqa jihozlarni saqlash mumkin. Parol alohida saqlanadi, shunda umumiy dasturda maxfiy qiymat bo‘lmaydi.

| Qism | Bu muhitda qayerda saqlanadi |
| --- | --- |
| Tayyor ilova kodi | Web serverdagi /opt/jdu-catalog/app |
| Python muhiti va bog‘liqliklar | Web serverdagi /opt/jdu-catalog/venv |
| Ilovaning maxfiy sozlamalari | Web serverdagi /etc/jdu-catalog/app.env kabi fayllar |
| Uzatiladigan CSS va boshqa statik resurslar | Web serverdagi /var/lib/jdu-catalog/static |
| Jihozlar va boshqa DB ma’lumotlari | DB serverda PostgreSQL boshqaradigan baza |

## 11.2 Ilova uchun alohida Python muhiti

Tayyor kod Django va DB kutubxonasi funksiyalarini chaqiradi. Shuning uchun kod bilan birga kerakli paketlar ham o‘rnatiladi. Paket yetishmasa, shu funksiya chaqirilganda xato chiqib, amal to‘xtaydi.

![Ichki serverdagi paketlar Web terminalida tayyorlanadi va pip orqali ilovaning venv muhitiga o‘rnatiladi.](../../assets/figures/ch11-fig02-python-environment-uz.svg)

**11-2-rasm.** Ichki serverdagi paketlar Web terminalida tayyorlanadi va pip orqali ilovaning venv muhitiga o‘rnatiladi.

Paket versiyalarining imkoniyatlari va ishlashi farqlanishi mumkin. Tayyor kodga mos versiyalarni tanlash va ularni OS hamda boshqa ilovalar paketlaridan ajratish qulay. **venv** shu Web serverda alohida katalog sifatida Python muhiti yaratadi. [Python venv](https://docs.python.org/3/library/venv.html)

`/opt/jdu-catalog/venv` ichida venv yaratiladi. Ichki paket serveridan belgilangan versiyalar o‘rnatiladi. Django va Gunicorn ham shu muhitda bo‘ladi.

Dastlabki tayyorgarlik `/opt/jdu-catalog/venv/bin/python` orqali, xizmat esa shu venv ichidagi Gunicorn orqali ishga tushadi. Fayl yo‘lini aniq belgilash ikkala bosqichda ham bir xil paketlarni ishlatishga imkon beradi.

## 11.3 Ilovani boshqarish va ishga tushirish huquqlarini ajratish

Web ilova brauzerdan kirgan qiymatlarni qayta ishlaydi. OS jarayoni sifatida u ishga tushirgan foydalanuvchining huquqlariga ega. Root nomidan ishga tushirish ilovaga butun OS ni o‘zgartirish imkonini berardi.

![Kod va venv ni root boshqaradi. catalog ularni o‘qib ishga tushiradi va statik fayllar katalogiga yoza oladi.](../../assets/figures/ch11-fig03-os-users-uz.svg)

**11-3-rasm.** Kod va venv ni root boshqaradi. catalog ularni o‘qib ishga tushiradi va statik fayllar katalogiga yoza oladi.

Ro‘yxat chiqarish va miqdorni DB ga yozish uchun bunday huquqlar kerak emas. Ilova kodni o‘qib bajara oladigan maxsus **catalog** OS foydalanuvchisi nomidan ishlaydi.

Kod va venv ni root boshqaradi. Catalog ularni erkin o‘zgartira olmaydi. Bajarish va tahrirlash huquqlari ajratilganda, ilovadagi nosozlik orqali keyingi ishga tushishda ishlatiladigan kod yoki paketlar o‘zgartirilishidan himoyalanadi.

OS administratori fayl va sozlamalarni tayyorlaydi, ilova esa kerakli huquqlar bilan ishlaydi. Catalog OS jarayonini ishga tushiradi. Ilova administratori boshqaruv sahifasiga boshqa hisob bilan kiradi.

## 11.4 Ilovaning DB ga ulanish sozlamalari

Ilova ma’lumotlarni DB server orqali o‘qiydi va yozadi. Web serverdagi sozlamada manzil, foydalaniladigan baza va ulanishdan keyingi huquqlar ko‘rsatiladi.

![systemd Web serverdagi app.env faylini o‘qib, sozlamalarni ilovaga beradi. Ilova shu sozlamalar bilan DB serverga ulanadi.](../../assets/figures/ch11-fig04-database-connection-uz.svg)

**11-4-rasm.** systemd Web serverdagi app.env faylini o‘qib, sozlamalarni ilovaga beradi. Ilova shu sozlamalar bilan DB serverga ulanadi.

8-bobda ko‘rganimizdek, bitta PostgreSQL bir nechta bazani boshqarishi mumkin. Server nomi mashq yoki topshiriq bazasini tanlamaydi. Bir bazada ham bajariladigan amallar DB roliga bog‘liq.

| Sozlama | Vazifasi |
| --- | --- |
| DB_HOST | DB server manzili: db.lab.test |
| DB_PORT | PostgreSQL qabul porti: 5432 |
| DB_NAME | PostgreSQL boshqaradigan qaysi bazani ishlatish |
| DB_USER | Amallarni qaysi DB roli huquqi bilan bajarish |
| DB_PASSWORD | Shu rol autentifikatsiyasi uchun parol |

Mashq bajarilayotganda topshiriq DB si tanlansa, boshqa jihozlar o‘qilishi yoki boshqa joyga yozilishi mumkin. Server nomi, DB nomi va DB roli birgalikda ma’lumot va ruxsatlarni tanlaydi.

Hamma o‘qiy oladigan fayldagi parol nomaqbul ulanish uchun ishlatilishi mumkin. Sozlama egasi root bo‘lgan, huquqi `0600` oddiy faylda saqlanadi. Faqat root uni o‘qiydi va yozadi.

Systemd tizim boshqaruvchisi `EnvironmentFile` da ko‘rsatilgan sozlamalarni o‘qib, **muhit o‘zgaruvchilari** sifatida ilova jarayoniga uzatadi. Jarayon qiymatga nom bilan murojaat qiladi. Catalog ga faylni bevosita o‘qish huquqini berish shart emas. [Systemd ish muhiti](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)

Dastlabki tayyorgarlik yordamchisi ham sozlamani boshqaruv huquqi bilan o‘qiydi va kerakli qiymatlarni uzatib, ruxsat etilgan amalni catalog huquqi bilan bajaradi. Ikkala holatda ham jarayon autentifikatsiya qiymatlarini oladi va maxfiy fayl himoyalanadi.

Sozlama tekshiruvi natijasi, fayl egasi va huquqlariga qarang. Maxfiy qiymatlarni to‘liq ekranga chiqarmang. DB, RDP va ilova administratori parollari turli kirishlar uchun ishlatiladi.

## 11.5 Jadvallar, boshlang‘ich ma’lumot va ilova administratori

Faqat ulanishning o‘zi yetarli emas. Ilovaga nom va miqdor kabi ustunlar hamda ularga mos jadvallar kerak. DB ichida ilova kutadigan tuzilma yaratiladi.

![Buyruqlar Web terminalida bajariladi. Jadvallar, namuna yozuvlari va administrator hisobi DB serverda yaratiladi.](../../assets/figures/ch11-fig05-database-initialization-uz.svg)

**11-5-rasm.** Buyruqlar Web terminalida bajariladi. Jadvallar, namuna yozuvlari va administrator hisobi DB serverda yaratiladi.

**Migratsiya** tayyor ta’rif bo‘yicha jadval kabi tuzilmalarni DB ga qo‘llaydi. Bu yerda kodga mos ta’riflar berilgan. Tayyorlash amali Web serverda boshlanib, sozlash roli bilan DB serverga ulanadi. [Django migratsiyalari](https://docs.djangoproject.com/en/5.2/topics/migrations/)

Jadvallar tayyorlangach, ular to‘ldiriladi.

- **Seed orqali boshlang‘ich ma’lumot.** Ro‘yxatda darhol ma’lumot chiqishi uchun tayyor, to‘qima jihozlar kiritiladi.
- **Ilova administratori.** Jihoz qo‘shadigan va o‘zgartiradigan mas’ul xodim ro‘yxatga olinadi. Hisob ma’lumotlari DB da saqlanadi, kirish va huquqlarni tekshirishda ishlatiladi.

Keyingi ishga tushishlarda saqlangan jihoz va administratorlar ishlatiladi. Har safar DB boshlang‘ich holatga qaytarilmaydi, bir xil yozuvlar qayta yaratilmaydi. Yordamchi amal mavjud holatni topsa, saqlangan ma’lumotlar hisobga olinadi.

## 11.6 Tayyorlash va odatiy ishlash uchun DB rollari

Dastlab jadval yaratish huquqi kerak. Kundalik ishlashda ro‘yxat uchun qatorlar o‘qiladi, boshqaruv sahifasi esa qatorlarni qo‘shadi va o‘zgartiradi. Kerakli amallar turlicha.

![Tayyorlashda shu DB ga setup roli, odatiy ishda esa app roli bilan ulaniladi.](../../assets/figures/ch11-fig06-database-roles-uz.svg)

**11-6-rasm.** Tayyorlashda shu DB ga setup roli, odatiy ishda esa app roli bilan ulaniladi.

Miqdorni o‘zgartiradigan ilova jadvalni ham o‘chira olsa, nosozlik yoki noto‘g‘ri foydalanish ta’siri kattalashadi. Tuzilmani yaratadigan sozlash roli va odatiy o‘qish-yozish roli ajratiladi.

Jadvallar tayyorlangach, odatiy rolga jihozlar uchun SELECT, INSERT, UPDATE va DELETE, yordamchi jadvallar uchun kerakli amallar hamda zarur sequence’lar uchun USAGE beriladi. Muvaffaqiyatli autentifikatsiya ulanish imkonini beradi. Har bir amal uchun tegishli ruxsat ham kerak.

Xizmat ishga tushganda DB_USER orqali odatiy rolni oladi. Huquq yetishmasa, rolni owner yoki superuser qilish o‘rniga qaysi obyektda qaysi amal kerakligini aniqlang. Sozlash ulanishini tugatish 12-bobda ko‘rsatiladi.

## 11.7 Systemd ishga tushirish va Nginx sozlamasini moslash

Foydalanuvchi sahifani ochganda ishlov berish uchun Gunicorn ishga tushib, so‘rov kutishi kerak. Bunda OS foydalanuvchisi, kod, Python muhiti va DB sozlamalari tanlanadi. Systemd ularni yozib, jarayonni xizmat sifatida boshqaradi.

![Web serverdagi systemd unit faylini o‘qiydi va Gunicorn ni ko‘rsatilgan sozlamalar bilan ishga tushiradi.](../../assets/figures/ch11-fig07-systemd-service-uz.svg)

**11-7-rasm.** Web serverdagi systemd unit faylini o‘qiydi va Gunicorn ni ko‘rsatilgan sozlamalar bilan ishga tushiradi.

**Unit fayli** systemd ga xizmatni qanday ishga tushirishni aytadi. `jdu-catalog.service` ishga tushirish va qayta ishga tushirish shartlarini saqlaydi. Avtomatik start yoqilsa, Ubuntu yuklangach ilova ham ishga tushadi.

**Berilgan unit faylidan misol.**

```ini
User=catalog
WorkingDirectory=/opt/jdu-catalog/app
EnvironmentFile=/etc/jdu-catalog/app.env
```

`User` OS foydalanuvchisini, `WorkingDirectory` ish katalogini, `EnvironmentFile` kerakli qiymatlar faylini belgilaydi. Ular oldin tayyorlangan foydalanuvchi, kod manzili va DB sozlamalariga mos. `ExecStart` venv ichidagi Gunicorn bilan ilovani ishga tushirib, `127.0.0.1:8000` da tinglashni belgilaydi.

Brauzer HTTP so‘rovi Nginx ga keladi. Ommaviy 80 va boshqaruv 8080-portlaridagi kirishlarda uzatish manzili Gunicorn ning shu Web serverdagi haqiqiy tinglash manziliga mos bo‘lishi kerak.

![Nginx ommaviy so‘rovlarni 80-portda, bastiondan kelgan boshqaruv so‘rovlarini 8080-portda qabul qiladi. Ilovaga oid so‘rovlar Gunicorn ga uzatiladi, CSS fayldan beriladi.](../../assets/figures/ch11-fig08-nginx-routes-uz.svg)

**11-8-rasm.** Nginx ommaviy so‘rovlarni 80-portda, bastiondan kelgan boshqaruv so‘rovlarini 8080-portda qabul qiladi. Ilovaga oid so‘rovlar Gunicorn ga uzatiladi, CSS fayldan beriladi.

Brauzer sahifani ko‘rsatish uchun HTML va CSS olishi kerak. `collectstatic` CSS kabi resurslarni Nginx uzatadigan katalogga yig‘adi. Bizda bu `/var/lib/jdu-catalog/static`. Unga maxfiy sozlamalar joylanmaydi. Avvalgi statik URL lar ham ishlashda davom etadi.

Yangi unit faylini systemd ga tanitish uchun `systemctl daemon-reload` bajaring. Nginx uzatish sozlamasi o‘zgarsa, Nginx uchun `reload` ishlating. Ilova startda oladigan DB qiymatlari o‘zgarsa, xizmatni qayta ishga tushirib, yangi jarayonga yangi qiymatlarni bering. Qo‘llash usuli o‘zgargan komponentga bog‘liq.

## 11.8 Practice va mission orasida sozlamani almashtirish

Mashq va topshiriq bir xil ilovadan foydalanadi. Jihoz va administratorlar alohida saqlanadi. Mashqdagi qo‘shimcha yoki o‘zgarish topshiriq ma’lumotlariga ta’sir qilmasligi uchun turli DB va rollar ishlatiladi.

![practice yoki mission tanlanganda, uning sozlamalari app.env ga yoziladi. Keyingi ishga tushirishda mos DB va rol ishlatiladi.](../../assets/figures/ch11-fig09-profiles-uz.svg)

**11-9-rasm.** practice yoki mission tanlanganda, uning sozlamalari app.env ga yoziladi. Keyingi ishga tushirishda mos DB va rol ishlatiladi.

**Profil** practice yoki mission sozlamalarining nomlangan to‘plami. Profil o‘zgarsa, ilova oladigan DB nomi va roli ham o‘zgaradi. Bir xil kod boshqa jihoz va administrator yozuvlarini ishlatadi.

| Qism | Almashtirishda nimaga e’tibor beriladi |
| --- | --- |
| Kod va venv | Bir xil versiya ishlatiladi, qayta joylashtirish shart emas |
| DB nomi va roli | Ikkalasini bir profilga moslab tanlang |
| Vaqtinchalik sozlash | Tanlangan profilni tayyorlash uchun ishlatiladi va yakunda tugatiladi |
| Ishlayotgan ilova | Eski qiymatlar qolmasligi uchun xizmat to‘xtatiladi, profil aniq almashtiriladi va xizmat qayta ishga tushiriladi |

Faylni almashtirish oldin ishga tushgan jarayon qiymatlarini o‘zgartirmaydi. Xizmatni to‘xtating, profilni aniq tanlang va yangi sozlama bilan ishga tushiring. To‘g‘ri DB nomi va rol kerakli ma’lumotga kerakli huquq bilan ulanishni ta’minlaydi.

Amallar tartibi **P4 → P5 → M4 → M5**. P4 da mashq ilovasi ishga tushadi. P5 da mashq uchun sozlash ulanishi tugatiladi. Keyin M4 da topshiriq profiliga o‘tiladi. Vaqtinchalik sozlamalarni aralashtirmang.

P4 va M4 da kod, paket, sozlama, DB tayyorgarligi va xizmat birlashtiriladi. 12-bobda kerakli ishni saqlagan holda ochiqlik va huquqlar cheklanadi.

## Bob yakunidagi savollar

### Savol 1

Nega Python paketlari alohida venv ichiga o‘rnatiladi?

### Savol 2

Nega odatiy ilova sozlash roli bilan ishlab qolmasligi kerak?

### Savol 3

Nega DB sozlamasi faylini hamma o‘qiy olmasligi kerak? Ilova root ga tegishli fayldan qiymatlarni qanday oladi?

### Savol 4

Practice dan mission ga o‘tganda kod bir xil bo‘lsa, DB nomi va rolini tanlash shartmi?

## Bob savollariga javoblar

### Savol 1

Paketlarni Ubuntu muhitidan ajratish va tayyor kodga mos versiyalarni o‘rnatish uchun.

### Savol 2

Sozlash rolida kundalik ishga kerak bo‘lmagan, masalan, tuzilmani o‘zgartirish huquqi qoladi. Odatiy rolga faqat kerakli amallar beriladi.

### Savol 3

DB paroli nomaqbul ulanishda ishlatilmasligi uchun. Systemd boshqaruvchisi yoki ruxsatli tayyorlash amali faylni o‘qib, qiymatlarni ilova jarayoniga muhit o‘zgaruvchilari orqali beradi.

### Savol 4

Ha. Kod bir xil bo‘lsa ham, qaysi ma’lumot va amal tanlanishi DB va rolga bog‘liq.

## Manbalar

Asl matn tekshirilgan sana: 2026-11-13. Joylashtirish, profil va huquqlar tayyor ilova va P4/P5 tuzilmasiga asoslanadi.

- [Python venv](https://docs.python.org/3/library/venv.html)
- [Django migratsiyalari](https://docs.djangoproject.com/en/5.2/topics/migrations/)
- [Systemd ish muhiti](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
- [Tayyor ilova](../../../../development/01_roles/cyber_security/tools/web_lab_catalog/README.md)
- [P4 mashqi](../../../labs/docs/uz/p4.md)
- [P5 mashqi](../../../labs/docs/uz/p5.md)
