# 13-bob. Ekspluatatsiya, texnik xizmat va nosozlikdan tiklash

## Bu bobda nimalarni o‘rganamiz

Jihozlar tizimi qurilgach ham ish davom etadi. Ro‘yxat ochilishi, jihozlar to‘g‘ri qo‘shilishi va o‘zgarishi, boshqaruv esa faqat ruxsatli odamlarga ochiq bo‘lishi kerak.

Ekspluatatsiya, texnik xizmat va nosozlikni tushuntiramiz. Ro‘yxat ochilmay qolgan misolda alomatni aniqlaymiz, sog‘lom tizim bilan solishtiramiz, sabab doirasini toraytiramiz va mos tuzatishni tanlaymiz.

## 13.1 Ekspluatatsiya, texnik xizmat va nosozlik

**Ekspluatatsiya** — tizimni kundalik foydalanish uchun ishlab turadigan holatda saqlash. Masalan, xizmat holati va loglarni kuzatish, «ro‘yxat ochilmayapti» degan xabarni tekshirish.

**Texnik xizmat** — funksiyalar va xavfsizlikni saqlash uchun sozlamani tuzatish yoki yangilanish qo‘llash. Ekspluatatsiyada topilgan muammo texnik xizmatda tuzatilishi mumkin. [AWS ekspluatatsiya tamoyillari](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/welcome.html)

**Nosozlik** — kutilgan funksiya yoki to‘g‘ri natija mavjud emasligi. Ro‘yxat ochilmasligi, vakolatli administrator saqlay olmasligi yoki kerakli ma’lumot kelmasligi shular jumlasidan. Butun server yoki faqat bir funksiya ishdan chiqishi mumkin.

Alomatni aniqlab, sababni tekshiramiz va kerakli ishni qaytaramiz. Bu **tiklash** deyiladi. Shundan keyin ekspluatatsiya va texnik xizmat davom etadi.

## 13.2 ITIL bo‘yicha insidentlarni boshqarish

Kelishilmagan javobda ma’lumot yetishmaydi, bir xil ish takrorlanadi va tiklash kechikadi. Xabar qanday qabul qilinishi, qanday ustuvorlik berilishi va tiklanish qanday tekshirilishi oldindan kelishiladi.

**ITIL** IT xizmatlarini boshqarish uchun keng qo‘llanadigan asosdir. **Insidentlarni boshqarish** xizmat uzilishi yoki sifat pasayishining foydalanuvchiga ta’sirini kamaytirib, xizmatni tez tiklashga qaratilgan. Ro‘yxatning ochilmasligi ham shu tartibda ko‘riladi. [ITIL insidentlarni boshqarish](https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil4-practices-incident-management-3684)

Quyidagi besh bosqich o‘quv uchun tuzilgan. Amaldagi tartib va mas’ullarni tashkilot belgilaydi.

| Bosqich | Amal va maqsad |
| --- | --- |
| 1 Aniqlash va qabul | Monitoring yoki foydalanuvchi xabaridan hodisani bilish |
| 2 Vaziyat va ustuvorlik | Alomat, ta’sirlangan foydalanuvchi va funksiyalarni aniqlash |
| 3 Tekshirish va tashxis | Kutilgan va haqiqiy natijani solishtirib, sababni toraytirish |
| 4 Chora va tiklash | Xavfsiz vaqtinchalik usul yoki tuzatish bilan ishlashni qaytarish |
| 5 Tasdiqlash va yopish | Kerakli funksiyani tekshirish, xabar berish va ishni yopish |

Javob vaqtida alomatlar, tekshiruv va choralar ulashiladi va jurnal yangilanadi. Tiklangach sabab va takrorlanishni oldini olish usuli ko‘riladi. Axborot almashish va takomillashtirish ham jarayonning qismi.

## 13.3 Alomat va ta’sir doirasini aniqlash

Avval qayerda, qanday amal va qanday natija bo‘lganini aniqlang. «Ulanmayapti» degan xabar IP aniqlanmayaptimi, Web serverga yetib bormayaptimi yoki ilova xato qilyaptimi, ko‘rsatmaydi.

Misol: foydalanuvchi bastion brauzerida jihozlar ro‘yxati ochilmasligini aytdi.

| Tekshiriladigan ma’lumot | Misol |
| --- | --- |
| Ish joyi | RDP orqali ochilgan bastiondagi brauzer |
| Manzil | http://web.lab.test/ |
| Kutilgan natija | Ochiq jihozlar ro‘yxati |
| Haqiqiy natija | Ro‘yxat o‘rniga brauzerda ulanish xatosi |

Brauzer xabari, kodi va yuklanish holatini tekshiring. Uzoq javobsizlik (timeout) va nom aniqlash xatosi boshqa sabablarga ega bo‘lishi mumkin. Sahifa chiqmagani DNS server to‘xtaganini isbotlamaydi. [Firefox ulanish xatolari](https://support.mozilla.org/ja/kb/server-not-found-connection-problem)

Bu ichki nom bastion kabi ichki DNS ishlatadigan kompyuterlar uchun. Odatdagi DNS ni ishlatadigan foydalanuvchi PC sidan shu nom ishlamasligi boshqa holat.

Bitta bastiondagi muammo va barcha oddiy foydalanuvchilarning ro‘yxati ochilmasligi turli ta’sirga ega. Masalani o‘zingiz hal qila olmasangiz, alomat va ta’sirni tegishli xodimga yetkazing.

## 13.4 Tekshirish va tashxis: nosoz qismni ajratish

Avval bastion brauzerida hammasi to‘g‘ri ishlaganda amal tartibini ko‘rib chiqamiz.

1. Bastion OS i web.lab.test uchun kerak bo‘lsa ichki DNS dan 10.20.1.20 ni oladi.
2. Brauzer Web serverning shu IP manzilidagi 80-portiga HTTP so‘rovi yuboradi.
3. Nginx shu serverdagi Gunicorn ga uzatadi, ilova DB serverdan jihozlarni oladi.
4. Ro‘yxat HTTP javobi sifatida qaytarilib brauzerda ko‘rinadi.

Sahifa chiqmasligi qaysi qadam bajarilmaganini aytmaydi. Brauzer xatosi va o‘sha manbadan kuzatuv natijalarini birlashtirib ishlashi tasdiqlangan qismlarni ajrating.

Bitta bastiondan Nginx uzatadigan bir xil statik faylni, masalan practice.txt ni, ichki IP va nom bilan so‘rang. IP bilan ishlasa, lekin nom bilan ishlamasa, HTTP yo‘li va statik uzatish ishlayapti. Keyin nomdan IP olishni tekshiring.

Ishlaydigan va ishlamaydigan qismlarni ajratib, sabab doirasini toraytirish **nosozlikni lokalizatsiya qilish** deyiladi. Solishtirish keyingi tekshiruvni tanlashga yordam beradi. Bir natija sababni isbotlamaydi.

| Solishtirish natijasi | Keyingi tekshiruv |
| --- | --- |
| Bir fayl IP bilan olinadi, nom bilan olinmaydi | Nom yozilishi, OS DNS sozlamasi, ichki DNS javobi |
| Statik fayl olinadi, ro‘yxat xato beradi | Gunicorn, ilova, uzatish manzili, DB ulanishi va ishlovi |
| Ro‘yxat chiqadi, vakolatli administrator saqlay olmaydi | Boshqaruv kirishi, autentifikatsiya, huquqlar, qiymatlar va DB ga yozish |

Statik faylning ochilishi ilova va DB ishlashini tasdiqlamaydi. Qaysi bo‘g‘in tekshirilganini yozib oling.

### Savolga mos vosita

Bastionda getent bilan web.lab.test ni tekshiring, so‘ng ichki DNS ni aniq ko‘rsatib dig natijasi bilan solishtiring. Dig to‘g‘ri IP qaytarsa, lekin getent ishlamasa, bastion OS i odatda qaysi DNS ga so‘rov yuborishini tekshiring.

Avval maqsadni belgilang, keyin unga mos buyruqni tanlang. DNS muammosida Nginx ni avval qayta ishga tushirish shart emas. OS nomni aniqlay oladimi va belgilangan DNS nima javob beradi, tekshiring.

| Vosita | Tekshiruv |
| --- | --- |
| getent | OS ning odatiy usuli bilan nomdan IP olish |
| dig | Ko‘rsatilgan DNS server javobi |
| systemctl | Nginx yoki ilova xizmati ishlashi |
| ss | Tinglash IP, port va jarayon |
| curl | Shu joydan HTTP status, header va tana |
| psql va SELECT | Belgilangan rol bilan DB ga ulanish va ma’lumot o‘qish |
| AWS sozlamalari va joriy qiymatlar | Maqsad IP va SG ruxsatlarini tekshirish |

7-bobdagi kabi faqat dig bilan ichki DNS ga bevosita so‘rov muvaffaqiyatli bo‘lsa, OS ning odatiy DNS manzilini tekshirish kerak.

Buyruq ish joyiga qarang. Web serverdagi curl muvaffaqiyati foydalanuvchi PC sidan ham shu kirishga yetishni isbotlamaydi. Har safar manba va maqsadni aniqlang.

### Log va sozlamalardan sababni tekshirish

Ilova yo‘li xato qilgandek ko‘rinsa ham, xizmat to‘xtagan, uzatish manzili noto‘g‘ri yoki DB ulanishi uzilgan bo‘lishi mumkin. Loglar nima bo‘lganini, sozlamalar esa nima bo‘lishi kerakligini ko‘rsatadi.

502 Nginx ning uzatish manzilini tekshirishga sabab bo‘lishi mumkin. 500 da ilova ishlovi yoki DB ulanishi xatolarini logdan qidiring. Kodning o‘zi yetarli emas: vaqt va URL bilan mos yozuv izlang.

**Bajarish joyi: Web serverning boshqaruv terminali. Ilovaning oxirgi log yozuvlarini o‘qish.**

```bash
sudo journalctl -u jdu-catalog -n 20 --no-pager
```

Journalctl systemd xizmatlarining logini o‘qiydi. Misol jdu-catalog xizmatining oxirgi 20 yozuvini chiqaradi. Nginx kirish logi va DB logi alohida. [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)

Ilova joylashtirilgach ommaviy Nginx logi `/var/log/nginx/jdu-catalog-public.access.log` da. Faqat oldingi access.log ga qaramang. Faol sozlama ishlatgan log, server, xizmat va vaqtni tekshiring.

Xato haqida ulashganda kerakli xato nomi va obyektni yuboring. Parol va maxfiy fayl mazmunini yubormang. Qiymat va fayl huquqlarini tekshirish uchun sozlama tekshiruvi va atributlar ko‘rinishidan foydalaning.

## 13.5 Sababga mos tuzatish va tiklash

Bastion OS ida noto‘g‘ri DNS manzili belgilangan deylik. 7-bob bo‘yicha sozlamani to‘g‘rilab, ichki DNS server 10.20.2.10 dan foydalaning. Bu bevosita javob beradigan DNS odatiy aniqlashda ishlatilmagani muammosini tuzatadi.

Sozlamadan keyin uni tekshiring va qo‘llang. Faylni saqlash va ishlayotgan OS yoki xizmatga qo‘llash ikki qadam. Nginx da sintaksis tekshiriladi va sozlama qayta o‘qitiladi. [Nginx sozlamasini qo‘llash](https://nginx.org/en/docs/control.html)

Shoshilinch holatda sabab to‘liq aniqlanmasdan oldin xavfsiz vaqtinchalik yo‘l ta’sirni kamaytiradi. Masalan, avval ishlagan sozlamaga qaytib xizmatni tiklang, keyin o‘zgarish sababini o‘rganing. Vaqtinchalik tiklash va doimiy profilaktika alohida maqsadga ega.

Ko‘p sozlamani bir yo‘la o‘zgartirish qaysi biri yordam berganini yashiradi. DB huquqi bo‘lsa, jadval va amalni, tarmoq bo‘lsa, yo‘l va tinglashni tekshiring. Manbani cheklanmagan qilmang va odatiy DB rolini superuser qilmang.

## 13.6 Tiklanishni tekshirish va ishni yopish

Dastlab muammo bo‘lgan bastion OS i endi nomni hal qilishini tekshiring. O‘sha brauzerda o‘sha URL ni ochib jihozlar chiqishini ko‘ring. Buyruq natijasiga qo‘shimcha ravishda foydalanuvchi funksiyasini tekshiring.

Saqlash amallari va ma’lumotlar to‘g‘ri ishlashini, ommaviy kirishdan boshqaruv sahifasi ochilmasligini tekshiring. Tiklangan funksiyalarni xabar qiling va hodisani yoping. Vaqtinchalik yo‘l ishlatilsa qolgan ishlarni ayting.

## 13.7 Yozuvlar va takrorlanishning oldini olish

Aniqlash vaqti, alomat va ta’sir, tekshiruv, chora va tiklanish natijasini ish davomida yozib boring. Jurnal faktlarni ulashadi va takror tekshirish yoki o‘zgarishlarni adashtirishni kamaytiradi. [Google SRE insidentlarga javob](https://sre.google/workbook/incident-response/)

Misolda bastionda nom bilan sahifa ochilmadi, ichki DNS to‘g‘ri IP berdi, OS manzili tekshirilib tuzatildi, o‘sha brauzer va URL bilan ro‘yxat qaytdi. Bu ketma-ketlik nima asosida qayerga chora qo‘llanganini ko‘rsatadi.

So‘ng sozlama nega buzilganini, oldindan aniqlash mumkinligini va o‘zgartirish hamda tekshirishni qanday yaxshilashni ko‘rib chiqing. Maqsad aybdor qidirish emas, takrorlanishni kamaytirish. [Google SRE tiklanishdan keyingi tahlil](https://sre.google/workbook/postmortem-culture/)

Tizim ishlatilgan paytda kundalik nazorat, kerakli yangilanish, nosozliklarga javob va yaxshilash takrorlanadi. Ekspluatatsiya va texnik xizmat tizimni ishlatishga yaroqli saqlaydi.

## Bob yakunidagi savollar

### Savol 1

Tizim qurilgach ekspluatatsiya va texnik xizmat nega kerak? Har biri nima qiladi?

### Savol 2

Bastiondan bir fayl IP bilan olindi, nom bilan olinmadi. Nima ishlaydi va keyin nima tekshiriladi?

### Savol 3

Statik fayl olinsa, ilova va DB ham sog‘lommi?

### Savol 4

Insidentlarni boshqarishda ustuvor maqsad nima? Jurnal va keyingi tahlil nima beradi?

## Bob savollariga javoblar

### Savol 1

Ishlash va xavfsizlikni saqlash uchun. Ekspluatatsiyada holat va xabarlar kuzatiladi, texnik xizmatda nosozlik tuzatiladi va yangilanadi.

### Savol 2

O‘sha manbadan HTTP va statik kontent ishlaydi. Nom yozilishi, bastion OS DNS sozlamasi va ichki DNS javobini tekshiring.

### Savol 3

Yo‘q. Nginx tayyor faylni qaytaradi. Ro‘yxatga Gunicorn, ilova va DB ham kerak.

### Savol 4

Ta’sirni kamaytirish va xizmatni tez tiklash. Jurnal fakt va choralarni ulashadi, tahlil esa takrorlanishni oldini oladi va javobni yaxshilaydi.

## Manbalar

Asl matn tekshirilgan sana: 2026-11-17. Bobdagi holat ish tartibi va tashxisni tushuntiruvchi misol.

- [ITIL insidentlarni boshqarish](https://www.peoplecert.org/browse-certifications/it-governance-and-service-management/ITIL-1/itil4-practices-incident-management-3684)
- [Google SRE insidentlarga javob](https://sre.google/workbook/incident-response/)
- [Google SRE insident tahlili](https://sre.google/workbook/postmortem-culture/)
- [AWS ekspluatatsiya](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/welcome.html)
- [Nginx sozlamasini qo‘llash](https://nginx.org/en/docs/control.html)
- [journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)
- [Ichki DNS sozlamasi va tekshiruvi](https://support.mozilla.org/ja/kb/server-not-found-connection-problem)
- [undefined](./07-internal-dns-configuration.md)
