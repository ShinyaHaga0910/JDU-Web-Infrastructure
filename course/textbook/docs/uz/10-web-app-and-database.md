# 10-bob. Web server, ilova va DB hamkorligi

## Bu bobda nimalarni o‘rganamiz

Avval faylni qaytaradigan Web server, nomga javob beradigan ichki DNS va ma’lumotlarni boshqaradigan DB bilan tanishdik. Endi ularni maktab jihozlarini hisobga olish ilovasi bilan bog‘laymiz. Dastur tayyor berilgan. Biz uning serverda ishlashi uchun infratuzilma quramiz.

Ro‘yxat ochilganda va boshqaruv sahifasida jihoz qo‘shilganda har bir dastur nima qilishini kuzatamiz. Brauzer, Web server ichidagi jarayonlar va DB serverni bitta oqimda ko‘ramiz.

## 10.1 Saqlangan fayl va so‘rov vaqtida yaratiladigan sahifa

5-bobdagi statik uzatishda Nginx saqlangan faylni o‘qib, HTTP javobi sifatida qaytargan. Jihozlar ro‘yxati esa DB dagi joriy qiymatlardan tuziladi. Mas’ul xodim miqdorni o‘zgartirsa, navbatdagi ro‘yxatda yangi qiymat chiqadi.

So‘rov bajarilayotgan paytda ma’lumotlarni olib, sahifa tanasini yaratish **dinamik sahifa yaratish** deyiladi. Har ko‘rishda Python kodi o‘zgarmaydi. Tayyor ilova DB dagi qiymatlarni o‘qib HTML tanasiga joylaydi.

| Resurs | Mazmun qanday tayyorlanadi |
| --- | --- |
| Izohli matn fayli | Saqlangan fayl mazmuni uzatiladi |
| Jihozlar ro‘yxatining HTML sahifasi | Ilova DB dan ochiq jihozlarni o‘qib, sahifani tuzadi |
| CSS va rasmlar | Dinamik sahifa bilan birga statik fayl sifatida uzatilishi mumkin |

Bitta tizim dinamik ro‘yxat va statik CSS ni birga ishlatishi mumkin. Sahifa mazmunini yaratish va uning ko‘rinishini belgilovchi faylni uzatish ikki vazifadir.

## 10.2 Nginx, Gunicorn va Django vazifalari

Jihozlar ilovasi Python dasturlash tilida, **Django** framework’i bilan yozilgan. Django URL ga mos amalni bajarish, DB ni o‘qish va yozish, HTML yaratish hamda boshqaruv sahifasi kabi imkoniyatlarni beradi. Tayyor ilova shu imkoniyatlar yordamida ro‘yxatni ko‘rsatadi va jihozlarni qo‘shadi yoki o‘zgartiradi.

**Gunicorn** Python ilovasini ishga tushiradi. Boshlanishida ilova kodini yuklab, worker jarayonlarida bajaradi. Nginx dan HTTP so‘rovi kelganda ilovani chaqiradi va natijani HTTP javobi sifatida qaytaradi.

Python web ilovasi bilan uni boshqaruvchi server o‘rtasidagi interfeys **WSGI** (Web Server Gateway Interface) deb ataladi. Django shu interfeysni taqdim etadi. Gunicorn uni chaqiradi, shuning uchun ilovani maxsus formatga qayta build qilish shart emas. [Django va Gunicorn](https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/gunicorn/)

| Dastur | Ushbu tizimdagi vazifasi |
| --- | --- |
| Nginx | Brauzerdan HTTP ulanishini qabul qiladi, statik fayllarni qaytaradi va ilovaga tegishli so‘rovlarni Gunicorn ga uzatadi |
| Gunicorn | HTTP so‘rovini Python ilovasiga uzatadi va natijani HTTP javobi sifatida qaytaradi |
| Django | Tayyor ilovaning framework’i. DB, HTML va boshqaruv sahifasi hamda administrator autentifikatsiyasini ta’minlaydi |

Nginx va Gunicorn bitta EC2 Web serverda ishlaydi. Django ilovasi Gunicorn worker jarayonida bajariladi. PostgreSQL boshqa EC2 DB serverda ishlaydi va ilova yuborgan SQL ni bajaradi.

![Web serverdagi Nginx, Gunicorn worker’i, Django ilovasi va alohida DB server o‘rtasidagi aloqa.](../../assets/figures/ch10-fig01-components-uz.svg)

**10-1-rasm. HTTP qabul qilish va ilovani bajarish.** Nginx shu Web server ichida Gunicorn ga HTTP uzatadi. Gunicorn ilovani WSGI orqali chaqiradi. Ilova alohida DB serverga ulanadi.

## 10.3 Reverse proxy orqali so‘rovni ilovaga uzatish

Nginx brauzerdan HTTP so‘rovini qabul qilib, ilovani bajaradigan Gunicorn ga uzatadi va undan kelgan javobni brauzerga qaytaradi. Ilova oldida ulanishlarni qabul qilib, boshqa manzilga o‘zi ulanadigan vosita **reverse proxy** deyiladi. Brauzer Nginx manzilini ishlatadi. Gunicorn manzilini bilishi shart emas.

Gunicorn Web serverning o‘zidagi `127.0.0.1:8000` da tinglaydi. Nginx shu server ichidan TCP 8000-portga ulanib HTTP so‘rovini uzatadi. Foydalanuvchi PC yoki bastiondan 127.0.0.1 ga ulanish Web serverdagi Gunicorn ga yetib bormaydi. Bu manzil doimo ulanishni boshlagan kompyuterning o‘zini bildiradi.

**Sozlama misoli: Nginx so‘rovni qayerga uzatadi.**

```nginx
proxy_pass http://127.0.0.1:8000;
```

Reverse proxy bir nechta ilova nusxasiga yukni taqsimlashi mumkin, ammo bitta manzil uchun ham ishlaydi. Nginx bu yerda quyidagi vazifalarni bajaradi.

- **Ommaviy va boshqaruv kirishlarini ajratadi.** Ommaviy HTTP 80-portda, boshqaruv HTTP ichki IP ning 8080-portida qabul qilinadi. Boshqaruvga faqat bastiondan ulaniladi.
- **Kirishga qarab so‘rovni o‘tkazadi.** Ommaviy kirishda `/admin/` uzatilmaydi, 404 qaytadi. Nginx so‘rovni qaysi kirishdan olganini ilovaga bildiradi. Ilova boshqaruv yo‘lini tekshiradi.
- **Statik fayllarni uzatadi.** Nginx saqlangan CSS kabi fayllarni o‘qib, Gunicorn ga yubormasdan qaytaradi.

Gunicorn ning tinglash manzili va tarmoq ruxsatlari o‘zgartirilsa, unga bevosita HTTP orqali ulanish mumkin. Bunday dizaynda kirish cheklovlari va statik kontentni uzatish alohida hal qilinadi. Bizda bu vazifalar Nginx ga tegishli, Gunicorn esa faqat Web server ichidan ishlatiladi.

Django ilovasi administrator nomi va parolini tekshiradi, jihoz qo‘shish va o‘zgartirishga ruxsat beradi. Nginx kirish va ulanish manbasiga qarab trafikni boshqaradi. [Nginx reverse proxy sozlamasi](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)

## 10.4 Ilovadan ommaviy va administrator sifatida foydalanish

**Oddiy foydalanuvchi ochiq jihozlar ro‘yxatini ko‘radi.** **Ilova administratori jihozlarni kiritadi yoki o‘zgartiradi.** Bir xil ilova maqsadga qarab alohida kirish va imkoniyatlarni beradi.

| Foydalanuvchi | Ilovadagi amal | Ulanish |
| --- | --- | --- |
| Oddiy foydalanuvchi | Ochiq jihozlarning nomi, miqdori va saqlash joyini ko‘radi | O‘z PC brauzeridan Internet orqali Web serverning ochiq IP manzilidagi 80-portga ulanadi |
| Ilova administratori | Kiradi va jihozlarni ko‘radi, qo‘shadi yoki o‘zgartiradi | RDP orqali bastionga kirib, undagi brauzerdan Web serverning ichki IP manzilidagi 8080-portga ulanadi |

Ommaviy ro‘yxatda qo‘shish va o‘zgartirish amallari yo‘q. Administrator bastion ish stolida brauzerni ochadi va `http://admin.lab.test:8080/admin/` sahifasiga kiradi. Ichki DNS `admin.lab.test` uchun Web serverning ichki IP manzili `10.20.1.20` ni qaytaradi. Brauzer o‘sha manzilning 8080-portiga HTTP orqali ulanadi.

![Internet orqali ommaviy kirish va RDP orqali bastiondan ichki boshqaruv sahifasiga kirish.](../../assets/figures/ch10-fig02-entries-uz.svg)

**10-2-rasm. Ilovaning ikki kirish nuqtasi.** Ko‘k yo‘l ommaviy, yashil yo‘l administrator uchun. Administrator PC sidan bastiongacha RDP, bastion brauzeridan Web servergacha HTTP ishlatiladi. Ikkala kirish bir Web serverdagi Gunicorn va ilovaga boradi.

RDP bastion ish stolini ochadi. Boshqaruv sahifasi ochilgach, **jihozlar ilovasi administratori sifatida alohida kiriladi**. RDP ulanishi va ilovaga kirish ikki alohida amaldir.

Bu yerda boshqaruv deganda jihozlar haqidagi ma’lumotni qo‘shish va o‘zgartirish tushuniladi. Ubuntu sozlamalari yoki xizmatlarini o‘zgartirish OS boshqaruvidir. Buning uchun, masalan, bastion terminalidan kerakli serverga SSH orqali ulaniladi.

## 10.5 DB qiymatlaridan ro‘yxat hosil qilish

Oddiy foydalanuvchi ro‘yxatni ochganda ilova DB dan ochiq jihozlarni o‘qib, sahifaga qo‘shadi. So‘rov va javobni 10-3-rasm bo‘yicha kuzatamiz. Ulanish uchun nom ishlatilsa, avval DNS orqali manzil topiladi.

![Brauzer, Nginx, ilova va DB server o‘rtasida ro‘yxat tuzishning olti qadami.](../../assets/figures/ch10-fig03-list-uz.svg)

**10-3-rasm. Ro‘yxatni chiqarish tartibi.** 1–6 raqamlari quyidagi qadamlarga mos. Django ilovasi Gunicorn worker jarayonida ishlaydi.

1. **Ro‘yxat so‘raladi.** PC brauzeri Web serverning 80-portiga HTTP GET yuboradi.

2. **So‘rov ilovaga o‘tadi.** Nginx uni shu Web serverdagi Gunicorn ning 8000-portiga uzatadi. Gunicorn ro‘yxatni tuzadigan amalni chaqiradi.

3. **Ochiq jihozlar o‘qiladi.** Ilova DB serverning 5432-portiga ulanib, ochiq jihozlar uchun SELECT yuboradi.

4. **Jihoz qiymatlari qaytariladi.** PostgreSQL SQL ni bajarib, mos qatorlarni Web serverdagi ilovaga qaytaradi.

5. **Sahifa tanasi tuziladi.** Ilova jihoz nomi va miqdori kabi qiymatlarni HTML ga joylaydi.

6. **Ro‘yxat ko‘rsatiladi.** HTML Gunicorn va Nginx orqali brauzerga HTTP javobi bo‘lib qaytadi va ekranda chiqadi.

Ommaviy ro‘yxatda `is_public` qiymati true bo‘lgan jihozlar chiqadi. False bo‘lgan jihozlar ham DB da saqlanadi, ammo ommaviy ro‘yxatga olinmaydi. Bu ilovadagi ma’lumotning ko‘rinishi. Ochiq va yopiq subnetlar hamda SG (AWS Security Group) ruxsatlari boshqa darajada ishlaydi.

Brauzer DB serverning 5432-portiga bevosita ulanmaydi. DB ga Web serverdagi ilova ulanadi va DB parolini o‘sha serverdagi sozlamadan oladi.

## 10.6 Administrator jihoz qo‘shadi va o‘zgartiradi

Mas’ul xodim **ilovaning boshqaruv imkoniyatlari** bilan, masalan, yangi proyektorni qo‘shadi, mavjud jihoz miqdori yoki saqlash joyini o‘zgartiradi. Bu amallar brauzerdagi boshqaruv sahifasida bajariladi.

Kirgach, jihoz nomi, miqdori, saqlash joyi va ommaga ko‘rinishini kiritib saqlaydi. 10-4-rasmda shu jarayon ko‘rsatilgan.

![Bastion brauzeridan yuborilgan saqlash so‘rovi, ilovada ruxsat va qiymatlarni tekshirish, DB da saqlash.](../../assets/figures/ch10-fig04-save-uz.svg)

**10-4-rasm. Ilovaning boshqaruv sahifasidan jihozni saqlash.** 1–6 quyidagi qadamlarga mos. Brauzerdan DB ga bevosita SQL yuborish kerak emas.

1. **Kiritilgan qiymatlar yuboriladi.** Bastion brauzeri Web serverning 8080-portiga ularni o‘z ichiga olgan HTTP POST yuboradi.

2. **So‘rov ilovaga o‘tadi.** Nginx shu Web serverdagi Gunicorn ga HTTP uzatadi. Gunicorn boshqaruv sahifasining tegishli amalini chaqiradi.

3. **Saqlashga ruxsat tekshiriladi.** Ilova administratorning huquqi va kiritilgan qiymatlarni, masalan, jihoz qo‘shishga ruxsat va majburiy maydonlarni tekshiradi.

4. **DB ga yoziladi.** Shartlar bajarilsa, ilova SQL yuboradi. Yangi jihoz uchun INSERT qator qo‘shadi, mavjud jihoz uchun UPDATE qatorni yangilaydi.

5. **Saqlash natijasi qaytadi.** PostgreSQL SQL ni bajarib, natijani ilovaga qaytaradi.

6. **Keyingi sahifa ochiladi.** Yangi manzil ko‘rsatilgan HTTP javobi Gunicorn va Nginx orqali brauzerga qaytadi. Brauzer yangi GET yuboradi va DB dan o‘qilgan yangi qiymatni ko‘rsatadi.

Ochiq qilib saqlangan jihoz keyingi ommaviy ro‘yxatda ko‘rinadi. Yopiq qilib saqlangan jihoz boshqaruv sahifasida bor, ammo ommaviy ro‘yxatda yo‘q.

Ilova administratori jihozlarni ko‘rishi, qo‘shishi, o‘zgartirishi va o‘chirishi mumkin. Foydalanuvchilar va guruhlar alohida boshqariladi. Bu amallar uchun OS root yoki DB administratori huquqlari kerak emas.

## 10.7 Ko‘ringan va saqlangan qiymatlarni solishtirish

Ilovani tekshirganda qaysi jihozning qaysi qiymatini saqlaganingizni va u qayerda ko‘rinishini belgilab oling. Masalan, ochiq jihoz miqdori o‘zgarsa, boshqaruv sahifasi, DB dagi mos qator va ommaviy ro‘yxatni solishtiring.

Yopiq jihoz boshqaruv sahifasi va DB da mavjud, ommaviy ro‘yxatda esa yo‘q. Ommaviy ro‘yxat bo‘sh bo‘lsa, faqat sahifaga qarab DB bo‘shmi yoki ochiq jihozlar yo‘qmi, aytib bo‘lmaydi.

SQL bilan solishtirishda jihoz kodi kabi shart bilan SELECT ishlating. Tekshirish uchun bir jihozni qayta-qayta qo‘shmay yoki o‘chirib yubormay, saqlangan qatorni aniqlab solishtiring.

Beshinchi mashq va topshiriq mavzusida tayyor ilovani joylashtirib, ommaviy ro‘yxat va bastiondagi boshqaruv amallarini DB ga ulaysiz. 11-bobda kod, bog‘liqliklar, sozlamalar va DB tayyorgarligi ko‘riladi.

## Bob yakunidagi savollar

### Savol 1

Jihozlar ro‘yxati dinamik bo‘lsa ham, CSS nega statik fayl sifatida uzatilishi mumkin?

### Savol 2

Oddiy foydalanuvchining brauzeri DB ning 5432-portiga bevosita ulanadimi?

### Savol 3

Web serverning 80, 8080 va 127.0.0.1 dagi 8000-portlari nima uchun?

### Savol 4

Yopiq jihoz ommaviy ro‘yxatda chiqmasa, saqlash amalga oshmagan deb xulosa qilish mumkinmi?

## Bob savollariga javoblar

### Savol 1

DB qiymatlaridan HTML tanasini tuzish va ko‘rinishni belgilaydigan tayyor CSS ni uzatish ikki vazifa. Ular bir tizimda birga ishlaydi.

### Savol 2

Yo‘q. Brauzer Web serverga HTTP orqali ulanadi. DB ga Web serverdagi ilova ulanadi.

### Savol 3

80-port ommaviy HTTP uchun, 8080-port bastiondan boshqaruv HTTP uchun, 127.0.0.1 dagi 8000-port shu serverda Nginx dan uzatiladigan so‘rovlarni qabul qilish uchun.

### Savol 4

Yo‘q. Yopiq jihoz ommaviy ro‘yxatda chiqmasligi kerak. Boshqaruv sahifasi va DB dagi tegishli qatorni solishtiring.

## Manbalar

Asl matn tekshirilgan sana: 2026-11-13. Xatti-harakat ilovaning ro‘yxati, boshqaruv sahifasi, kirish tekshiruvi va Nginx sozlamasi bilan solishtirilgan.

- [Django va Gunicorn](https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/gunicorn/)
- [Nginx proxy_pass](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass)
- [Django boshqaruv sahifasi](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/)
- [Tayyor ilova](../../../../development/01_roles/cyber_security/tools/web_lab_catalog/README.md)
- [P4 mashqi](../../../labs/docs/uz/p4.md)
