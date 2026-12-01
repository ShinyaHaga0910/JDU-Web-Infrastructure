# 4-bob. HTTP orqali sahifani so‘rash

<!-- jdu:top:start -->
[日本語](../ja/04-http-requests-and-responses.md) · **O‘zbekcha** · [Русский](../ru/04-http-requests-and-responses.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Jihozlar ro‘yxati ochilganda browser nom va sonni ko‘rsatadi. U sahifani Web server'dan so‘raydi va qaytgan ma’lumotni ekranga chiqaradi.

**HTTP** (Hypertext Transfer Protocol) browser va Web server o‘rtasidagi xabar formatini belgilaydi. Browser **request** yuboradi, Web server **response** qaytaradi.

Web server'dagi `example.txt` dan qisqa matn olishni HTTP/1.1 misolida ko‘ramiz. Jihozlar application'i ham browser request'i va server response'idan foydalanadi.

- URL ulanish manzili va so‘ralgan resursni qanday ko‘rsatadi?
- TCP ulanishi va HTTP request nimasi bilan farq qiladi?
- Request va response ichida nima bor?
- 404 response va response yo‘qligi qanday farqlanadi?
- Browser ekrani va curl chiqishi nimani ko‘rsatadi?

## 4.1 URL orqali manzil va resursni ko‘rsatish

Browser address qatoriga kiritilgan `http://...` — **URL** (Uniform Resource Locator). U protocol, manzil, port va so‘ralgan resurs kabi ma’lumotlarni belgilaydi.

PC'dan Web server public IP'si orqali namuna faylni so‘raydigan URL'ni ko‘ramiz.

**URL misoli: public IP hujjat uchun namuna.**

```text
http://203.0.113.20:80/example.txt
```

![URL qismlari: http, Web server public IP'si, port 80 va example.txt path'i.](../../assets/figures/ch04-fig01-url-uz.svg)

**4-1-rasm. URL'ning to‘rt qismi.** `http` — protocol, `203.0.113.20` — Web server, `80` — port, `/example.txt` — resurs path'i. Amalda muhitingizga berilgan public IP'dan foydalaning.

### IP address va path

IP address Web server'ni, **path** undan so‘ralgan resursni belgilaydi. Bir server'da `/example.txt` orqali namuna matnni, `/` orqali bosh sahifani so‘rash mumkin.

URL path'i storage'dagi absolute path bilan bir xil bo‘lishi shart emas. Web server sozlamasi `/example.txt` ni faylga moslaydi yoki ishlov berish uchun application'ga beradi. Browser resursni so‘raydi, server esa ishlov usulini belgilaydi.

### Port ko‘rsatilmagan URL

HTTP URL'da port yozilmasa, odatda 80 ishlatiladi. Quyidagi ikkisi bir server, port va path'ni bildiradi.

```text
http://203.0.113.20:80/example.txt
http://203.0.113.20/example.txt
```

Boshqaruv sahifasi uchun 8080-port ishlatilsa, URL'ga `:8080` qo‘shing. HTTP port'siz URL 80-port'ga yo‘naladi. [HTTP URL va default port](https://www.rfc-editor.org/rfc/rfc9110.html#section-4.2.1)

## 4.2 Ulangandan keyin HTTP request yuborish

### TCP connection o‘rnatish

PC browser'ida HTTP URL birinchi marta ochilganda server'ning TCP 80-port'iga ulanish o‘rnatiladi. TCP ikki tomonda uch bosqichli **three-way handshake** bajaradi.

① PC **SYN** yuborib ulanishni so‘raydi.

② Web server **SYN＋ACK** bilan request kelganini tasdiqlab, o‘z tomonidagi aloqani boshlaydi.

③ PC **ACK** bilan server javobini tasdiqlaydi.

Ikki tomon tartibni boshqarish uchun boshlang‘ich sequence raqamlarini almashadi. Ulanish o‘rnatilgach, browser masalan `GET /example.txt HTTP/1.1` yuboradi. Keyingi request ham shu TCP ulanishidan foydalanishi mumkin. [RFC 9293 — TCP ulanishi](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.5)

![PC va Web server SYN, SYN＋ACK, ACK almashadi, keyin HTTP request va response o'tadi.](../../assets/figures/ch04-fig02-roundtrip-uz.svg)

**4-2-rasm. Three-way handshake va HTTP.** Yuqoridan pastga o‘qing: dastlabki uchta strelka TCP ulanishi, oxirgi ikkitasi HTTP xabarlari yo‘nalishi.

### HTTP xabarini TCP orqali tashish

HTTP/1.1 request'ining boshlang‘ich qatori va header'lari TCP'ga bayt oqimi sifatida beriladi. TCP oqimni zarur bo‘lsa bo‘ladi. Uzatiladigan har bir qism **TCP segment** deyiladi.

**TCP header** source va destination port hamda sequence raqamlarini saqlaydi. Keyin **TCP data** keladi va unda HTTP method'lari `GET` yoki `POST`, response `200 OK`, HTTP header va body tashiladi.

![HTTP request'i ikki TCP segment'ga bo‘lingan. Har birida TCP header va HTTP ma’lumotining bir qismi bor.](../../assets/figures/ch04-fig03-tcp-data-uz.svg)

**4-3-rasm. TCP ichida HTTP.** Misolda HTTP `Host:` qatori o‘rtadan bo‘lingan. TCP data'ni dasturga tartib bilan yetkazadi. Web server baytlarni boshlang‘ich qator, header va body sifatida o‘qiydi.

Network'da TCP segment IP packet ichida boradi. Bo‘lishni TCP belgilaydi, shuning uchun bitta HTTP xabari bir nechta segmentga yoyilishi mumkin. [RFC 9293 — TCP](https://www.rfc-editor.org/rfc/rfc9293.html#section-2.2) · [RFC 9112 — HTTP/1.1 xabar formati](https://www.rfc-editor.org/rfc/rfc9112.html#section-2.1)

## 4.3 Request maqsadini GET va POST orqali bildirish

Manzil va path bilan birga, bajariladigan amal ham beriladi. Buni **HTTP method** belgilaydi. Bu bobda **GET** va **POST**ni o‘rganamiz.

GET ma’lumotni oladi. POST ma’lumot yuborib, unga ishlov berishni so‘raydi. Ikki method'ni taqqoslaymiz.

| Method | Request maqsadi | Jihozlar tizimidagi misol |
| --- | --- | --- |
| GET | Sahifa yoki fayl mazmunini olish | Jihozlar ro‘yxatini ochish |
| POST | Data yuborish va ishlov so‘rash | Nom va sonni kiritib saqlash |

### GET: sahifa yoki fayl olish

Jihozlar ro‘yxati yoki example.txt uchun GET ishlatiladi. Browser address qatoriga URL yozib ochish ham odatda GET yuboradi. [GET method'i](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods/GET)

**GET request namunasi: terminal command'i emas.**

```text
GET /example.txt HTTP/1.1
Host: 203.0.113.20
```

`GET` — olish amali, `/example.txt` — so‘ralgan resurs, `HTTP/1.1` — HTTP versiyasi. Web server birinchi qatordan amal va resursni aniqlaydi.

`Host: 203.0.113.20` — request **header**'laridan biri. Header formati `field-name: value` bo‘lib, manzil kabi qo‘shimcha ma’lumotni beradi. Misolda Host header'iga URL'dagi Web server IP address'i yoziladi.

URL'da nom ishlatilsa, Host header'i shu nomni oladi. Web server bir mashinada bir nechta sayt bo‘lganda uni tanlash uchun ishlatadi. DNS nomdan IP topadi; Host esa qaysi sayt so‘ralganini bildiradi. [Web server request'ga qanday ishlov beradi](https://nginx.org/en/docs/http/request_processing.html)

Host va boshqa header'lar GET va POST'da ishlatiladi. Method maqsad, header qo‘shimcha ma’lumot beradi. Header'lardan keyin bo‘sh qator, body mavjud bo‘lsa, keyin data keladi.

### POST: data yuborish va ishlov so‘rash

Yangi jihoz qo‘shishda browser'da nom va sonni kiritib «Saqlash» bosiladi. Web server'ga data yuborib ro‘yxatdan o‘tkazish so‘raladi. Buning uchun POST ishlatiladi. [POST method'i](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods/POST)

POST nom va son kabi data'ni request **body**'sida yuboradi. Application data'ga ishlov berib browser'ga response qaytaradi. POST saqlashdan tashqari ko‘plab amallar uchun ishlatiladi.

![POST request line'ida method, path, HTTP versiyasi, keyin header'lar, bo‘sh qator va jihoz nomi hamda soni bor body.](../../assets/figures/ch04-fig04-request-uz.svg)

**4-4-rasm. HTTP request tuzilishi.** **Request line** method bilan boshlanadi. POST misolida bo‘sh qatordan keyin kiritilgan data keladi. Yuqoridagi GET misoli header'lardan keyingi bo‘sh qator bilan tugaydi. [RFC 9112 — request line](https://www.rfc-editor.org/rfc/rfc9112.html#section-3)

Browser'da ro‘yxatni ko‘rish va data yuborib saqlash maqsadlari farq qiladi. Public ro‘yxat GET orqali olinadi, Bastion host browser'idagi boshqaruv sahifasi POST orqali yuboradi.

## 4.4 HTTP response natija va data'ni o‘z ichiga oladi

### Response'ni curl bilan ko‘rsatish

**curl** URL orqali data oladigan command. `-i` response header'larini body bilan birga ko‘rsatadi.

Web server'dagi `/example.txt` yo‘li `School inventory server` matn qatorini qaytaradigan qilib sozlangan deb olaylik. Bastion host terminal'idagi command Web server'ning 80-port'iga request yuboradi.

**Bajarish joyi: Bastion host terminal'i.** Manzil Web server private IP'si. Yo‘l 4-6-rasmda.

```bash
curl -i http://10.20.1.20/example.txt
```

**Command natijasi misoli. Sana va ba’zi boshqa header'lar olib tashlangan.**

```text
HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 24

School inventory server
```

Terminal'da status, header'lar, bo‘sh qator va body ketma-ket chiqadi. Browser sahifa qilib chizgan matnni curl bevosita matn qilib beradi.

### Response'ning uch qismi

Birinchi `HTTP/1.1 200 OK` — natijani bildiruvchi **status line**. `200` muvaffaqiyatni bildiruvchi **status code**; `OK` holat tavsifi.

`Content-Type` va `Content-Length` response header'lari. `Content-Type: text/plain` body oddiy matn ekanini, `Content-Length: 24` uzunlikni baytlarda bildiradi. Bu body oxirgi newline bilan 24 bayt.

Header'lardan keyin bo‘sh qator va **body** keladi. Misolda `School inventory server` — olingan data. Header data turi kabi ma’lumotni, body esa data'ning o‘zini beradi.

![HTTP response status line, header va body qismlari izohlariga bog‘langan.](../../assets/figures/ch04-fig05-response-uz.svg)

**4-5-rasm. HTTP response tuzilishi.** Chapda olingan data, o‘ngda izoh. Request boshlanishida method, response boshlanishida natija bor. Har ikkala xabarda header'lardan keyin bo‘sh qator va, mavjud bo‘lsa, body keladi.

### Browser body turiga qarab ko‘rsatadi

Browser odatda body matnini ko‘rsatadi. `200 OK` va `Content-Type` kabi header'lar sahifada chiqmaydi; browser ulardan data'ga qanday ishlov berishni tanlash uchun foydalanadi.

HTML sahifasi uchun masalan `Content-Type: text/html` ishlatiladi. Browser HTML'dan matn va link'larni joylaydi. Rasm yoki CSS ko‘rsatilsa, ularni olish uchun qo‘shimcha request yuborishi mumkin. [HTTP request va response](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages)

## 4.5 Status code va aloqa uzilishini ajratish

### Response kelgandagi natijani o‘qish

HTTP status code Web server'ning request uchun bergan natijasini bildiradi. Quyida kursda uchraydigan misollar.

| Status | Ma’nosi |
| --- | --- |
| `200 OK` | Request muvaffaqiyatli. GET natijasi odatda body'da |
| `302 Found` | Boshqa URL'ga o‘ting. Manzil Location header'ida |
| `403 Forbidden` | Request tushunildi, access rad etildi |
| `404 Not Found` | Resurs topilmadi yoki uning mavjudligi yashirildi |
| `500 Internal Server Error` | Server xatosi tufayli request yakunlanmadi |
| `502 Bad Gateway` | Proxy Web server upstream server yoki application'dan to‘g‘ri response olmadi |

Noto‘g‘ri path uchun 404 kelsa, qaysidir HTTP server request'ni qabul qilib javob bergan. U kutilgan server ekanini URL manzili bilan tekshiring.

302 bo‘lsa, browser Location URL'ini avtomatik ochishi mumkin. Birinchi response 302 bo‘lsa ham ekranda yangi sahifa chiqadi. Kod va yakuniy sahifani alohida o‘qing. [HTTP status code'lari](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)

### HTTP response kelmasa

**Connection refused** — TCP ulanishi qabul qilinmagan. **Timeout** — ulanish yoki response belgilangan vaqtda kelmagan. Bular HTTP status code emas; response yo‘q bo‘lsa 200 yoki 404 ham bo‘lmaydi.

SG traffic'ni o‘tkazmaganda va Web software request'ga 403 qaytarganda turli narsalar tekshiriladi. 403'ni SG hosil qilmaydi.

Timeout route muammosi, server o‘chishi yoki kechikishni yakka o‘zi aniqlamaydi. Avval HTTP response kelganini, kelgan bo‘lsa status va body'ni aniqlang.

## 4.6 Browser va curl natijasini solishtirish

### Natijani ko‘rsatish usullari

4.4-bo‘limda Bastion host'da `curl -i` bajarilgan. Browser data'dan sahifa chizadi; `curl -i` status, header va body'ni matn qilib beradi. Chiqishda Web server qaytargan response ko‘rinadi. [curl'da response header'larini chiqarish](https://curl.se/docs/manpage.html#-i)

`curl -i` odatda 302'dan keyingi URL'ni avtomatik olmaydi va birinchi response'ni ko‘rsatadi.

### Bir resursni turli joylardan tekshirish

| Manba | URL va kirish nuqtasi |
| --- | --- |
| PC browser'i | `http://203.0.113.20/example.txt` kabi public IP va port 80 |
| Bastion host browser'i yoki curl | `http://10.20.1.20/example.txt` bilan Web private IP va port 80 |
| Web server'ning curl'i | `http://127.0.0.1/example.txt` shu server port 80'ga |

Jadvaldagi `203.0.113.20` tushuntirish uchun public IP. Ulanishda EC2'dagi «Public IPv4 address»ni tekshirib, uning qiymatini qo‘ying.

![Bir AWS VPC'dagi Bastion host curl'i Web server 10.20.1.20 manzilining 80-port'iga request yuboradi va response oladi.](../../assets/figures/ch04-fig06-internal-http-uz.svg)

**4-6-rasm. Bastion host va Web server ichki aloqasi.** Chapdagi Bastion host'da `curl` bajariladi. Request VPC ichida `10.20.1.20` ning 80-port'iga yetadi; response shu TCP connection orqali qaytadi.

PC tekshiruvi internetdan, Bastion host tekshiruvi VPC ichidan access'ni ko‘rsatadi. Web server'dagi mahalliy muvaffaqiyat PC'dan ham yetib borilishini isbotlamaydi.

## 4.7 HTTP ulanishi va encryption

Misollarda HTTP request va response'ni `http://` orqali o‘rganamiz. Muvaffaqiyat sahifa yoki data qaytishini bildiradi. `http://` aloqasi o‘zi encryption bermaydi.

Internet Web service'larida **HTTPS** TLS bilan aloqani himoyalaydi. URL `https://` bilan boshlanadi, port berilmasa odatda 443. Server'da TLS va certificate sozlanadi. HTTP xabarlari va ularni himoyalash mexanizmini alohida tushuning. [HTTP va HTTPS](https://www.rfc-editor.org/rfc/rfc9110.html#section-4.2.2)

5-bobda Nginx HTTP request'ga fayl qaytarishi va uning sozlamalari ko‘riladi.

## Bob yakunidagi savollar

### 1-savol

`http://203.0.113.20:80/example.txt` dagi IP address, port raqami va `/example.txt` nimani belgilaydi?

### 2-savol

HTTP response status, header va body qanday ma’lumot beradi?

### 3-savol

404 olganda va timeout sabab response olmaganda qanday xulosalar chiqarish mumkin?

### 4-savol

`curl -i` dagi `-i` nimani ko‘rsatadi?

## Bob savollariga javoblar

### 1-savol

IP Web server'ni, 80 uning port'ini, `/example.txt` so‘ralgan resurs path'ini belgilaydi.

### 2-savol

Status natijani, header body turi kabi tavsifni, body matn yoki HTML data'sini beradi. Header va body orasida bo‘sh qator bor.

### 3-savol

404'da HTTP request'ga 404 qaytargan tomon mavjud. Timeout qayerda kutish bo‘lganini yoki request HTTP ishloviga yetganini ko‘rsatmaydi.

### 4-savol

Body bilan birga response header'larini ko‘rsatadi. Status va Content-Type kabi ma’lumotlar ham o‘qiladi.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（M0）](../../../labs/docs/uz/m0.md) · **C4** · [Keyingi sahifa（C5）](05-nginx-static-files.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-11-24. URL, request, response va body tushuntirish uchun misollar.

- [RFC 9293 Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293.html)
- [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- [RFC 9112 HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112.html)
- [MDN HTTP messages](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages)
- [MDN HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)
- [MDN GET](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods/GET)
- [MDN POST](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods/POST)
- [Nginx How nginx processes a request](https://nginx.org/en/docs/http/request_processing.html)
- [curl manual](https://curl.se/docs/manpage.html)
- [RFC 5737 — hujjatlar uchun IPv4 address'lar](https://www.rfc-editor.org/rfc/rfc5737.html)
- [3-bob](03-connecting-and-working.md)
