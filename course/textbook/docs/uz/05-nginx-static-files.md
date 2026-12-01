# 5-bob. Nginx orqali static file serving

<!-- jdu:top:start -->
[日本語](../ja/05-nginx-static-files.md) · **O‘zbekcha** · [Русский](../ru/05-nginx-static-files.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Jihozlar tizimida browser request'ini qabul qilib sahifa yoki rasm qaytaradigan kirish kerak. Web server'dagi **Nginx** («engine x») shu vazifani bajaradi.

Nginx saqlangan qisqa matnni browser'ga qaytarishini ko‘ramiz. Bu **static file serving**. Fayl joyi, configuration va read permission'ni bog‘lab, service holati va log'lardan tekshiramiz.

## 5.1 Saqlangan faylni HTTP orqali yetkazish

Jihozlar tizimi haqida `example.txt` fayliga yozilgan bir qatorli matnni ko‘ramiz.

**Namuna: Web server'da saqlanadigan fayl mazmuni.**

```text
School inventory server
```

Browser fayl URL'ini ochganda Web server'ga GET yuboradi. Nginx mos faylni storage'dan o‘qib, data'ni HTTP response body'sida qaytaradi. Browser body'ni ko‘rsatadi.

Static file serving tayyor fayllarni qaytaradi: matn, HTML, rasm yoki CSS. «Static» saqlangan mazmundan foydalanishni anglatadi. Administrator faylni o‘zgartirsa, keyingi request yangi mazmun oladi.

![Bastion host browser'i Nginx'ga GET yuborib, saqlangan fayl mazmunini response'da oladi.](../../assets/figures/ch05-fig01-static-flow-uz.svg)

**5-1-rasm. Static file browser'ga qanday yetadi.** Chapda Bastion host browser'i, o‘ngda EC2 Web server. Ko‘k — VPC ichidagi HTTP, yashil — server ichida faylni o‘qish va mazmunni uzatish. Nginx va fayl o‘ngdagi server'da.

Keyin DB'dan jihoz ma’lumotlarini o‘qib ro‘yxat tuzuvchi application ulanadi. Bu bobda tayyor matnni yetkazishga e’tibor beramiz.

## 5.2 Web server'da Nginx'ni ishlatish

### EC2 va Nginx vazifalari

**EC2 Web server** — Ubuntu OS ishlaydigan virtual kompyuter. **Nginx** — Ubuntu'ga o‘rnatiladigan software. EC2 ishlasa ham, Nginx o‘rnatilib ishga tushmaguncha HTTP request'larini qabul qilmaydi.

### 1. O‘rnatish

Boshlang‘ich setup'da Nginx package'i **package repository server**'ga qo‘yiladi. **Web server** APT orqali shu server'dan (`10.20.2.30`) olishga sozlangan. Nginx o‘rnatish P1'da bajariladi.

Package list tayyor bo‘lsa, Web server terminal'ida quyidagi command'ni ishlating.

```bash
sudo apt install nginx
```

APT Nginx va kerakli package'larni repository'dan olib dastur va boshlang‘ich sozlamalarni joylaydi. P1'da ro‘yxatni yangilashdan o‘rnatishgacha amalda bajariladi. [Ubuntu package management](https://ubuntu.com/server/docs/how-to/software/package-management/#install-a-package)

### 2. Ishga tushirish

Ubuntu'da Web server command'i service manager **systemd** orqali `nginx` service'ini ishga tushiradi. U o‘rnatishda ishga tushgan bo‘lishi mumkin. `systemctl is-active nginx` hozirgi holatni ko‘rsatadi; ishlayotgan bo‘lsa `active` chiqadi. [systemctl orqali service boshqaruvi](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

```bash
sudo systemctl start nginx
```

Nginx master process sozlamani o‘qib worker process'larni boshqaradi. Worker sozlangan port'dan request'ni olib faylni o‘qiydi va response qaytaradi. [Nginx process tuzilishi](https://nginx.org/en/docs/beginners_guide.html)

### 3. Automatic startup sozlash

Keyingi command automatic startup'ni yoqadi. Ubuntu har ishga tushganda systemd Nginx'ni o‘zi boshlaydi va har safar `start` kerak bo‘lmaydi. `systemctl is-enabled nginx` tekshiradi; yoqilgan bo‘lsa `enabled` chiqadi. [systemctl enable va is-enabled](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)

```bash
sudo systemctl enable nginx
```

`enable` o‘zi faqat automatic startup'ni belgilaydi. P1'da **joriy start va automatic startup** uchun `sudo systemctl enable --now nginx` ishlatiladi. `--now` service'ni shu zahoti boshlashni buyuradi.

## 5.3 URL path'ini fayl joyiga moslash

### Configuration file uzatish tartibini belgilaydi

Browser `http://10.20.1.20/example.txt` ni ochganda path sifatida `/example.txt` yuboradi. **Web server'dagi Nginx process** shu path'ni sozlamaga qarab server storage'idagi faylga moslaydi.

Ubuntu'da asosiy fayl `/etc/nginx/nginx.conf` bo‘lib, boshqa configuration file'larni ham o‘qiydi. Boshlang‘ich sayt `/etc/nginx/sites-available/default` da joylashgan va `/etc/nginx/sites-enabled/default` orqali yoqiladi. `sites-enabled` symbolic link bo‘lib, sozlamaning ikkinchi nusxasi emas. [Ubuntu'da Nginx sozlamasi](https://ubuntu.com/server/docs/how-to/web-services/configure-nginx/)

### To‘rtta directive misoli

Quyida uzatishni tushuntiruvchi `server` block bor. U `nginx.conf` faylidagi `http` block ichidan yuklanadigan sozlamaning bir qismi.

**Misol: 80-port'da qabul qilib, fayllarni /var/www/html asosida topish.**

```nginx
server {
    listen 80;
    root /var/www/html;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

**server** sayt ulanishlari va ishlovini birlashtiradi. **listen 80** — 80-port'da tinglash. **root** — fayllar uchun asosiy directory. **location** — URL path'iga mos amal block'i.

`location /` `/` bilan boshlanadigan path'larni oladi. `try_files` ichida avval `$uri` path'iga mos fayl, keyin `$uri/` orqali directory qidiriladi. Ikkisi ham topilmasa, 404. Masalan `/example.txt` uchun `root` bilan birlashgan `/var/www/html/example.txt` birinchi tekshiriladi. [root va fayl joyi](https://nginx.org/en/docs/http/ngx_http_core_module.html#root), [try_files](https://nginx.org/en/docs/http/ngx_http_core_module.html#try_files)

![root va request path Web server'dagi fayl joyiga birlashtiriladi.](../../assets/figures/ch05-fig02-path-mapping-uz.svg)

**5-2-rasm. URL path'idan fayl joyini aniqlash.** `root /var/www/html` configuration'i `/example.txt` request path'i bilan bog‘lanadi. Nginx Web server'dagi `/var/www/html/example.txt` ni o‘qiydi.

Ishchi directory'da `example.txt` yaratilgach, uni Nginx qidiradigan `/var/www/html/example.txt` ga joylang. Shunda path va fayl mos keladi.

Sozlamadagi `root` fayl qidirish asosini bildiradi. Linux administrator user'i `root` boshqa ma’noda ishlatiladi.

## 5.4 Nginx uchun OS read permission'ini sozlash

Ubuntu faylni ochuvchi process user'iga qarab read permission'ni tekshiradi. Administrator o‘qishi worker ham o‘qiydi degani emas. Worker **www-data** sifatida ishlaydi. `root` o‘qigan faylni `www-data` o‘qiy olmasa, uni uzatib bo‘lmaydi.

`root:root` owner `root` va group `root` ekanini ko‘rsatadi. `0644` oxirgi uch raqami — **owner, group va boshqa foydalanuvchilar** permission'i. `r` = 4, `w` = 2, `x` = 1; ruxsat etilgan qiymatlar qo‘shiladi. Owner `6` huquqi `4 + 2` bo‘lgani uchun o‘qiydi va yozadi.

`www-data` owner ham, `root` group a’zosi ham emas. Oxirgi raqam `4` qo‘llanadi. `4` read permission (`r`), shuning uchun worker mazmunni o‘qiy oladi.

`/var/www/html/example.txt` ni ochish uchun fayl read permission'idan tashqari `/`, `/var`, `/var/www` va `/var/www/html` directory'laridan o‘tish (`x`) kerak. [Linux path va permission'lar](https://man7.org/linux/man-pages/man7/path_resolution.7.html)

![www-data directory'lardan o‘tib uzatiladigan faylni o‘qiydi.](../../assets/figures/ch05-fig03-permissions-uz.svg)

**5-3-rasm. Nginx worker faylni o‘qishi uchun permission'lar.** ① Directory'lardan o‘tish. ② Boshqa foydalanuvchilar uchun ruxsat bilan faylni o‘qish.

Public faylga read permission bering. Password va private key'larni public directory'ga qo‘ymang. `root` qamrovida faqat foydalanuvchiga yetkaziladigan fayllar bo‘lsin.

## 5.5 Saqlangan sozlamani Nginx'ga qo‘llash

### Reload'dan oldin syntax'ni tekshirish

Fayl saqlanishi ishlayotgan Nginx'ni darhol o‘zgartirmaydi. Avval tekshiring, keyin **reload** orqali qo‘llang. Tekshirish va live service'ga qo‘llash alohida amallar.

**Bajarish joyi: Web server boshqaruv terminal'i. Tekshiruv va reload misoli.**

```bash
sudo nginx -t
sudo systemctl reload nginx
```

Ikkinchi command'ga birinchisi muvaffaqiyatli o‘tgach o‘ting. `nginx -t` ning `-t` option'i syntax va bog‘langan fayllarni tekshiradi. Nuqtali vergul bo‘lmasa, fayl va qator ko‘rsatiladi. `syntax is ok` va `test is successful` muvaffaqiyat belgisi. [Nginx syntax tekshiruvi](https://nginx.org/en/docs/switches.html)

`systemctl reload nginx` ishlayotgan Nginx'dan reload so‘raydi. Nginx yangi sozlamani tekshiradi va to‘g‘ri bo‘lsa qo‘llaydi. Reload sozlama uchun, start to‘xtagan service uchun. [Nginx reload](https://nginx.org/en/docs/control.html)

### Holatni tekshiruvchi command'lar

Jadval Web server boshqaruv terminal'idagi command va tekshiriladigan narsani ko‘rsatadi.

| Command | Tekshiriladigan narsa |
| --- | --- |
| `sudo nginx -T` | Tekshiradi va yuklanadigan barcha configuration file'larni ko‘rsatadi |
| `systemctl is-active nginx` | Nginx service hozir ishlayaptimi |
| `sudo ss -lntp` | TCP tinglash IP, port va process'ni ko‘rsatadi |
| `curl -i http://127.0.0.1/example.txt` | Shu Web server port 80'ga ulanib HTTP response'ni chiqaradi |

## 5.6 Ulanish manbasi tekshiruv doirasini belgilaydi

PC, Bastion host va Web server'ning yo‘llari turlicha. Bir xil `/example.txt` olinsa ham, tekshiruv qamrovi request manbasiga bog‘liq.

![PC'dan public IP, Bastion host'dan private IP, Web server'dan loopback ulanishi alohida ko‘rsatilgan.](../../assets/figures/ch05-fig04-observation-points-uz.svg)

**5-4-rasm. Web server'ni uch joydan tekshirish.** Yuqorida PC'dan internet va IGW orqali, o‘rtada VPC ichidagi Bastion host'dan, pastda server ichidagi loopback yo‘li. Har safar HTTP manzili Web server'ning 80-port'i.

| Manba | Manzil va tekshiruv qamrovi |
| --- | --- |
| ① PC browser'i | Joriy public IP bilan URL; internetdan ulanish va uzatish |
| ② Bastion host browser'i yoki curl | `http://10.20.1.20/example.txt`; VPC ichidan ulanish va uzatish |
| ③ Web server curl'i | `http://127.0.0.1/example.txt`; shu Web server ichidagi Nginx uzatishi |

Sahifa chiqmasa, qayergacha aloqa borligini uch yo‘ldan sinang. Muvaffaqiyatli va muvaffaqiyatsiz manbalarni solishtirib, keyingi tekshiruvni aniqlang.

Web server ichida fayl olinsa, Bastion host'dan olinmasa, fayl uzatishi ishlayapti. Tinglanadigan IP, private IP to‘g‘riligi va SG ruxsati kabi ikkala server orasidagi shartlarni tekshiring.

Bastion host'dan olinsa, PC'dan olinmasa, joriy public IP va internetdan traffic ruxsatini tekshiring. Shu tariqa tekshiruv doirasi torayadi.

## 5.7 Request va log'larni bog‘lash

### Access log'da ishlov berilgan request'lar qoladi

Browser yoki curl'dan tashqari Web server tomondagi holat ham tekshiriladi. Nginx **access log** manba, vaqt, path, response status'i kabi ma’lumotni yozadi. Bu yerda `/var/log/nginx/access.log` ni o‘qiymiz.

**Bajarish joyi: Web server boshqaruv terminal'i. Access log'ning oxirgi 20 qatori.**

```bash
sudo tail -n 20 /var/log/nginx/access.log
```

**Misol: Bastion host request'iga mos bitta access log qatori.**

```text
10.20.1.10 - - [03/Nov/2026:10:00:00 +0500]
"GET /example.txt HTTP/1.1" 200 24 "-" "curl/8.x"
```

O‘qish uchun ikki qatorga bo‘lingan, asl log'da bitta. `10.20.1.10` — Bastion host source'i, kvadrat qavsda vaqt, `GET /example.txt HTTP/1.1` request, `200` status, `24` yuborilgan body uzunligi. Oxirida client turi ham yozilishi mumkin. [Nginx access log formati](https://nginx.org/en/docs/http/ngx_http_log_module.html)

Browser yoki curl'dagi amal vaqti va path bo‘yicha log'ni toping. Eski yozuvlar ham bo‘lishi mumkin; vaqt va source'ni ham solishtiring. Browser yuklagan rasmlar alohida request bo‘lib yozilishi mumkin.

### Error log'dan muammo belgilarini o‘qish

**Error log** sozlama va fayl access muammolarini yozadi. Nginx uchun joy `/var/log/nginx/error.log`. `Permission denied` bo‘lsa read yoki traverse permission'ni, `No such file or directory` bo‘lsa path va fayl mavjudligini tekshiring. [Nginx error log](https://nginx.org/en/docs/ngx_core_module.html#error_log)

Access log request va natijani, error log ishlov muammosini ko‘rsatadi. Joylashuv o‘zgartirilgan bo‘lsa, sozlamada ko‘rsatilgan faylni o‘qing.

### Security tekshiruvida log'dan foydalanish

Nginx log'lari uzatish xatosi, shubhali access yoki ehtimoliy intrusion'ni tekshirishga yordam beradi. Vaqt, source IP, path va status bo‘yicha odatdan tashqari holatlarni toping.

G‘ayrioddiy URL'larga qisqa vaqtda ko‘p request va 404 kuzatilsa, URL ketma-ketligi kimdir ochiq kirishlarni qidirayotganidan darak berishi mumkin. Application o‘rnatilgach URL qiymatlari **SQL injection** urinishidan, ya’ni input'ni SQL command sifatida ishlatishga urinishdan darak berishi mumkin.

Shubhali request vaqtiga tegishli OS login, application va DB log'larini solishtiring. Qaysi amal yoki o‘zgarish bo‘lganini shu amal yozilgan log'dan tekshiring. [OWASP log qo‘llanmasi](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html#which-events-to-log)

Practice va Mission 1'da Nginx belgilangan faylni HTTP orqali uzatadi. Application keyin o‘rnatilganda ham static file URL'lari ishlashi kerak.

6-bobda IP'ni bevosita yozish o‘rniga DNS nomdan manzil topishini o‘rganamiz.

## Bob yakunidagi savollar

### 1-savol

`root /var/www/html` sozlamasida `/example.txt` so‘ralsa, Nginx qaysi faylni qidiradi?

### 2-savol

Administrator faylni o‘qiy oladi, Nginx esa uzata olmaydi. Fayl va oraliq directory'larda kimning qaysi permission'i tekshiriladi?

### 3-savol

Nginx fayli saqlandi. Ishlayotgan service'ga sozlamani qo‘llashdan oldin va keyin nima qilinadi?

### 4-savol

Web server o‘zidan fayl olinadi, Bastion host'dan esa ulanish yo‘q. Birinchi natija nimani bildiradi va keyin nima tekshiriladi?

### 5-savol

`/example.txt` ga hozirgina yuborilgan request'ni access log'da qanday topasiz?

## Bob savollariga javoblar

### 1-savol

Web server'dagi `/var/www/html/example.txt`. root directory request path bilan qo‘shiladi.

### 2-savol

Nginx worker'i ishlaydigan www-data permission'larini tekshiring. Faylda read, har bir oraliq directory'da traverse kerak.

### 3-savol

`sudo nginx -t` bilan syntax va bog‘langan fayllarni tekshiring. Muvaffaqiyatdan keyin `sudo systemctl reload nginx` orqali reload qiling.

### 4-savol

Mahalliy Nginx ulanishi va fayl uzatishi ishlaydi. Nginx tinglash IP va port'i, Bastion host tanlagan private IP va server'lar orasidagi ruxsatni tekshiring.

### 5-savol

Vaqt, source, `GET /example.txt` path va response status'ini bog‘lang. Eski yozuvni yangi request'dan ajrating.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（C4）](04-http-requests-and-responses.md) · **C5** · [Keyingi sahifa（P1）](../../../labs/docs/uz/p1.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-11-24. Configuration, fayl, response va log'lar tushuntirish uchun misollar.

- [Nginx Beginner’s Guide](https://nginx.org/en/docs/beginners_guide.html)
- [Nginx root](https://nginx.org/en/docs/http/ngx_http_core_module.html#root)
- [Nginx try_files](https://nginx.org/en/docs/http/ngx_http_core_module.html#try_files)
- [Nginx command-line parameters](https://nginx.org/en/docs/switches.html)
- [Nginx Controlling nginx](https://nginx.org/en/docs/control.html)
- [Nginx access_log va log formati](https://nginx.org/en/docs/http/ngx_http_log_module.html)
- [Nginx error_log](https://nginx.org/en/docs/ngx_core_module.html#error_log)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Ubuntu Server Nginx configuration](https://ubuntu.com/server/docs/how-to/web-services/configure-nginx/)
- [Linux man-pages path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html)
- [systemd systemctl](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)
- [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)
- [4-bob](04-http-requests-and-responses.md)
- [Practice P1](../../../labs/docs/uz/p1.md)
