# 2-bob. AWS network'i va ulanish yo‘llari

<!-- jdu:top:start -->
[日本語](../ja/02-network-paths.md) · **O‘zbekcha** · [Русский](../ru/02-network-paths.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

1-bobdagi beshta server bir-biri bilan qanday ulanadi? Foydalanuvchi PC'si public Web server'ga, undagi application ichki DB'ga ulanadi. Hatto bitta Web server'da ham foydalanuvchi sahifasi va boshqaruv sahifasi uchun kirish nuqtalari boshqa-boshqa.

Qaysi server'ga, qanday vazifa uchun va qayerdan ulanishni ajrating. IP address manzilni, port funksiya kirishini, Security Group esa ruxsat etilgan tomonlarni belgilashini o‘rganamiz.

- Private IP va public IP qachon ishlatiladi?
- VPC va subnet address yozuvlari qanday o‘qiladi?
- IP address bir xil bo‘lsa ham, port o‘zgarganda nima o‘zgaradi?
- Security Group traffic'ni qanday shartlarda o‘tkazadi?
- `127.0.0.1` qaysi kompyuterni bildiradi?

## 2.1 IP address orqali aloqa tomonini belgilash

Jihozlar ro‘yxati ochilganda PC browser'i Web server'dan sahifa so‘raydi. Shu server'dagi application DB server'dan ma’lumot o‘qiydi. Boshqaruv ekranida yozuv qo‘shish yoki o‘zgartirishda esa application DB'ga yozish request'ini yuboradi. Browser va application vazifaga muvofiq turli tomonlar bilan aloqa qiladi.

**IP address** network manzilini bildiradi. Aniqrog‘i u host network interface'iga biriktiriladi, lekin bu bobda server manzili sifatida o‘qiymiz. Web server private IP address'i `10.20.1.20`, DB'niki `10.20.2.20`.

Nuqta bilan ajratilgan to‘rtta son **IPv4** formatidir. Har bir son 0–255 oralig‘ida. Biz ulanish manzillarini IPv4'da yozamiz.

Ulanishni boshlagan tomon **source**, traffic yo‘nalgan tomon **destination**. Web server DB'ga ulanganda source — Web server, destination — DB. Natija qaytganda yo‘nalish teskari bo‘ladi.

Address bilan birga qaysi dastur qayerda ishlashi va kimga ulanishini o‘qing. Browser–Web va Web application–DB ulanishlari alohida.

## 2.2 VPC va subnet address'larini o‘qish

**VPC** (Virtual Private Cloud) AWS ichida ajratilgan network. **Subnet** IP address diapazoniga ajratilgan qism. VPC `10.20.0.0/16`, public subnet `10.20.1.0/24`, private subnet `10.20.2.0/24`.

Qiya chiziqli yozuv **CIDR (Classless Inter-Domain Routing)** deyiladi. `10.20.1.20` bitta address, `10.20.1.0/24` esa diapazon.

IPv4'da `/24` dastlabki uchta sonni belgilaydi: public subnet `10.20.1.x`, private subnet `10.20.2.x`. `x` o‘zgaruvchi qism. `/16` dastlabki ikki sonni belgilaydi: VPC `10.20.x.x`. Ikkala subnet ham shu VPC diapazonida.

![VPC 10.20.0.0/16 ichidagi public subnet 10.20.1.0/24 va private subnet 10.20.2.0/24 hamda beshta private IP.](../../assets/figures/ch02-fig01-subnets-uz.svg)

**2-1-rasm. VPC, subnet'lar va private IP.** VPC diapazoni ikki qismga bo‘linadi va server'lar vazifasiga ko‘ra joylanadi. Public subnet server'larida ham VPC uchun private IP bor.

| Server | Private IPv4 address | Subnet | Address diapazoni |
| --- | --- | --- | --- |
| Bastion host | `10.20.1.10` | Public `10.20.1.0/24` | 10.20.1.0–10.20.1.255 |
| Web server | `10.20.1.20` | Public `10.20.1.0/24` | 10.20.1.0–10.20.1.255 |
| DNS | `10.20.2.10` | Private `10.20.2.0/24` | 10.20.2.0–10.20.2.255 |
| DB | `10.20.2.20` | Private `10.20.2.0/24` | 10.20.2.0–10.20.2.255 |
| Package repository | `10.20.2.30` | Private `10.20.2.0/24` | 10.20.2.0–10.20.2.255 |

Oxirgi ustun CIDR'dagi diapazonni ko‘rsatadi. `.0` bilan tugagan address diapazonga kiradi va subnet'ning network address'idir. AWS dastlabki to‘rtta va oxirgi bitta address'ni rezerv qiladi. EC2'ga oxiri `.4` dan `.254` gacha bo‘lgan address beriladi. [AWS subnet diapazoni va rezerv qilingan address'lar](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html#subnet-sizing-ipv4)

## 2.3 Internetdan va VPC ichidan ulanish

### Private IP ishlatiladigan holatlar

**Private IP** VPC ichidagi server'lar orasida ishlatiladi: Bastion host'dan Web server'ga SSH yoki Web server'dan DB'ga ulanish shular jumlasidan.

Private IP internetdagi qurilmadan bevosita ishlaydigan manzil emas. Mobil network'dagi PC'dan `10.20.2.20` ni ko‘rsatib DB'ga ulana olmaysiz.

### Public IP ishlatiladigan holatlar

**Public IP** internet tomonidan ulanish uchun ishlatiladi. Public subnet'dagi Web server va Bastion host'ga public IP beramiz. Oddiy sahifa uchun Web server'ning, RDP desktop uchun Bastion host'ning public IP'sini ishlatamiz.

Web server private IP `10.20.1.20` ga ham ega. PC public tomondan, Bastion host VPC ichidagi private IP orqali ulanadi. Ikki address ham shu EC2 Web server'ga olib boradi.

![PC Internet Gateway orqali Web server'ning public IP'siga ulanadi. Bastion host Web server private IP'siga, Web server DB private IP'siga ulanadi.](../../assets/figures/ch02-fig02-public-private-uz.svg)

**2-2-rasm. Bitta Web server'ning ikki IP address'i.** Ko‘k yo‘l PC'dan public IP orqali, yashil yo‘llar esa VPC ichida private IP orqali, jumladan Web–DB ulanishidir. IGW destination'ni public IP'dan private IP'ga o‘giradi. `203.0.113.20` hujjat uchun namuna; Lab'da haqiqiy public IP ishlatiladi. [Hujjatlardagi namuna IP address'lar](https://www.rfc-editor.org/rfc/rfc5737.html)

### Public access doirasi va Internet Gateway

**Gateway** — turli network'larni bog‘lovchi kirish-chiqish nuqtasi. **Internet Gateway** (IGW) AWS'da VPC'ni internetga bog‘laydi. 2-2-rasmda PC–Web traffic'i AWS'dagi IGW'dan o‘tadi.

IPv4 aloqasida IGW Web server'ning public va private IP mosligini boshqaradi. PC public IP'ga yuborsa, IGW destination'ni private IP'ga o‘giradi va VPC'ga uzatadi. Response internetga qaytganda source public IP'ga o‘giriladi. Shunday qilib ikki address bitta server'ga olib boradi. [AWS IGW address translation](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

Private subnet'dagi DNS, DB va repository server'larida public IP yo‘q. Ularga internetdan bevosita kirish berilmaydi. VPC ichidagi Web server DB'ga, DNS server resurs olish uchun repository'ga ulanadi.

Public va private farqi internetga ulanishga taalluqli. VPC ichidagi ruxsatlar SG bilan belgilanadi. Public Web server'da ham faqat oddiy ko‘rish kabi zarur kirishlar ochiladi. [AWS public va private subnet'lari](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html), [Internet Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

## 2.4 Protocol va port orqali kerakli funksiyani tanlash

### Bitta server'da bir nechta kirish nuqtasi

IP address Web server'ni tanlaydi. Ro‘yxat, boshqaruv sahifasi yoki terminal sozlamasi uchun uning alohida kirish nuqtalari bor. Ularni **port raqami** ajratadi.

Aloqa qoidasi **protocol** deyiladi. HTTP, SSH, RDP va DB ulanishlarida ma’lumotni tartib bilan yetkazuvchi TCP ishlatiladi. DNS query uchun UDP ham, TCP ham ishlatiladi. Bir xil raqamli TCP va UDP port'lari alohida.

Web server `10.20.1.20` ga TCP 80 orqali ulansangiz, oddiy Web kirishi ishlatiladi. Bastion host'dan shu IP'ga TCP 22 orqali SSH terminal'iga ulaniladi. Server bir xil, funksiya boshqa.

| Maqsad | Protocol | Destination port |
| --- | --- | --- |
| Public Web server HTTP'i | TCP | 80 |
| Bastion host RDP'si | TCP | 3389 |
| Server boshqaruvi uchun SSH | TCP | 22 |
| Ichki DNS query | UDP va TCP | 53 |
| PostgreSQL ulanishi | TCP | 5432 |
| Web server ichki boshqaruv sahifasi | TCP | 8080 |
| Web server ichidagi application'ga request uzatish | TCP | 8000 |

Port'larning maqsadi standart yoki odat bilan bog‘liq bo‘lishi mumkin, masalan HTTP 80 va SSH 22. Amaldagi port software sozlamasida belgilanadi. Public Web sahifa uchun 80, ichki boshqaruv sahifasi uchun 8080 tanlangan. 8080 avtomatik berilmaydi. [IANA service nomlari va port raqamlari](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml)

### Software'ning port'da tinglashi

Server'ning belgilangan address va port'da ulanishni kutishi **tinglash** deyiladi. Nginx Web server'da 80-port'ni tinglasa, shu nuqtaga HTTP request yuborish mumkin.

Port bilan birga IP address ham muhim. Faqat shu host ichida ishlatiladigan `127.0.0.1:8000` va VPC ichida ishlatiladigan `10.20.1.20:8080` turli tomonlarga ochiq. `127.0.0.1` haqida 2.7-bo‘limda.

`0.0.0.0:80` host'ning barcha mahalliy IPv4 address'larida 80-port qabul qilinishini bildiradi. VPC yoki internetdan ulanish uchun route va SG ruxsati ham talab qilinadi. [Linux IP address va socket'lari](https://man7.org/linux/man-pages/man7/ip.7.html)

## 2.5 Security Group orqali aloqa tomonlarini cheklash

### Kiruvchi va chiquvchi traffic

**Security Group** (SG) server'ga kiruvchi va undan chiquvchi traffic'ni boshqaradi. SG biriktirilgan EC2'ga qoidalari ta’sir qiladi. Aniqrog‘i SG EC2 network interface'iga biriktiriladi. Lab'da har server uchun uning vazifasiga mos SG bor. [EC2 Security Group](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-security-groups.html)

![VPC ichida Web server SG-Web, DB server SG-DB bilan o‘ralgan. Strelka Web server'dan DB'ga ichki traffic'ni ko‘rsatadi.](../../assets/figures/ch02-fig03-security-groups-uz.svg)

**2-3-rasm. EC2 va SG mosligi.** Tashqi to‘q sariq ramka ichidagi EC2'ga qo‘llanadigan SG'ni bildiradi. Web server'ga SG-Web, DB'ga SG-DB biriktiriladi.

Server'ga kirish shartlari **inbound rule**; chiqish shartlari **outbound rule**. Web server DB'ga ulanishni boshlaganda Web'dan chiqish va DB'ga kirish ruxsatlari zarur.

![Web server'dan DB'ga TCP ulanishi SG-Web outbound va SG-DB inbound qoidalaridan o‘tadi.](../../assets/figures/ch02-fig04-sg-rule-checks-uz.svg)

**2-4-rasm. DB ulanishida SG tekshiruvi.** ① SG-Web DB'ga chiqishga va ② SG-DB Web server'dan kirishga ruxsat beradi. Ikkisida ham TCP destination port 5432 ruxsat etiladi. Keyin DB login'ini PostgreSQL tekshiradi.

### Ruxsat shartlarini o‘qish

Inbound rule'da source, protocol va destination port'ni o‘qing. Quyida kurs service'lari uchun misollar.

| SG | Source | Ruxsat berilgan traffic |
| --- | --- | --- |
| Web server SG'si | Internet tomondagi IPv4 | TCP 80 — public Web |
| Bastion host SG'si | Ruxsat berilgan source IP diapazoni | TCP 3389 — RDP |
| Har bir ichki boshqariladigan server SG'si | Bastion host SG'si | TCP 22 — SSH |
| DNS SG'si | Bastion host va Web server SG'lari | UDP 53 va TCP 53 — name resolution |
| DB SG'si | Web server SG'si | TCP 5432 — DB ulanishi |
| Web server SG'si | Bastion host SG'si | TCP 8080 — boshqaruv sahifasi |
| Repository server SG'si | Kerakli ichki server'lar SG'lari | TCP 80 — resurs olish |

Source sifatida SG berilsa, shu SG biriktirilgan server'lardan traffic o'tadi. DB inbound rule'da Web server SG'si ko‘rsatilsa, shu SG'dagi Web server'dan ulanishga ruxsat beriladi. Web server SG qoidalari DB'ga ko‘chirilmaydi.

Qoidada IP diapazoni ham berilishi mumkin. `/32` bitta IPv4 address, `0.0.0.0/0` barcha IPv4 address'lar. Public Web uchun TCP 80 ikkinchi diapazondan foydalanadi; boshqaruv uchun RDP ruxsat etilgan manbalar bilan cheklanadi.

### Ruxsatsiz traffic va response

SG'ga kerakli traffic uchun ruxsat kiritiladi. Web server'dan TCP 5432'ga ruxsat Bastion host'dan TCP 5432'ni yoki Web server'dan boshqa port'ni ochmaydi. VPC ichida bo‘lish hamma funksiyaga access bermaydi.

SG ruxsat etilgan ulanishning response'ini taniydi. Web server boshlagan DB ulanishiga javob uchun teskari qoida kerak emas. Bu **stateful** xususiyat. DB'dan Web server'ga yangi ulanish alohida ruxsat talab qiladi. [AWS SG qoidalari](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html), [Javob traffic'i qoidalari](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

## 2.6 Foydalanish va boshqaruv yo‘llari

### 1. Oddiy Web sahifani ko‘rish

Jihozlar ro‘yxatini ko‘rishda PC browser'i Web server public IP'siga HTTP bilan ulanadi. Request IGW orqali public Web kirishiga yetadi. Application DB qiymatlarini so‘rasa, Web server ichki DNS'da DB nomini hal qilib, private IP'ga TCP 5432 orqali ulanadi.

Browser–Web aloqasi, Web–DNS query va Web–DB ulanishi alohida. Har biri uchun source, destination, protocol va destination port'ni o‘qing.

### 2. Administrator ishi

Avval PC'dan Bastion host'ga RDP orqali ulanib desktop ochiladi. OS sozlamalari uchun terminal, jihozlar application'i boshqaruvi uchun browser ishlatiladi.

#### OS yoki service sozlamalarini o‘zgartirish

Nginx'ni sozlash, service restart va log tekshiruvi server OS'ida bajariladi. Bastion host desktop'ida terminal ochib, Web, DB yoki boshqa server'ga SSH orqali ulaning va command'larni bajaring. Ularning SSH kirishi internetga bevosita ochilmagan.

Lab'da CloudShell'dan SSM orqali EC2'ga ulanib OS'ni boshqarish ham mumkin. Barcha ulanish amallari 3-bobda.

#### Web application boshqaruv sahifasidan foydalanish

Web application oddiy ko‘rish va boshqaruv uchun alohida kirish bera oladi. Jihozlar application'ida foydalanuvchi e’lon qilingan ro‘yxatni ko‘radi. Tizimga kirgan administrator jihoz qo‘shadi, soni yoki saqlash joyini yangilaydi.

Bastion host desktop'ida browser ochib `http://admin.lab.test:8080/admin/` ga kiring. Ichki DNS nomni Web server private IP address'i `10.20.1.20` ga hal qiladi. Browser Web server'ga HTTP 8080 orqali ulanadi. RDP Bastion host'ni boshqaradi; application administrator logini Web sahifasida bajariladi.

Public 80-port'dan boshqaruv sahifasi ochilmaydi. 8080'ga faqat Bastion host'dan ruxsat bor. OS sozlamalari uchun SSH, jihoz yozuvlari uchun browser ishlatiladi; client va destination vazifaga qarab o‘zgaradi.

## 2.7 Loopback address

Nginx request'ni shu Web server ichidagi application'ga uzatadi. Buning uchun `127.0.0.1` ishlatiladi. Bu dastur turgan host'ning o‘zini ko‘rsatadigan **loopback address**.

Nginx `127.0.0.1:8000` ga ulansa, shu Web server'ning 8000-port'iga yo‘naladi. Gunicorn shu port'ni tinglaydi, shuning uchun Nginx application'ga request uzata oladi.

Bastion host browser'ida `127.0.0.1:8000` kiritilsa, Bastion host'ning o‘z 8000-port'iga yo‘naladi. Web server application'iga yetib bormaydi. Boshqaruv sahifasi uchun Web server private IP'si va 8080-port ishlatiladi.

![Web server'da 127.0.0.1:8000 shu server application'iga, Bastion host'da esa Bastion host'ning 8000-port'iga yo‘naltiradi.](../../assets/figures/ch02-fig05-loopback-uz.svg)

**2-5-rasm. Loopback manzili.** `127.0.0.1` amal bajarilgan host'ning o‘zini bildiradi. Qizil × Bastion host'da bu address Web server'ga yo‘nalmasligini ko‘rsatadi.

## 2.8 Ulanish uchun zarur shartlarni bog‘lash

Web service uchun IP va port tanlanadi, yo‘lda traffic ruxsat etiladi va kerakli software shu address'da tinglaydi. Keyin software request'ni qayta ishlab sahifa yoki ma’lumot qaytaradi.

SG TCP 80'ga ruxsat bersa ham, Nginx o‘chiq bo‘lsa, Web service ishlamaydi. Nginx faqat o‘z host'i uchun tinglasa, u tashqi kirish bo‘la olmaydi. Traffic ruxsati va service javobi turli joylarda sozlanadi.

DB'da ham SG TCP 5432'ga ruxsat beradi, PostgreSQL esa role va password'ni tekshiradi. Avval network orqali yetib borish, keyin software'dan foydalanish shartlarini bajaring.

Address, port va SG Web, DNS, DB va application sozlamalarining asosidir. 3-bobda server'ga ulanish amallari hamda joriy host va foydalanuvchini aniqlash yoritiladi.

## Bob yakunidagi savollar

### 1-savol

IP address va port raqami nimalarni belgilaydi?

### 2-savol

Public IP'li EC2 Web server'da private IP ham bormi? PC'dan oddiy ko‘rish va Bastion host'dan ulanish uchun qaysi IP'lar ishlatiladi?

### 3-savol

DB SG'si faqat Web server'dan TCP 5432'ga ruxsat beradi. Shu qoida bilan bir VPC'dagi Bastion host TCP 5432 orqali DB'ga ulana oladimi?

### 4-savol

Bastion host browser'ida `127.0.0.1:8000` berilsa, qaysi kompyuterning 8000-port'iga ulaniladi?

## Bob savollariga javoblar

### 1-savol

IP address host'ni, port raqami undagi kirish nuqtasini belgilaydi. `10.20.1.20` Web server'ni, TCP 80 oddiy Web, TCP 22 SSH kirishini tanlaydi.

### 2-savol

Ha. PC Web server public IP'siga, Bastion host shu Web server private IP'si `10.20.1.20` ga ulanadi.

### 3-savol

Bu qoida Bastion host'ga ruxsat bermaydi; u faqat Web server'ga tegishli. Bir VPC'da bo‘lish yetarli emas. Kursda DB access manbasi Web server bilan cheklangan.

### 4-savol

Bastion host'ning o‘z 8000-port'iga. Web server boshqaruvi uchun uning private IP'si va 8080-port kerak.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（C1）](01-web-system.md) · **C2** · [Keyingi sahifa（C3）](03-connecting-and-working.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshirilgan sana: 2026-10-30. Address, port va ruxsat misollari kursning amaldagi sozlamalariga asoslangan.

- [AWS IP addressing for your VPCs and subnets](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-ip-addressing.html)
- [AWS Subnets for your VPC](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)
- [AWS Internet Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- [IANA Service Name and Transport Protocol Port Number Registry](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml)
- [AWS Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html)
- [AWS Security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Linux man-pages ip(7)](https://man7.org/linux/man-pages/man7/ip.7.html)
- [RFC 5737 — hujjatlar uchun IPv4 address'lar](https://www.rfc-editor.org/rfc/rfc5737.html)
- [Kursdagi beshta server sxemasi](../../../../development/templates/web-lab-student.template.json)
- [Web server public va boshqaruv kirishi sozlamalari](../../../../development/01_roles/cyber_security/tools/web_lab_catalog/config/jdu-catalog.nginx.conf)
- [1-bob](01-web-system.md)
