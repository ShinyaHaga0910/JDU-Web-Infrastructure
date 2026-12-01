# 6-bob. DNS orqali name resolution

<!-- jdu:top:start -->
[日本語](../ja/06-dns-name-resolution.md) · **O‘zbekcha** · [Русский](../ru/06-dns-name-resolution.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Oldingi bobda fayl IP address orqali olindi. Bastion host browser'ida `http://10.20.1.20/example.txt` ni ochish Web server'ga ulaydi. Server ko‘payganda IP'larni eslab qolish va o‘zgarganda foydalanuvchiga aytish qiyin.

**DNS** (Domain Name System) `web.lab.test` kabi nomdan IP address topishga yordam beradi. Nom kiritishdan HTTP ulanishigacha bo‘lgan jarayonni ko‘ramiz. Kursda jihozlar tizimining ichki DNS'ini quramiz.

## 6.1 Nomdan ulanish IP address'ini topish

### Nom inson uchun qulay manzil

`web.lab.test` nomini `10.20.1.20` IP address'iga bog‘laymiz. Odam server'ni nom bilan, kompyuter esa topilgan IP bilan tanlaydi. IP address va boshqa ma’lumotlarni nomdan topish **name resolution** deyiladi.

DNS IP'lardan tashqari turli ma’lumotlarni saqlaydi. Avval nomga mos IPv4 address'ni topishni ko‘ramiz.

### Browser'ga nom kiritilgandan keyin

Bastion host browser'ida `http://web.lab.test/example.txt` ni ochamiz. Ichki DNS allaqachon sozlangan deb olaylik. Agar natija hali saqlanmagan bo‘lsa, jarayon quyidagicha.

1. Browser URL'dan `web.lab.test` ulanish nomini oladi.

2. Bastion host name resolution mexanizmi sozlangan DNS server'dan web.lab.test IPv4 address'ini so‘raydi.

3. DNS server o‘z ma’lumotidan `10.20.1.20` ni qaytaradi.

4. Bastion host shu IP orqali Web server 80-port'iga TCP ulanishini boshlaydi.

5. Browser `/example.txt` uchun HTTP request yuborib HTTP response oladi.

![Bastion host ichki DNS'dan Web server IP'sini oladi, keyin Web server'ga HTTP orqali ulanadi.](../../assets/figures/ch06-fig01-dns-then-http-uz.svg)

**6-1-rasm. Name resolution va sahifa olish.** Yuqoridan o‘qing. Yashil strelkalar DNS query, ko‘klari Web server'ga HTTP request. Sahifani Web server qaytaradi; HTTP DNS server orqali o‘tmaydi.

## 6.2 DNS server boshqaradigan nomlar

Endi query'ni qabul qiluvchi DNS server va u boshqaradigan nomlar doirasini ko‘ramiz.

### Domain name iyerarxiyasi

`web.lab.test` kabi nom — **domain name**. Nuqta bilan ajratilgan qism **label**. Iyerarxiyani o‘ngdan o‘qing: `test` ichida `lab.test`, uning ichida `web.lab.test` bor.

DNS iyerarxiyasi **root**'dan boshlanadi, u `.` bilan yoziladi. Root'gacha yozilgan to‘liq nom — **FQDN** (Fully Qualified Domain Name). Configuration file'da `web.lab.test.` kabi oxirgi nuqta nom to‘liq ekanini ko‘rsatadi. Browser URL'ida nuqta odatda yozilmaydi. [DNS nomlari va FQDN](https://www.rfc-editor.org/rfc/rfc9499.html)

![Root, test, lab.test va web.lab.test iyerarxiyasi hamda lab.test zone chegarasi.](../../assets/figures/ch06-fig02-names-and-zone-uz.svg)

**6-2-rasm. Nomlar iyerarxiyasi va zone.** DNS server rangli `lab.test` hududiga javobgar. Ramkalar kompyuter joylashuvi emas, nomlar doirasini bildiradi.

DNS boshqaradigan nomlar doirasi **zone** deyiladi. `lab.test` zone'da Web server va boshqa nomlarning IP'lari yoziladi. Iyerarxiyaning qismi boshqa DNS'ga topshirilishi mumkin; `lab.test` bu yerda bitta zone.

### Ichki DNS va smartfon DNS server'i

**Kurs DNS'i faqat jihozlar tizimi ichida ishlatiladi.** VPC ichidagi DNS server `lab.test` ma’lumotiga ega. Bastion host va Web server unga query yuborishga sozlanadi.

Tashkilotning ichki network'i — **intranet**. Bizda bu VPC'dagi jihozlar tizimi. **Internet** esa dunyodagi network'larni bog‘laydi. Ichki va public nom ma’lumotlari alohida boshqariladi.

Smartfon DNS server'ini odatda network'dan avtomatik oladi. Mobil aloqada operator, uy Wi-Fi'ida router yoki provider uni bildiradi. Uy router'i query'ni qabul qilib boshqa DNS'ga uzatishi mumkin. Masalan, SoftBank mobil aloqasi va uy optik tarmog‘ida DNS farq qiladi; optik ulanishda u provider va router sozlamasiga ham bog‘liq. [Router va provider DNS'i](https://support.apple.com/ja-jp/102766)

DNS manzilini qurilma yoki browser sozlamasidan o‘zgartirish mumkin. Odatda query «eng yaqin» server'ga emas, sozlangan DNS'ga ketadi. U public nom ma’lumotini topadi. [Browser DNS sozlamasi](https://support.google.com/chrome/answer/10468685?hl=ja)

Ichki DNS'ga nom qo‘shish uni public DNS'da avtomatik e’lon qilmaydi.

![Internetdagi smartfon va public DNS, intranet'dagi Bastion host va ichki DNS chegaraga ajratilgan.](../../assets/figures/ch06-fig03-internet-intranet-uz.svg)

**6-3-rasm. Internet va intranet DNS manbalari.** Chapdagi ko‘k — internet, o‘ngdagi yashil — ichki tizim. Smartfon network belgilagan DNS'ga murojaat qiladi. Bastion host ichki DNS'dan `web.lab.test` private IP'sini oladi.

Sozlangan Bastion host browser'i `http://web.lab.test/example.txt` ni ochadi. Odatiy internetdagi smartfon shu URL uchun Lab Web server IP'sini ololmaydi. Uning DNS'ida yozuv yo‘q, VPC DNS'iga bevosita yo‘l ham yo‘q.

`test` sinov uchun rezerv. `lab.test` ni internetda public domain sifatida e’lon qilmaymiz. [Sinov uchun .test](https://www.rfc-editor.org/rfc/rfc2606.html)

| Mezon | Lab ichki DNS'i | Public DNS ma’lumoti |
| --- | --- | --- |
| Nom qamrovi | Jihozlar tizimi ichida | Internet foydalanuvchilari |
| Ma’lumot joyi | VPC DNS server'idagi lab.test zone | Domain'ga javobgar public DNS |
| Smartfon | Odatdagi tarmoq va DNS'da ichki nom hal bo‘lmaydi | Sozlangan DNS orqali public ma’lumot olinadi |

## 6.3 Query yuboruvchi va ma’lumot egasi

### Resolver query'ni bajaradi

Browser va application'dan name resolution talabini olib, kerakli query yuboradigan mexanizm — **resolver**. OS bunday talab yuborishi mumkin; boshqa DNS'lardan javob yig‘uvchi DNS server ham resolver vazifasini bajaradi.

Bastion host browser'i Ubuntu name resolution mexanizmidan manzil so‘raydi. OS sozlangan DNS'ga murojaat qiladi. Nom ishlashi uchun DNS server'da record, Bastion host'da shu DNS sozlamasi kerak.

### Internet nomlari bir nechta DNS'da taqsimlanadi

Barcha internet nomlari bir DNS server'da turmaydi. Iyerarxiya bo‘yicha turli DNS'lar javobgar. Resolver `www.example.com` ni cache'siz qidirsa, root DNS, `.com` DNS'i va domain'ga javobgar DNS yo‘llanmalaridan o‘tadi.

Root DNS barcha Web IP'larni qaytarish o‘rniga keyingi DNS'ni ko‘rsatadi. `.com` DNS'i `example.com` server'ini ko‘rsatadi. Resolver shu yo‘l bilan javobni topib so‘rovchiga beradi.

![Resolver root DNS'dan domain'ga javobgar DNS'gacha yo‘llanmalarni kuzatadi.](../../assets/figures/ch06-fig04-public-resolution-uz.svg)

**6-4-rasm. Public DNS'da ma’lumot taqsimoti.** Chapda resolver, o‘ngda iyerarxiya DNS'lari. Saqlangan yo‘llanma yoki javob bo‘lmagandagi tartib.

Query'larni yig‘uvchi **recursive resolver** manzillarni o‘zi kuzatishi yoki boshqa resolver'dan yordam so‘rashi mumkin. Ikkinchi holatdagi DNS — **DNS forwarder**. [DNS query ishlovi](https://www.rfc-editor.org/rfc/rfc1034.html#section-4.3.1)

### Ichki DNS'da BIND

Ubuntu'da **BIND 9** ishlaydi. BIND `lab.test` uchun o‘z zone ma’lumotidan javob beradi. Boshqa nomlar uchun ruxsat etilgan client query'larini DNS forwarder orqali hal qiladi.

O‘z zone'i va forwarder ishlatilishi 6.6-bo‘limda batafsil beriladi. [BIND DNS sozlamasi](https://bind9.readthedocs.io/en/v9.18.39/chapter1.html)

## 6.4 Nom ma’lumotlarini record sifatida yozish

### Record turlari

DNS'dagi har bir ma’lumot birligi **resource record** yoki **record**. Turi uning mazmunini bildiradi.

| Tur | Ma’lumot | Lab misoli |
| --- | --- | --- |
| A | Nomga mos IPv4 address | web.lab.test uchun 10.20.1.20 |
| NS | Zone'ga javobgar DNS server nomi | lab.test uchun dns.lab.test |
| SOA | Zone boshqaruv ma’lumoti | Serial va yangilanish oralig‘i |
| CNAME | Boshqa nomga alias | Nomni boshqa nomga bog‘lash |

NS record mas’ul DNS server **nomi**ni beradi. IPv4 bilan ulanish uchun uning IP'si, masalan A record'dan, ma’lum bo‘lishi kerak. CNAME bevosita IP bermaydi; ko‘rsatilgan nom uchun keyingi query bajariladi. [DNS record turlari](https://www.rfc-editor.org/rfc/rfc1035.html#section-3.3)

### A record qatorini o‘qish

Quyida `web.lab.test` uchun IPv4 ma’lumoti misoli.

**Record misoli; command sifatida bajarilmaydi.**

```text
web.lab.test.  300  IN  A  10.20.1.20
```

| Qism | Ma’nosi |
| --- | --- |
| web.lab.test. | Ma’lumot yoziladigan to‘liq nom, oxirgi nuqta bilan |
| 300 | TTL, odatiy cache'da ishlatish chegarasi, sekundda |
| IN | Internet va ichki DNS'da ishlatiladigan DNS class |
| A | IPv4 address uchun record turi |
| 10.20.1.20 | Nomning IPv4 address'i |

### Zone file'da bazaviy nom orqali qisqa yozish

BIND zone ma’lumotini **zone file**'ga yozadi. Quyida `lab.test` zone'ini o‘qish misoli.

**Zone file misoli: record'larni o‘qish uchun parcha.**

```text
$ORIGIN lab.test.
$TTL 300
@ IN SOA dns.lab.test. hostmaster.lab.test. (
    2026110301 3600 600 604800 300 )
@   IN NS dns.lab.test.
dns IN A 10.20.2.10
web IN A 10.20.1.20
```

`$ORIGIN lab.test.` fayldagi bazaviy nomni belgilaydi. `web` kabi nuqtasiz nomga baza qo‘shilib `web.lab.test.` hosil bo‘ladi. `@` baza nomi, ya’ni `lab.test.`. `$TTL 300` alohida TTL'siz record'lar uchun 300 sekundni belgilaydi. [BIND zone file](https://bind9.readthedocs.io/en/v9.18.39/chapter3.html#example-com-base-zone-file)

SOA'dagi `dns.lab.test.` asosiy DNS server nomi. `hostmaster.lab.test.` administrator email'i uchun yozuv; misolda `hostmaster@lab.test`.

SOA qavslaridagi birinchi `2026110301` — zone versiyasini bildiruvchi **serial**, record o‘zgarganda oshiriladi. Keyingi qiymatlar: boshqalarning yangilanish tekshiruvi, xatodan keyin retry, yangilanmasa saqlash muddati va mavjud bo‘lmagan nom kabi salbiy response'larni cache qilish bilan bog‘liq vaqt. Bular zone boshqaruvi uchun sekundlar.

Serial zone versiyasini, keyingi bo‘limdagi TTL esa data'ni cache'dan ishlatish vaqtini bildiradi. Serial o‘sishi bilan eski cache muddati tugashi alohida jarayonlar.

## 6.5 Cache va TTL query sonini kamaytiradi

### DNS server'larning hammasi har safar so‘ralmaydi

**Cache** ma’lumotni vaqtincha saqlab qayta ishlatadi. OS va resolver oldingi DNS javoblarini saqlashi mumkin. Yaroqli cache query soni va kutish vaqtini kamaytiradi.

Bastion host `web.lab.test` IP'sini saqlagan bo‘lsa, keyingi marta ishlatishi mumkin. Har bir sahifa ochilishida ichki DNS'ga yangi query ketishi shart emas.

### TTL ma’lumotdan foydalanish muddatini belgilaydi

**TTL** (Time to Live) — DNS ma’lumotini cache'dan ishlatishning maksimal muddati. 300 sekundli TTL odatda olish vaqtidan 300 sekundgacha amal qiladi. 120 sekunddan keyin 180 qoladi va qayta foydalanish TTL'ni 300'ga qaytarmaydi.

![TTL 300 sekund. 120 sekunddan keyin 180 qoladi. Muddatdan keyingi name resolution yangi query yuboradi.](../../assets/figures/ch06-fig05-cache-ttl-uz.svg)

**6-5-rasm. Cache muddati vaqt o‘tishi bilan kamayadi.** 300 sekundli cache ko‘rsatilgan. Muddat o‘tgach odatda yangi query kerak. Ramkalar server'lar emas, saqlangan ma’lumotdir.

DNS server'da IP yangilansa ham, eski record cache'da turib qolishi mumkin. Barcha qurilmalar yangilanishni bir vaqtda ko‘rmaydi. [DNS TTL va cache](https://www.rfc-editor.org/rfc/rfc2181.html#section-8)

«Nom mavjud emas» response'i ham vaqtincha saqlanishi mumkin. Keyin qo‘shilgan nom eski salbiy cache tugamaguncha ko‘rinmasligi mumkin. [Salbiy response cache'i](https://www.rfc-editor.org/rfc/rfc2308.html)

## 6.6 Ichki va tashqi nomlar uchun javob manbalari

### lab.test ma’lumoti ichki DNS'da

DNS server private IP'si `10.20.2.10`. Bastion host `web.lab.test` ni so‘rasa, BIND `lab.test` zone'ini tekshirib, yozilgan IP'ni beradi.

Zone'da nom va uning ostidagi nomlar bo‘lmasa, BIND **NXDOMAIN** qaytaradi, masalan `absent.lab.test` uchun. O‘z zone'ida topilmagan nomni tashqi DNS orqali qidirmaydi.

### Tashqi nomlar DNS forwarder orqali qidiriladi

`aws.amazon.com` kabi tashqi nom `lab.test` zone'ida yo‘q. Cache bo‘lmasa, BIND forwarder'ga query yuboradi. Bu yerda AWS DNS funksiyasi, manzili `10.20.0.2`.

AWS DNS — EC2'da quriladigan ichki DNS'dan alohida AWS name resolution service'i. VPC `10.20.0.0/16` uchun network address'ga 2 qo‘shib `10.20.0.2` orqali ham ishlatish mumkin. [AWS taqdim etgan DNS](https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html)

![VPC'da Bastion host, SG, ichki DNS va AWS DNS. Internetda public DNS va Google Web server. Name resolution'dan keyingi HTTPS SG'da bloklanadi.](../../assets/figures/ch06-fig06-internal-and-forward-uz.svg)

**6-6-rasm. Nom hal bo‘ladi, tashqi HTTPS SG'da bloklanadi.** ① Bastion host Google nomini ichki DNS'dan so‘raydi. ② Ichki DNS AWS DNS orqali public ma’lumotni topadi. ③ IP Bastion host'ga qaytadi. ④ Browser HTTPS urinishi SG'da to‘xtaydi. Qizil × — blok, uzuq chiziq — yetib bo‘lmaydigan yo‘l, doira — AWS DNS funksiyasi.

`forward only` tashqi nomni forwarder'ga topshiradi. Forwarder ishlamasa BIND root DNS'dan mustaqil qidirishga o‘tmaydi. Bastion host va Web server `10.20.2.10` ni ishlatadi, ichki DNS kerak bo‘lsa `10.20.0.2` ga murojaat qiladi. [BIND forwarder'lari](https://bind9.readthedocs.io/en/v9.18.39/reference.html#namedconf-statement-forward)

### Google nomini topish va sahifasini ochish

Yangi tashqi HTTP/HTTPS ulanishlariga ruxsat yo‘q. AWS DNS VPC uchun asosiy resolver service'i va odatiy SG outbound cheklovi uning query'sini bloklay olmaydi. Shuning uchun tashqi saytga chiqish cheklangan bo‘lsa ham tashqi IP topiladi. [AWS DNS va SG](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)

Ichki DNS sozlangach, Bastion host RDP browser'iga `https://google.com/` kiritilgan holatni ko‘ramiz.

| Amal | Aloqa tomoni | Natija |
| --- | --- | --- |
| google.com name resolution | Bastion host → ichki DNS → AWS DNS | DNS ishlasa IP address olinadi |
| Google sahifasini olish | Bastion host → Google IP'si, port 443 | Tashqi saytga outbound ruxsat yo‘q, odatda timeout |

HTTPS sahifani DNS forwarder orqali olmaydi. Bastion host IP aniqlangach Google'ga TCP bilan bevosita ulanadi. Sahifa ochilmasa ham name resolution muvaffaqiyatli bo‘lishi mumkin.

PC browser'i Google'ni ochsa boshqa source ishlatiladi. Natija PC network'iga bog‘liq; Lab VPC outbound cheklovi uni belgilamaydi.

## 6.7 Name resolution va keyingi ulanishni tekshirish

### DNS response'ni matnda ko‘rish

**dig** DNS query yuboradi va natijani ko‘rsatadi. Misolda Bastion host'dan aniq DNS server'ga Web server IPv4 address'i so‘raladi.

**Bajarish joyi: Bastion host terminal'i. Avval DNS server'da record yozilgan bo‘lishi kerak.**

```bash
dig @10.20.2.10 web.lab.test A
```

`@10.20.2.10` — DNS server, `web.lab.test` — nom, `A` — IPv4 record turi. Command faqat DNS query yuboradi, Web sahifani olmaydi.

**Misol: dig chiqishidagi natijaga tegishli qatorlar.**

```text
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 12001
;; ANSWER SECTION:
web.lab.test.  300  IN  A  10.20.1.20
;; SERVER: 10.20.2.10#53(10.20.2.10) (UDP)
```

`status: NOERROR` — DNS status'i, `ANSWER SECTION` — javob qismi. `web.lab.test.` uchun `10.20.1.20` qaytdi. `SERVER` qatorida haqiqiy query server'i `10.20.2.10`. [dig orqali DNS query](https://bind9.readthedocs.io/en/v9.18.39/manpages.html#dig-dns-lookup-utility)

Odatda DNS query UDP 53'ga ketadi. DNS TCP 53'ni ham ishlatadi, ba’zida oddiy resolution uchun ham. UDP muvaffaqiyati TCP'ning ishlashini tasdiqlamaydi. [DNS'da TCP](https://www.rfc-editor.org/rfc/rfc7766.html)

### Nom aniqlangach Web server'ga ulanish

DNS `10.20.1.20` ni qaytarsa, browser shu Web server 80-port'iga ulanadi. DNS to‘g‘ri bo‘lsa ham Web server o‘chiq bo‘lishi, Nginx tinglashi yoki SG ruxsati muammoli bo‘lishi mumkin.

IP orqali ochilib, nom bilan ochilmasa, name resolution'ni tekshiring. Nom to‘g‘ri IP bersa, keyingi HTTP ulanishini tekshiring.

Practice va Mission 2 ichki nomlarni DNS'ga yozadi va Bastion host hamda Web server'ni shu DNS'ga sozlaydi. 7-bob server va Ubuntu client sozlamalarini bog‘laydi.

## Bob yakunidagi savollar

### 1-savol

Bastion host browser'ida `http://web.lab.test/example.txt` ni oching. DNS uchun qaysi nom, HTTP uchun qaysi manzil ishlatiladi?

### 2-savol

Ichki DNS sozlangach oddiy internetdagi smartfon `web.lab.test` ni hal qila oladimi? Sababini ayting.

### 3-savol

`web.lab.test. 300 IN A 10.20.1.20` record'idagi 300, A va 10.20.1.20 nimani anglatadi?

### 4-savol

TTL 300 sekund. 120 sekunddan keyin qayta ishlatsak nechta sekund qoladi? U yana 300 bo‘ladimi?

### 5-savol

Ichki DNS'dan mavjud bo‘lmagan `absent.lab.test` yoki `aws.amazon.com` so‘ralsa, qidiruv qanday farqlanadi? Birinchi nom ostida ham nom yo‘q deb oling.

### 6-savol

Nega Bastion host Google IP'sini olsa ham browser sahifani ocholmaydi?

## Bob savollariga javoblar

### 1-savol

DNS'dan `web.lab.test` so‘raladi. A record `10.20.1.20` ni qaytaradi. HTTP shu server port 80'ga TCP bilan ulanadi. `/example.txt` — HTTP request path'i.

### 2-savol

Yo‘q. Nom VPC ichki DNS'idagi lab.test zone'ida. Smartfonning DNS tizimi uchun public ro‘yxatdan o‘tkazilmagan.

### 3-savol

300 — TTL, ya’ni odatiy cache muddati sekundda. A — IPv4 record turi, 10.20.1.20 — mos IPv4 address.

### 4-savol

180 sekund qoladi. Qayta foydalanish TTL'ni 300'ga qaytarmaydi, u olingandan boshlab kamayadi.

### 5-savol

absent.lab.test uchun lab.test zone'ida qidiriladi va NXDOMAIN qaytadi; tashqariga uzatilmaydi. aws.amazon.com o‘z zone'idan tashqarida; cache bo‘lmasa DNS forwarder ishlatiladi.

### 6-savol

Name resolution va HTTPS alohida. Bastion host SG'sida Google uchun outbound ruxsat yo‘q. IP ma’lum bo‘lsa ham HTTPS bloklanadi va odatda timeout bo‘ladi.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（M1）](../../../labs/docs/uz/m1.md) · **C6** · [Keyingi sahifa（C7）](07-internal-dns-configuration.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-11-03. AWS DNS, SG va client DNS sozlamalari 2026-11-26 kuni qayta tekshirilgan. Record'lar, zone file va dig natijalari namuna.

- [RFC 1034 Domain Names - Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034.html)
- [RFC 1035 Domain Names - Implementation and Specification](https://www.rfc-editor.org/rfc/rfc1035.html)
- [RFC 9499 DNS Terminology](https://www.rfc-editor.org/rfc/rfc9499.html)
- [RFC 2181 — DNS TTL](https://www.rfc-editor.org/rfc/rfc2181.html#section-8)
- [RFC 2308 — salbiy response cache'i](https://www.rfc-editor.org/rfc/rfc2308.html)
- [RFC 2606 — sinov domain name'lari](https://www.rfc-editor.org/rfc/rfc2606.html)
- [RFC 7766 — DNS uchun TCP](https://www.rfc-editor.org/rfc/rfc7766.html)
- [BIND 9 Configurations and Zone Files](https://bind9.readthedocs.io/en/v9.18.39/chapter3.html)
- [BIND 9 Introduction to DNS and BIND 9](https://bind9.readthedocs.io/en/v9.18.39/chapter1.html)
- [BIND 9 forward / forwarders](https://bind9.readthedocs.io/en/v9.18.39/reference.html#namedconf-statement-forward)
- [BIND 9 dig](https://bind9.readthedocs.io/en/v9.18.39/manpages.html#dig-dns-lookup-utility)
- [AWS Understanding Amazon DNS](https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html)
- [Apple — router va DNS sozlamalari](https://support.apple.com/ja-jp/102766)
- [Chrome — DNS sozlamalari](https://support.google.com/chrome/answer/10468685?hl=ja)
- [AWS Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- [5-bob](05-nginx-static-files.md)
- [Practice P2](../../../labs/docs/uz/p2.md)
