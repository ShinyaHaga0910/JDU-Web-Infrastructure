# 7-bob. Ichki DNS sozlamasi va tekshiruvi

<!-- jdu:top:start -->
[日本語](../ja/07-internal-dns-configuration.md) · **O‘zbekcha** · [Русский](../ru/07-internal-dns-configuration.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Name resolution uchun javob beruvchi DNS va undan foydalanuvchi tomon sozlanadi. Jihozlar tizimida nomlar DNS server'da ro‘yxatga olinadi va Bastion host hamda Web server'dan ishlatiladi.

BIND sozlamalarini, bevosita DNS query'ni, Ubuntu'ning odatiy name resolution jarayonini va nom orqali Web ko‘rishni ketma-ket o‘rganamiz. Har bir amal qaysi server'da ekaniga e’tibor bering.

## 7.1 BIND 9'ning uch sozlama qismi

BIND 9 DNS server'da ishlaydi. Dastur `named`, Ubuntu service'i `named`. BIND — software nomi, named esa bajariladigan dastur yoki service nomi.

Uch qism: umumiy server siyosati, zone ro‘yxati va record'lar. Ubuntu'da asosiy `/etc/bind/named.conf` boshqa configuration file'larni yuklaydi.

| Fayl | Vazifasi |
| --- | --- |
| /etc/bind/named.conf.options | Tinglash IP'si, ruxsat etilgan client'lar, tashqi nom forwarder'i |
| /etc/bind/named.conf.local | lab.test zone'i va zone file joylashuvi |
| /etc/bind/zones/db.lab.test | Zone ma’lumoti va nom–IP kabi record'lar |

Faylni saqlab, tekshirib service'ga qo‘llang. Nginx'dagi kabi saqlangan fayl bilan named ishlatayotgan sozlama alohida. [BIND sozlamasi va zone'lar](https://bind9.readthedocs.io/en/v9.18.39/chapter3.html)

## 7.2 Directive va configuration file mosligi

Avval directive va joyini ko‘ring. `named.conf.options` umumiy sozlamalar, `named.conf.local` zone ro‘yxati. Ikkalasi ham DNS server'da.

**ACL `options { ... }` va `zone "lab.test" { ... }` block'laridan tashqarida aniqlanadi.** `allow-query` kabi directive ACL'ga murojaat qilib query ruxsatini belgilaydi. Hamma sozlama `zone` ichida turmaydi. [BIND block'lari](https://bind9.readthedocs.io/en/v9.18.39/reference.html#namedconf-statement-acl)

Jadval bu misoldagi joylarni beradi. Ba’zi directive bir nechta joyga yoziladi. `allow-transfer` `options` yoki `zone` ichida bo‘lishi mumkin; `zone` ichidagi qiymat shu zone'ga tegishli.

| Directive | Fayl va block | Vazifasi |
| --- | --- | --- |
| 1. acl | named.conf.options, options tashqarisida | Query manbalarining IP ro‘yxatiga nom beradi |
| 2. listen-on / listen-on-v6 | named.conf.options, options ichida | DNS server'da query qabul qiluvchi IP'lar |
| 3. recursion | named.conf.options, options ichida | Tashqi nomlar uchun recursive resolution |
| 4. allow-query | named.conf.options, options ichida | Kim DNS query yubora oladi |
| 5. allow-recursion | named.conf.options, options ichida | Kim recursive resolution ishlata oladi |
| 6. allow-query-cache | named.conf.options, options ichida | Kim cache response oladi |
| 7. forward / forwarders | named.conf.options, options ichida | Tashqi nomlar uchun query manzili va faqat forwarder ishlatish |
| 8. zone / type / file | named.conf.local; zone ichida type va file | Nomlar doirasi, boshqaruv turi va zone file yo‘li |
| 9. allow-transfer | named.conf.local, zone ichida | Kimga to‘liq zone transfer beriladi |
| 10. allow-update | named.conf.local, zone ichida | Kim DNS orqali dynamic record update qila oladi |

Ikki misolni solishtiring, keyin jadval raqamlariga mos izohlarni o‘qing.

### Sozlama A: /etc/bind/named.conf.options

Bu umumiy server sozlamasi. Parchada ACL belgilovchi `acl` va umumiy sozlamalar `options` bir xil tashqi darajada yoziladi.

```text
acl "jdu_clients" {
    127.0.0.1;
    10.20.1.10;
    10.20.1.20;
};

options {
    listen-on { 127.0.0.1; 10.20.2.10; };
    listen-on-v6 { none; };
    recursion yes;
    allow-query { jdu_clients; };
    allow-recursion { jdu_clients; };
    allow-query-cache { jdu_clients; };
    forward only;
    forwarders { 10.20.0.2; };
};
```

`jdu_clients` — IP ro‘yxati nomi. Nomni tanlash mumkin, lekin definition va reference mos bo‘lishi kerak.

### Sozlama B: /etc/bind/named.conf.local

A'dan alohida fayl zone'ni ro‘yxatga oladi. `lab.test` record'lari `/etc/bind/zones/db.lab.test` da saqlanishi belgilangan.

```text
zone "lab.test" {
    type primary;
    file "/etc/bind/zones/db.lab.test";
    allow-transfer { none; };
    allow-update { none; };
};
```

A misoli `zone { ... }` ichiga yozilmaydi. `file` ko‘rsatgan `db.lab.test` alohida fayl. Nom va IP mosligi u yerda yoziladi. Record'lar 7.3-bo‘limda.

### 1. acl: query manbalari ro‘yxati

**ACL** (Access Control List) tomonlarning IP address ro‘yxati. A'dagi `jdu_clients` ichida DNS server o‘zi `127.0.0.1`, Bastion host `10.20.1.10`, Web server `10.20.1.20`.

ACL ta’rifi o‘zi ruxsat bermaydi. 4–6-bandlarda `jdu_clients` ga murojaat qilinib, ro‘yxat tegishli ishlovga qo‘llanadi.

### 2. listen-on / listen-on-v6: tinglanadigan IP address'lar

`listen-on` DNS server'ning qaysi IPv4 address'lari query qabul qilishini belgilaydi. Misolda mahalliy tekshiruv `127.0.0.1` va boshqa server'lar so‘raydigan private IP `10.20.2.10`.

`listen-on-v6` IPv6 tinglash sozlamasi; `none` bilan o‘chirilgan. Bu yerda DNS server IP'lari yoziladi, Bastion host yoki Web server'niki emas.

### 3. recursion: recursive resolution'ni yoqish

`recursion yes;` bilan BIND client nomidan kerakli nom ma’lumotini qidiradi. Masalan, o‘z zone'ida yo‘q `google.com` ni forwarder'dan so‘rashda. Bu `lab.test` o‘z zone record'larini qaytarishdan farq qiladi.

### 4. allow-query: query uchun ruxsat

`allow-query { jdu_clients; };` ACL'dagi client'lardan DNS query'ni oladi, masalan Bastion host `guide.lab.test` A record'ini so‘rasa. `listen-on` qabul qiluvchi IP'ni, bu option source IP'ni belgilaydi.

### 5. allow-recursion: recursive resolution uchun ruxsat

`allow-recursion { jdu_clients; };` 3-banddagi funksiyadan kim foydalanishini belgilaydi. A misolida tashqi nom so‘rovchilari shu ACL bilan cheklangan. `recursion yes` funksiyani yoqadi, `allow-recursion` client'larni cheklaydi.

### 6. allow-query-cache: cache response olishga ruxsat

`allow-query-cache { jdu_clients; };` cache ma’lumoti kimga berilishini belgilaydi. Masalan, avval qidirilgan tashqi nom cache'da bo‘lsa, shu ACL client'iga qaytariladi.

4–6-bandlar query qabul qilish, recursive resolution va cache response uchun. Misolda uchalasida bitta ACL. [BIND access control](https://bind9.readthedocs.io/en/v9.18.39/reference.html#access-control)

### 7. forward / forwarders: tashqi nomlar manzili

`forwarders { 10.20.0.2; };` tashqi nom qidiruv manzilini belgilaydi. Bizda AWS DNS. `forward only;` faqat forwarder ishlatadi va u ishlamasa BIND root DNS'dan o‘zi qidirmaydi. Yaroqli cache ishlatilishi mumkin. [BIND forwarder'lari](https://bind9.readthedocs.io/en/v9.18.39/reference.html#namedconf-statement-forward)

### 8. zone / type / file: zone va fayl yo‘li

`zone "lab.test"` block nomlar doirasini belgilaydi. `type primary;` zone asl ma’lumoti shu server'da boshqarilishini bildiradi. `file` zone file joyini ko‘rsatadi.

`file "/etc/bind/zones/db.lab.test";` yozish va shu joyda to‘g‘ri record saqlash zarur. Faylni `db.lab.test` deb nomlash zone'ni BIND'da ro‘yxatga olmaydi.

### 9. allow-transfer: to‘liq zone transfer uchun ruxsat

**Zone transfer** — zone record'larini boshqa DNS server'ga nusxalash. Masalan, ikki server bir xil javob berishi uchun `lab.test` ma’lumoti ikkinchisiga ko‘chiriladi. To‘liq uzatish **AXFR** deyiladi. [Zone transfer spetsifikatsiyasi](https://www.rfc-editor.org/rfc/rfc5936.html)

`allow-transfer` kimga nusxalash mumkinligini belgilaydi. B'dagi `allow-transfer { none; };` `lab.test` ning to‘liq record'larini hech kimga bermaydi. Ikkinchi DNS server qurilmaydi. P2'da A'dagi `options` ham server darajasida transfer'ni o‘chiradi.

| Query | So‘ralgan ma’lumot | Lab qarori |
| --- | --- | --- |
| Odatiy A record query | guide.lab.test IPv4 address'i | Ruxsat etilgan client'ga javob |
| Zone transfer query (AXFR) | lab.test barcha record'lari | allow-transfer ruxsat bermaydi |

Zone transfer taqiqlansa ham A query ishlaydi. 7-banddagi `forwarders` name resolution uchun, zone nusxasi uchun emas. [BIND zone transfer sozlamasi](https://bind9.readthedocs.io/en/v9.18.39/reference.html#namedconf-statement-allow-transfer)

### 10. allow-update: dynamic record update uchun ruxsat

`allow-update` DNS orqali record qo‘shish yoki o‘zgartirishga ruxsatni belgilaydi. B'dagi `allow-update { none; };` buni taqiqlaydi. Administratorning zone file'ni tahrirlab, tekshirib qayta yuklashi alohida jarayon.

## 7.3 Zone file'ga nom va IP address yozish

7.2 B misolidagi `file` ko‘rsatgan **`/etc/bind/zones/db.lab.test`** ni ko‘ramiz. Bu `named.conf.options` va `named.conf.local` dan alohida fayl bo‘lib, SOA, NS va A record'lar shu yerda.

**Misol C. DNS server'dagi /etc/bind/zones/db.lab.test.**

```text
$ORIGIN lab.test.
$TTL 300
@ IN SOA dns.lab.test. hostmaster.lab.test. (
    2026112701 3600 600 604800 300 )
@ IN NS dns.lab.test.
dns   IN A 10.20.2.10
guide IN A 10.20.1.20
```

`$ORIGIN lab.test.` bazaviy nom. `guide IN A 10.20.1.20` Web server private IP'sini `guide.lab.test` nomiga bog‘laydi. `@` bazani, ya’ni `lab.test.` ni bildiradi. SOA, NS va TTL 6-bobdagidek o‘qiladi.

Zone o‘zgarganda SOA serial'ini oshiring. Syntax to‘g‘ri bo‘lsa ham noto‘g‘ri IP javobga chiqadi. Nom, baza va IP'ni alohida tekshiring.

## 7.4 DNS tekshiruvi va client sozlash tartibi

DNS server'ning uch faylini ko‘rdik. Endi javobni tekshiramiz, keyin source OS doim shu DNS'dan foydalanishini sozlaymiz.

Bastion host browser'ida `http://guide.lab.test/example.txt` ochilsa, avval `guide.lab.test` IP'si aniqlanadi va Web server'ga ulanish boshlanadi. **DNS server sozlamasi** va **shu DNS'ni so‘raydigan source OS sozlamasi** kerak.

Source — nom bilan aloqani boshlovchi kompyuter. Bastion host browser'i ham, DB'ga ulanadigan Web server ham DNS client'i bo‘ladi. Bitta server o‘z service'ini beradi va boshqa service'dan foydalanadi.

| Joy | Sozlama | Lab misoli |
| --- | --- | --- |
| DNS server BIND'i | Nom–IP, ruxsat etilgan client, tashqi forwarder | guide.lab.test uchun 10.20.1.20 |
| Source OS: Bastion host va Web server | Odatiy DNS server | Ichki DNS 10.20.2.10 |
| Bastion host browser'i | OS name resolution'ini ishlatish | Tayyor sozlama, qo‘shimcha o‘zgarish yo‘q |

**Source OS'dagi `10.20.2.10` so‘raladigan DNS server IP'si. Web server IP'si `10.20.1.20` boshqa vazifada.** Nom va ulanish IP'si mosligini DNS boshqaradi. OS qaysi DNS'ga murojaat qilishini bilishi kifoya.

OS `/etc/hosts` fayliga nom va IP yozish ham mumkin, ammo Lab'da bunday qilmaymiz. Bastion hosts file'iga `guide.lab.test` va `10.20.1.20` yozilsa, DNS'siz nom ishlashi mumkin. Bu ichki DNS javobini tasdiqlamaydi. [Ubuntu name resolution va hosts](https://ubuntu.com/server/docs/explanation/networking/configuring-networks/)

Avval DNS javobini tekshiring, keyin source OS odatiy DNS'ini o‘zgartiring. 7.5–7.8 tartibi quyida.

| Bo‘lim | Ish joyi | Maqsad |
| --- | --- | --- |
| 7.5 | DNS server | Sozlamani tekshirish, qo‘llash va mahalliy javobni sinash |
| 7.6 | Bastion host va Web server | dig'da DNS'ni aniq ko‘rsatib masofadan javobni tekshirish |
| 7.7 | Bastion host va Web server | Ubuntu'ning odatiy DNS sozlamasi va resolution natijasini tekshirish |
| 7.8 | Bastion host | Browser'da nom orqali Web sahifani ochish |

**dig DNS query yuborib response ko‘rsatadi. U DNS record'larini yoki source OS sozlamasini o‘zgartirmaydi.** 7.5–7.6 query tekshiruvi va 7.7 OS sozlamasini ajrating.

## 7.5 DNS server'da configuration'ni tekshirish va qo‘llash

Bastion host va Web server default DNS'ini o‘zgartirishdan oldin server o‘z ma’lumotini to‘g‘ri o‘qisin. Erta o‘zgartirsangiz, name resolution hali tayyor bo‘lmagan DNS'ga bog‘liq bo‘ladi.

Bu bo‘limda DNS server'da ishlaymiz. 7.2–7.3 sozlamalarini tekshiring, named'ni restart qiling va server o‘zidan javobni tekshiring.

![DNS server'da fayllar tekshiriladi, named restart qilinadi va terminal'dan dig 127.0.0.1 ga query yuboradi.](../../assets/figures/ch07-fig01-server-check-uz.svg)

**7-1-rasm. Sozlamani qo‘llab o‘ziga query yuborish.** ① Fayllarni tekshiring. ② named'ni restart qiling. ③ Shu server terminal'idan query yuboring. ④ Yozilgan Web server IP'si qaytishini tekshiring. Ko‘k — yuklash, yashil — DNS query va response.

**Bajarish joyi: DNS server boshqaruv terminal'i. Syntax tekshiruvi.**

```bash
sudo named-checkconf -z
sudo named-checkzone lab.test /etc/bind/zones/db.lab.test
```

`named-checkconf` BIND configuration'ni tekshiradi. `-z` primary zone yuklanishini ham tekshiradi. `named-checkzone` berilgan zone nomi va faylini birga tekshiradi. Xatodagi fayl yoki qatorni tuzatib qayta sinang. [BIND tekshiruv command'lari](https://bind9.readthedocs.io/en/v9.18.39/manpages.html)

Xato bo‘lmasa `sudo systemctl restart named` bilan named'ni restart qiling. Ubuntu systemd process'ni to‘xtatib qayta ishga tushiradi. Yangi named configuration va zone file'ni o‘qiydi va o‘zgargan sozlamani ishlatadi. [systemctl bilan service restart](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html#restart%20PATTERN%E2%80%A6)

**Bajarish joyi: DNS server boshqaruv terminal'i. Tekshiruv muvaffaqiyatidan keyin.**

```bash
sudo systemctl restart named
systemctl is-active named
sudo ss -lntup
```

`systemctl is-active named` chiqishida `active` ni tekshiring. `ss` orqali named private IP `10.20.2.10` va `127.0.0.1` ning 53-port'ida UDP hamda TCP qabul qilishini ko‘ring. TCP odatda `LISTEN`, UDP `UNCONN` ko‘rinadi.

Hozircha DNS server'da ishlaymiz. Bastion host va Web server OS DNS sozlamasi hali o‘zgarmaydi.

**dig**'da nomning A record'ini so‘rang. Javob terminal'da chiqadi. Bu fayl tekshiruvidan alohida ravishda ishlab turgan DNS javob berishini tekshiradi. [dig qo‘llanishi](https://bind9.readthedocs.io/en/v9.18.39/manpages.html#dig-dns-lookup-utility)

**Bajarish joyi: DNS server boshqaruv terminal'i. Mahalliy BIND'ga query.**

```bash
dig @127.0.0.1 guide.lab.test A
```

`@` dan keyin DNS IP'si, `guide.lab.test` — nom, `A` — IPv4 record turi. `127.0.0.1` command bajarilayotgan DNS server'ni bildiradi.

Mahalliy response boshqa server'larga access borligini ko‘rsatmaydi. 7.6 da command Bastion host va Web server'da bajariladi.

## 7.6 Source server'lardan dig bilan tekshirish

Mahalliy javobdan keyin Bastion host va Web server terminal'larida ichki DNS `10.20.2.10` ni aniq ko‘rsating. OS default DNS'i bu bosqichda o‘zgarmaydi.

![Bastion host va Web server dig orqali 10.20.2.10 ga so‘rov yuboradi va 10.20.1.20 ni tekshiradi.](../../assets/figures/ch07-fig02-client-check-uz.svg)

**7-2-rasm. Ikki source server'dan bevosita DNS query.** Chapdagi ikkala terminal'da `dig` ning `@10.20.2.10` parametri orqali o‘ngdagi DNS'ga murojaat qiling. Nom va IP javobini UDP hamda TCP'da tekshiring. Odatiy OS DNS o‘zgarmaydi.

**Bajarish joyi: Bastion host terminal'i. Yozilgan namuna nomga query.**

```bash
dig @10.20.2.10 guide.lab.test A
dig @10.20.2.10 guide.lab.test A +tcp
```

Birinchi qator ichki DNS `10.20.2.10` dan `guide.lab.test` IPv4 address'ini so‘raydi. Javobdagi `10.20.1.20` Web server IP'si, query yuborilgan DNS IP'sidan farq qiladi.

`@10.20.2.10` faqat shu dig query'ga tegishli. OS odatiy DNS sozlamasini o‘zgartirmaydi.

Birinchi qator odatda UDP. Ikkinchi qatordagi `+tcp` TCP orqali DNS port 53'ga murojaat qiladi. UDP response TCP ishlashini tasdiqlamaydi.

**Misol: response'ning muhim qismi.**

```text
status: NOERROR
flags: qr aa rd ra
guide.lab.test.  300  IN  A  10.20.1.20
SERVER: 10.20.2.10#53
```

`SERVER` — haqiqiy DNS, `NOERROR` — natija, `aa` — server boshqaradigan zone asosida javob. A record o‘ngida IPv4, 300 — TTL. Nom to‘g‘ri bo‘lsa ham response qaysi DNS'dan kelganini tekshiring.

NXDOMAIN — nom yo‘q, REFUSED — siyosat bo‘yicha rad, timeout — vaqtida response yo‘q. AXFR sinovida shu client'dan odatiy query muvaffaqiyati va transfer'ning aniq rad etilishini birga tekshiring. Timeout rad etish va aloqa yo‘qligini ajratmaydi.

## 7.7 Client Ubuntu OS'ida odatiy DNS'ni sozlash

### Har query'da ko‘rsatishdan OS sozlamasiga o‘tish

`dig @10.20.2.10 ...` DNS'ni faqat o‘sha command uchun belgilaydi. Bu muvaffaqiyat browser va application ham shu DNS'ni odatda ishlatishini ko‘rsatmaydi.

Browser'da URL bilan DNS IP'si har gal kiritilmaydi. Browser OS resolution'idan foydalanadi va OS oldindan sozlangan DNS'ga query yuboradi. Shuning uchun DNS source OS'ida sozlanadi.

Ubuntu'da **Netplan** network konfiguratsiyasini boshqaradi, **systemd-resolved** name resolution service'ini ishlatadi. Bastion host va Web server'da upstream DNS sifatida `10.20.2.10` ni belgilang. Ikki client OS'i sozlanadi, BIND fayllari emas.

![Bastion host va Web server Netplan fayliga DNS 10.20.2.10 yozadi va OS'ga qo‘llaydi.](../../assets/figures/ch07-fig03-resolver-uz.svg)

**7-3-rasm. Har bir OS uchun DNS sozlash.** ① Netplan fayliga DNS IP'sini yozing. ② Shu OS'ga qo‘llang. ③ Amaldagi DNS `10.20.2.10` ekanini tekshiring. Ikkala server'da bajaring.

**Sozlama misoli: mavjud network interface sozlamasining bir qismi.**

```yaml
dhcp4: true
dhcp4-overrides:
  use-dns: false
nameservers:
  addresses: [10.20.2.10]
```

`dhcp4: true` DHCP orqali IP olishni saqlaydi. `use-dns: false` DHCP bergan DNS'ni qabul qilmaydi. `nameservers` odatiy DNS'ni beradi. U Bastion host IP'si emas. Nom–Web IP yozuvlari bu faylga yozilmaydi. Mavjud interface nomi va boshqa sozlamalarni saqlang. [Netplan DNS sozlamasi](https://netplan.readthedocs.io/en/stable/netplan-yaml/)

Saqlagach `sudo netplan generate` bilan configuration yarating va tekshiring, `sudo netplan apply` bilan qo‘llang. Saqlashning o‘zi live DNS'ni o‘zgartirmaydi. dig saqlash yoki qo‘llash uchun ishlatilmaydi.

### Sozlangan DNS'ni tekshirish

Qo‘llagach quyidagi ikki jihatni tekshiring.

**Bajarish joyi: Bastion host va Web server terminal'lari.**

```bash
resolvectl dns
getent ahostsv4 guide.lab.test
```

`resolvectl dns` amaldagi DNS sozlamasini ko‘rsatadi. Upstream DNS `10.20.2.10` ekanini tekshiring. `getent ahostsv4` odatiy OS resolution orqali IPv4'ni ko‘rsatadi. `guide.lab.test` holatida DNS Web server `10.20.1.20` ni qaytaradi.

getent hosts ma’lumotini ham o‘qiydi, shuning uchun natija ichki DNS ishlatilganini yakka o‘zi isbotlamaydi. Hosts bilan almashtirmay, Netplan, resolvectl va olingan IP'ni solishtiring. [systemd-resolved ishlashi](https://www.freedesktop.org/software/systemd/man/latest/systemd-resolved.service.html)

## 7.8 Mavjud Web'ga nom orqali ulanish

Bastion host browser'ida IP va nom orqali bir faylni oching, masalan `http://10.20.1.20/example.txt` va `http://guide.lab.test/example.txt`. Nomli URL avval resolution bajaradi, keyin shu Web server'ga ulanadi.

![Bastion host browser'i guide.lab.test nomini ichki DNS orqali hal qilib, 10.20.1.20 ga HTTP bilan ulanadi.](../../assets/figures/ch07-fig04-browser-fqdn-uz.svg)

**7-4-rasm. Bastion host browser'idan FQDN orqali ulanish.** URL'dagi `guide.lab.test` — FQDN. ① OS nomni ichki DNS'dan so‘raydi. ② `10.20.1.20` IP keladi. ③ Browser port 80'ga HTTP request yuboradi. ④ Response oladi. Yashil — resolution, ko‘k — Web aloqasi.

Bastion host Firefox'i OS resolution'iga tayyorlangan. Mustaqil tashqi DNS dastlab o‘chirilgan, shuning uchun browser'ga IP qo‘shmaysiz. Query 7.7 da sozlangan OS orqali ketadi.

RDP tasvirini ko‘rsatuvchi PC va browser'ni ishlatuvchi Bastion host alohida. Bastion host OS sozlamasi PC OS yoki browser DNS'ini o‘zgartirmaydi.

Keyin application DB'ga ulanganda Web server DB nomini o‘zi hal qiladi. Har nom ishlatuvchi server'da sozlama va natijani alohida tekshiring.

Practice va Mission 2 ichki DNS nomlarini Bastion host va Web server'ning odatiy resolution'iga qo‘shadi. Ular internetdagi smartfonlarga e’lon qilinmaydi.

## Bob yakunidagi savollar

### 1-savol

Zone ro‘yxati va zone file nima belgilaydi?

### 2-savol

`dig @10.20.2.10 guide.lab.test A` ishlasa, Bastion host browser'i ham shu DNS'ni ishlatadimi?

### 3-savol

AXFR timeout bo‘lsa, BIND zone transfer'ni aniq rad etdi deya olamizmi?

## Bob savollariga javoblar

### 1-savol

Zone ro‘yxati nomlar doirasi, boshqaruv turi va record faylini belgilaydi. Zone file boshqaruv ma’lumoti va record'larni saqlaydi.

### 2-savol

Yo‘q. dig query yuboradi. @ faqat shu query uchun, OS sozlamasi o‘zgarmaydi. Odatiy DNS Netplan'da sozlanadi, resolvectl bilan tekshiriladi. getent va nomli HTTP natijasini ham ko‘ring.

### 3-savol

Yo‘q, aloqa yo‘q bo‘lishi ham mumkin. Odatiy query ishlashi va AXFR aniq rad etilishini birga tekshiring.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（C6）](06-dns-name-resolution.md) · **C7** · [Keyingi sahifa（P2）](../../../labs/docs/uz/p2.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-11-03. dig va OS resolution 2026-11-05, zone transfer 2026-11-13, fayl joylashuvi 2026-11-27 kuni qayta tekshirilgan. Sozlamalar va chiqishlar namuna.

- [BIND sozlamasi va zone'lar](https://bind9.readthedocs.io/en/v9.18.39/chapter3.html)
- [RFC 5936 DNS Zone Transfer Protocol (AXFR)](https://www.rfc-editor.org/rfc/rfc5936.html)
- [BIND configuration ma’lumotnomasi](https://bind9.readthedocs.io/en/v9.18.39/reference.html)
- [BIND command'lari](https://bind9.readthedocs.io/en/v9.18.39/manpages.html)
- [Ubuntu name resolution va hosts](https://ubuntu.com/server/docs/explanation/networking/configuring-networks/)
- [Netplan YAML sozlamasi](https://netplan.readthedocs.io/en/stable/netplan-yaml/)
- [systemd-resolved](https://www.freedesktop.org/software/systemd/man/latest/systemd-resolved.service.html)
- [6-bob](06-dns-name-resolution.md)
- [Practice P2](../../../labs/docs/uz/p2.md)
