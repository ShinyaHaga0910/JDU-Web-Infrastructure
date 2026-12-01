# 1-bob. Web system tarkibi

<!-- jdu:top:start -->
[日本語](../ja/01-web-system.md) · **O‘zbekcha** · [Русский](../ru/01-web-system.md)
<!-- jdu:top:end -->

## Bu kursda quriladigan tizim

Kursda **maktab jihozlarini boshqarish tizimi**ni quramiz. U kompyuter, monitor va router kabi jihozlarning nomi, soni hamda joylashuvini saqlaydi. Foydalanuvchi ro‘yxatni web browser'da ko‘radi, mas’ul xodim esa boshqaruv sahifasidan jihozlarni qo‘shadi yoki o‘zgartiradi.

**Application'ni dasturlamaymiz**. Ro‘yxatni ko‘rsatadigan, yozuvlarni qo‘shadigan va o‘zgartiradigan application'ni o‘qituvchi beradi. Biz uni ishlatish uchun kompyuterlar, network, software, storage va ulanish sozlamalarini tayyorlaymiz. Bu asos **infrastructure** deb ataladi.

1.3-bo‘limdagi 1-1-rasm yakuniy tuzilishni ko‘rsatadi. AWS server'larida Practice'larni ketma-ket bajarib, fayl uzatish, name resolution, application bilan database ulanishi, ochiq access doirasi va privilege'larni sozlaymiz. Shu qismlar birgalikda jihozlarni ko‘rish, qo‘shish va o‘zgartirish imkonini beradi.

## Bu bobda nimalarni o‘rganamiz

Avval Web sahifa ochilganda nima bo‘lishini ko‘ramiz, keyin quriladigan tizim sxemasi va har bir qismining vazifasini o‘rganamiz.

- Foydalanuvchi PC'si va server vazifalarni qanday taqsimlaydi?
- Beshta server'ning har biri nima uchun kerak?
- AWS, EC2, Ubuntu va Web server software bir-biridan nimasi bilan farq qiladi?
- Sahifa ochish yo‘li bilan administrator sozlash uchun foydalanadigan yo‘l qanday farqlanadi?

## 1.1 Browser'da bosh sahifani ochganda nima bo‘ladi?

Universitet saytidagi e’lon yoki yangilik maqolasini ochayotganingizni tasavvur qiling. Sahifa ekranda paydo bo‘lguncha qurilmangizdagi software uni taqdim etuvchi tomon bilan aloqa qiladi. **Browser, Web server va network** qatnashadigan bu jarayonni soddalashtirib ko‘ramiz.

**Google Chrome, Safari, Microsoft Edge** kabi dasturlar sahifalarni ko‘rsatish, link va tugmalarni ishlatish imkonini beradi. Ular **web browser** yoki **browser** deb ataladi. Chrome'da universitet saytini ochib, «E’lonlar»ni bosganingizda, amalingizni qabul qilib sahifani ko‘rsatadigan dastur browser'dir.

E’lonning matni va rasmlarini **Web server** beradi. Browser dunyodagi barcha sahifalarni o‘zida saqlamaydi. Kerakli ma’lumotni server'dan so‘raydi va kelgan ma’lumot asosida sahifani chizadi.

**Network** browser va Web server orasida request hamda sahifa ma’lumotlarini olib o‘tadi. Maktab Wi-Fi'i yoki mobil aloqa yo‘lning bir qismi bo‘lishi mumkin. Misolda universitet Web server'iga internet orqali ulanamiz.

Almashinuv quyidagi tartibda kechadi.

- Browser Web server'dan e’lon sahifasini so‘raydi.
- Request network orqali yetib boradi va Web server sahifa ma’lumotlarini qaytaradi.
- Browser qabul qilingan matn va rasmlardan sahifani ko‘rsatadi.

So‘rov yuboruvchi tomon **client**, so‘rovga javoban xizmat yoki ma’lumot beruvchi tomon **server** deyiladi. Bu yerda browser client vazifasida. Atamalar aloqa tomonlarining vazifasini bildiradi. [MDN'da Web qanday ishlashi](https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Environment_setup/Browsing_the_web)

Jihozlar tizimida ham browser ro‘yxatni so‘raydi, Web server esa uni qaytaradi. Endi shu mexanizm asosida har bir server'ning vazifasini ko‘rib chiqamiz.

## 1.2 Server ishlaydigan asos

### AWS va EC2

**AWS** — kompyuter, storage va boshqa resurslarni network orqali ishlatish imkonini beradigan cloud service. Kursda server'larni **Amazon EC2** orqali ishga tushiramiz.

EC2'da yaratilgan bitta virtual server **instance** deyiladi. Unda fizik PC kabi CPU, xotira, storage va network imkoniyatlari bor. Stolga beshta PC qo‘yish o‘rniga AWS'dagi beshta virtual server'ni network orqali boshqaramiz.

EC2 software ishlashi uchun muhit beradi. Server'ning javob berishi, sahifa yaratishi va boshqa vazifalari o‘rnatilgan software va uning sozlamalariga bog‘liq. [AWS'da EC2 tavsifi](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)

### Ubuntu va storage

Har bir EC2'da OS sifatida **Ubuntu** ishlaydi. OS dasturlar, fayllar, foydalanuvchi huquqlari va network'ni boshqaradi. OS va Linux'da o‘rgangan amallar Web server va DB sozlashda ham kerak bo‘ladi.

PC'da OS, software va hujjatlar qattiq disk yoki SSD'da turadi. Ma’lumot turadigan joy **storage** deyiladi. Server'ga ham dasturlar, configuration file'lar va jihozlar ma’lumotini saqlash uchun storage kerak.

**Amazon EBS** (Elastic Block Store) EC2'ga ulanadigan storage taqdim etadi. EBS'dagi saqlash birligi **volume** deyiladi va EC2 OS'ida disk sifatida ishlatiladi. U PC diski yoki SSD'si vazifasini bajaradi: Ubuntu, software, sozlamalar va ma’lumotlar unda saqlanadi. Storage umumiy atama, EBS esa AWS service nomi. [AWS'da EBS tavsifi](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html)

Masalan, Web server'da Ubuntu EC2 muhitida ishlaydi, Web software request'larni qayta ishlaydi, kerakli fayllar esa EBS'da turadi.

## 1.3 Tizimning yakuniy sxemasi

![AWS ichida Internet Gateway, VPC va beshta server. PC'dan gateway'ga Web va boshqaruv uchun alohida ko‘k va yashil strelkalar bor.](../../assets/figures/fig01-system-overview-uz.svg)

**1-1-rasm. Tizimdagi joylashuv va asosiy yo‘llar.** Ko‘k tutash chiziq foydalanuvchi va DB request'larini, yashil uzuq chiziq boshqaruv ulanishini ko‘rsatadi. Strelkalar request tomonga, response teskari tomonga yuradi. AWS taqdim etadigan Internet Gateway VPC'ga ulanadi va AWS chegarasida ko‘rsatilgan. Name resolution va resurs tarqatish 1.7-jadvalda berilgan.

Beshta EC2 — alohida kompyuterlar. Terminal oynalari o‘xshash bo‘lsa ham, fayllar va ishlayotgan dasturlar har birida alohida.

**IP address** network'dagi aloqa manzilini bildiradi. `10.20` bilan boshlanadigan manzillar bu network ichida ishlatiladigan private IPv4 address'lardir. PC'dan Web server yoki Bastion host'ga ulanishda ularning amaldagi public IPv4 address'i ishlatiladi.

## 1.4 Beshta server nima qiladi?

### Bastion host — ichki boshqaruv ishlari uchun terminal

**Bastion host** orqali administrator boshqa server'larni sozlaydi va xizmat ko‘rsatadi. U boshqaruv kirishini bir joyga to‘playdi va internetdan har bir server'ning boshqaruv port'iga bevosita ulanishni cheklaydi.

DNS, DB va package repository server'larining boshqaruv port'larini internetga ochsak, tashqaridan ulanishga uriniladigan nuqtalar ko‘payadi. Biz boshqaruv uchun SSH'ni faqat Bastion host'dan ruxsat etamiz. Administrator ruxsat etilgan manbadan avval Bastion host'ga, keyin kerakli server'ga ulanadi.

Kirish bir joyda bo‘lsa, source cheklovlari, authentication va monitoring'ni boshqarish osonlashadi. Ulanish yozuvlari va account orqali boshqaruv ulanishi qachon va kim nomidan bo‘lganini aniqlash mumkin. Tekshiruvda Bastion host va manzil server log'lari birga ko‘riladi. Ulanish va amallar bo‘yicha kerakli yozuvlarni sozlash va saqlash zarur. Bastion host ham source cheklovi, authentication va software yangilanishi bilan himoyalanadi. [AWS'da Bastion host va yozuvlar](https://aws.amazon.com/blogs/security/how-to-record-ssh-sessions-established-through-a-bastion-host/)

Bastion host'dan ish muhiti sifatida ham foydalanamiz. Foydalanuvchi PC'sidan Ubuntu desktop'iga remote desktop orqali ulanamiz.

**Remote desktop** boshqa kompyuter ekranini ko‘rsatadi va uni klaviatura hamda sichqoncha bilan boshqarish imkonini beradi. Sizning ekranda AWS'dagi Bastion host desktop'i ochiladi. Aloqa uchun **RDP** (Remote Desktop Protocol) ishlatiladi.

SSH remote terminal'ga ulab, **CLI** orqali command kiritish imkonini beradi. RDP remote desktop ekrani va tugma yoki ikonkalarga asoslangan **GUI**'ni beradi. Har ikkala usulda ham amallar remote kompyuterda bajariladi.

![Chapda Bastion host'dan SSH orqali EC2 Web server CLI'si. O‘ngda foydalanuvchi PC'sidan RDP orqali EC2 Bastion host GUI'si.](../../assets/figures/fig04-ssh-rdp-uz.svg)

**1-2-rasm. SSH va RDP orqali ishlash.** SSH orqali server terminal'larini, RDP orqali Bastion host desktop'ini ishlatamiz. RDP desktop ichida ham terminal ochib command kiritish mumkin.

Bastion host'dan DNS, Web, DB va package repository server'lari terminal'lariga ulanib ularni sozlaymiz. Shuningdek, Web server'ni ichki DNS nomi orqali ochamiz va application'ning ichki boshqaruv sahifasidan foydalanamiz.

Bastion host orqali boshqaruv ulanishlari o‘tadi. Oddiy foydalanuvchi jihozlar ro‘yxatini o‘z PC'sidan Web server'ning public kirish nuqtasiga ulanib ko‘radi. Sahifa ko‘rish va administrator sozlamalarini o‘zgartirish yo‘llari alohida.

### Web server — foydalanuvchi request'lari uchun kirish nuqtasi

**Web server** browser va boshqa client'lardan request olib, sahifa yoki fayl qaytaradi. Oddiy foydalanuvchi birinchi bo‘lib shu server'ga ulanadi.

Bu vazifa uchun server software o‘rnatiladi. U browser request'ini qabul qilib, qaysi sahifa yoki faylni qaytarishni hal qiladi. Kursda **Nginx** («engine x») ishlatamiz.

Avval Nginx server ichidagi text file'ni o‘z holicha qaytaradi. Request bilan fayl joylashuvi mosligi, o‘qish permission'i va port'da tinglash sozlanadi.

Keyin shu server'ga o‘qituvchi bergan application joylanadi. Nginx request'ni qabul qilib, kerak bo‘lsa application'ga uzatadi. Application DB'dan jihoz ma’lumotini o‘qib, ro‘yxat tuzadi va qaytaradi.

### DNS server — ulanish nomiga mos ma’lumotni qaytaradi

**DNS** `web.lab.test` kabi nomlarni aloqa uchun kerakli IP address'lar bilan bog‘laydi. Nom bo‘yicha manzilni topish **name resolution** deyiladi.

Web server'dagi application `db.lab.test` ga ulanishi kerak bo‘lsa, Web server DNS'dan nomni so‘raydi va olingan IP orqali DB'ga ulanadi. Inson va configuration file nomdan, network aloqasi esa address'dan foydalanadi.

Ichki nomlarga javob berish uchun **BIND 9** ishlatiladi. DNS nomni hal qiladi, Web sahifa yoki DB ma’lumotlarini esa keyingi alohida ulanishda Web server yoki DB beradi.

Internet'dagi DNS va ichki DNS doirasi turlicha. `www.mozilla.org` kabi umumiy nomlar IP address'ini public DNS orqali topish mumkin. Mobil aloqa yoki uy network'idan sayt ochganda ham shu mexanizm ishlaydi.

Maktab yoki korxonaning ichki network'i **intranet** deyiladi. Ichki DNS shu doiradagi nomlarga javob beradi. AWS Lab network'ida `web.lab.test` va `db.lab.test` nomlari ishlatiladi. Ularning IP address bilan mosligi ichki DNS'da saqlanadi.

Bastion host ichki DNS'dan `web.lab.test` ni so‘rasa, Web server'ning private IP address'i `10.20.1.20` qaytadi. Bastion host va Web server shu ichki DNS'dan foydalanishga sozlanadi.

Mobil network'dagi smartfon browser'iga `web.lab.test` yozilsa, Lab Web server'ining IP address'i chiqmaydi. Mobil DNS ichki nomni bilmaydi va Lab DNS'iga so‘rov yo‘li yo‘q. Nom faqat kerakli doirada ishlaydi. `.test` bu kabi sinov nomlari uchun ajratilgan. [BIND zonalari va sozlamalari](https://bind9.readthedocs.io/en/v9.18.41/chapter3.html), [RFC 6761 da test domeni](https://www.rfc-editor.org/rfc/rfc6761.html#section-6.2)

### DB server — ma’lumotni saqlaydi va o‘qish-yozishni boshqaradi

**DB** — database qisqartmasi. Database ma’lumotni tartibli saqlaydi, qidirish, qo‘shish va o‘zgartirishga imkon beradi. Misolda jihoz nomi, soni, joylashuvi va e’lon qilinish holati saqlanadi.

Ma’lumotni **PostgreSQL** boshqaradi. Application so‘raganda u request'ni qayta ishlab natija beradi. DB'da kim ulanishi, nimani o‘qishi yoki o‘zgartirishi mumkinligi ham belgilanadi.

Foydalanuvchi browser'i DB'ga bevosita ulanmaydi. Web server'dagi application DB'ga ulanadi, kerakli ma’lumotni olib Web sahifa tuzadi. DB ichkarida turadi va ulana oladigan tomonlar cheklanadi, shuning uchun oddiy foydalanuvchiga DB amallari uchun bevosita kirish berilmaydi. [PostgreSQL client va server](https://www.postgresql.org/docs/16/tutorial-arch.html)

### Package repository server — kerakli software'ni ichki server'larga yetkazadi

**Package repository server** kursga kerakli package va application resurslarini boshqa server'larga beradi. **Package** software hamda uni o‘rnatish uchun ma’lumotni birlashtiradi. **Repository** (repo) ularni olish mumkin bo‘lgan saqlash joyidir.

Ichki server'lar turli versiyalarni tashqaridan mustaqil yuklasa, muhitlar farqlanishi va dars tashqi ulanishga qaram bo‘lishi mumkin. Shu sabab tayyor resurslar ichki repository server'dan olinadi.

Repository server software olish va o‘rnatish xavfsizligini ham boshqarishga yordam beradi. Internetdagi **mirror server** asl tarqatuvchi software'ining nusxasini beradi. Agar manba yoki mirror buzilsa va virusli fayl tekshiruvsiz o‘rnatilsa, zararli dastur tizimga kirishi mumkin.

Ichki saqlashdan avval manba ishonchliligi va signature yoki hash kutilgan qiymatga mosligi tekshiriladi. Tashkilot security policy'siga muvofiq tekshiruv va tasdiqlashdan keyin ruxsat berilgan software ichki server'ga joylanadi. Signature va hash orqali manba yoki mazmunni tasdiqlash hamda malware va zaifliklarni tekshirish alohida vazifalar.

O‘rnatish va yangilashda ichki repository server ishlatiladi. Yangilanishlarga ham shu tekshiruv va tasdiq qo‘llanadi; qaysi versiya qanday tekshiruvdan o‘tib tarqatilgani kuzatiladi. [APT manbalari va signature tekshiruvi](https://manpages.debian.org/bookworm/apt/apt-secure.8.en.html), [NIST'da xavfsiz software ishlab chiqish va olish](https://csrc.nist.gov/pubs/sp/800/218/final)

## 1.5 Web server ichida ishlaydigan software

Endi beshta server vazifasini bilgan holda Web server ichini ko‘ramiz. Yakuniy sxemada Nginx va o‘qituvchi bergan application hamkorlik qiladi.

![Nginx so‘rovni shu Web server'dagi Gunicorn va Django'ga uzatadi. Application boshqa DB server'dan ma’lumot so‘rab, sahifa qaytaradi.](../../assets/figures/fig02-web-and-app-uz.svg)

**1-3-rasm. Web server ichki qismlari va DB.** Nginx, Gunicorn va Django EC2 Web server'da, PostgreSQL EC2 DB server'da ishlaydi.

**Nginx** HTTP request'larini qabul qiladi. HTTP — Web request va response almashish qoidasi. Nginx saqlangan faylni qaytarishi yoki request'ni boshqa komponentga uzatib, natijani foydalanuvchiga yetkazishi mumkin. Ikkinchi vazifa **reverse proxy** deyiladi. [Nginx'ning static file va proxy imkoniyatlari](https://nginx.org/en/docs/beginners_guide.html)

**Gunicorn** — Python Web application'ni ishga tushirib, request'larni unga uzatuvchi server software. U faqat shu Web server ichida ulanish mumkin bo‘lgan port'da Nginx'dan kelgan request'larni kutadi.

**Django** — o‘qituvchi bergan application foydalanadigan Web framework. Jihozlar ro‘yxati va boshqaruv sahifasining kodi tayyor. Biz application joylashuvi, bajarilish muhiti, ulanish manzili, ishga tushirish va privilege'larni sozlaymiz.

Saqlangan fayllarni qaytarish **static file serving** deyiladi. Request kelganda DB qiymatlaridan tuziladigan response — **dynamic response**. Dynamic sahifada ham dizayn uchun CSS kabi saqlangan static file'lar uzatilishi mumkin.

## 1.6 Server'larni bog‘lash va access doirasini belgilash

### VPC va subnet

**VPC** (Virtual Private Cloud) — AWS ichidagi mantiqan ajratilgan network. **Subnet** — shu network IP diapazonining bir qismi. 1-1-rasmdagi beshta server bitta VPC ichidagi ikkita subnet'ga joylanadi.

**Public subnet** bevosita internet bilan aloqa uchun ishlatiladi. Unda Web server va Bastion host joylashadi, public IP va kerakli traffic ruxsatlari beriladi. Shunda PC'dan Web sahifaga va Bastion host boshqaruv desktop'iga ulanish mumkin.

**Private subnet** internetdan bevosita kirish berilmaydigan server'lar uchun. Bu yerda DNS, DB va package repository server'lari turadi, ularga public IP berilmaydi. Masalan, internetdagi PC DB'ga bevosita ulana olmaydi.

VPC ichida kerakli traffic mavjud. Public subnet'dagi Web server private subnet'dagi DB'ga ulanadi, DNS esa shu private subnet'dagi repository'dan package olishi mumkin. Ichki server'lar ikkala subnet'dagi manbalardan faqat ruxsat berilgan traffic'ni qabul qiladi. [AWS'da VPC va subnet](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

### Internet Gateway

**Internet Gateway** (IGW) VPC'ni internetga bog‘lovchi AWS network funksiyasi. 1-1-rasmda AWS chegarasida, VPC bilan bog‘langan. PC'dan public Web server'ga HTTP hamda Bastion host'ga RDP shu IGW'dan o‘tadi. [AWS'da Internet Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)

### Security Group va port

**Security Group** (SG) bog‘langan AWS resurslari uchun ruxsat etilgan traffic'ni belgilaydi. Har bir server vazifasiga mos alohida SG qo‘llanadi. Aloqa tomoni, protocol va port vazifaga qarab cheklanadi.

**Port raqami** host'da qaysi aloqa nuqtasiga ulanishni bildiradi. Ochiq Web uchun TCP 80, DB uchun TCP 5432 ishlatiladi. TCP va UDP aloqa protocol'lari; name resolution'da port 53 ikkalasida ham ishlatiladi.

Route mavjudligi, SG ruxsati va kerakli software manzilda ulanishni tinglashi alohida shartlar. Faqat SG'ni ochish Web yoki DB'ni ishga tushirmaydi. Sozlamalar 2-bobdan boshlab tushuntiriladi.

DB SG'si Web server'dan TCP 5432'ga, repository SG'si kerakli ichki server'lardan TCP 80'ga ruxsat beradi. VPC ichida ham shu qoidalar qaysi server va funksiyadan foydalanish mumkinligini belgilaydi.

![IGW orqali public Web server, Web server'dan ichki DB'ga ruxsat, private server'lar orasida resurs olish hamda internetdan DB'ga bevosita kirish taqiqi.](../../assets/figures/fig05-network-boundaries-uz.svg)

**1-4-rasm. VPC, public va private subnet, IGW va SG.** Ko‘k strelkalar kerakli ulanish misollari. Qizil chiziq va × internetdan DB'ga bevosita kirib bo‘lmasligini bildiradi. Ichki aloqa server SG'sida ruxsat berilgan tomon va port orqali yuradi.

## 1.7 Aloqa yo‘llarini maqsadga qarab o‘qish

Jadvalda jihozlar tizimi aloqalari maqsad bo‘yicha jamlangan. Har bir qator bitta vazifa uchun. Masalan, ro‘yxatni ko‘rish uchun PC browser'i Web server'ning public IP address'idagi 80-port'ga HTTP orqali ulanadi.

| Maqsad | Ulanishni boshlovchi | Manzil | Protocol va port |
| --- | --- | --- | --- |
| Jihozlar ro‘yxatini ko‘rish | Foydalanuvchi PC browser'i | Web server public IP address'i | HTTP / TCP 80 |
| Boshqaruv desktop'ini ochish | Foydalanuvchi PC RDP client'i | Bastion host public IP address'i | RDP / TCP 3389 |
| Server sozlamalarini o‘zgartirish | Bastion host terminal'i | Web, DNS, DB va repository server'lari private IP address'lari | SSH / TCP 22 |
| Jihozlarni qo‘shish va o‘zgartirish | Bastion host browser'i | Web server private IP address'i | HTTP / TCP 8080 |
| Request'ni application'ga uzatish | Web server'dagi Nginx | Shu server'dagi Gunicorn | HTTP / TCP 8000 |
| Ichki nom bo‘yicha IP address topish | Bastion host, Web server | Ichki DNS server | DNS / UDP 53, TCP 53 |
| Application jihoz ma’lumotini o‘qiydi va yozadi | Web server application'i | DB server | PostgreSQL ulanishi / TCP 5432 |
| O‘rnatish uchun software olish | Bastion host, Web, DNS, DB server'lari | Package repository server | HTTP / TCP 80 |

**Jihozlar ro‘yxatini ko‘rishda** birinchi qatordagi aloqa boshlanadi. Web server request'ni shu server'dagi application'ga uzatadi. Application ro‘yxat uchun ma’lumotni DB server'dan oladi. DB manzili nom bilan berilgan bo‘lsa, avval ichki DNS orqali IP address aniqlanadi. Browser–Web, DNS va DB aloqalarining har birida jadvaldagi alohida source va destination mavjud.

**Sozlash uchun** administrator RDP orqali Bastion host desktop'ini ochadi, terminal ochib SSH bilan maqsad server'ga ulanadi. Jihozlarni qo‘shish yoki o‘zgartirish uchun Bastion host browser'ida Web server boshqaruv sahifasini ochadi. Har ikki vazifa Bastion host'da bajariladi, biri terminal'da, ikkinchisi browser'da.

**Software o‘rnatishda** tegishli server fayllarni package repository server'dan oladi. Masalan, Web server'ga Nginx o‘rnatishda shu aloqa ishlatiladi.

## 1.8 AWS Console orqali server terminal'ini ochish

**Session Manager** — AWS Systems Manager (SSM) boshqaruv funksiyasi. AWS Console'ga kiring va kerakli EC2 instance'ni tanlang. Ulanish ruxsati bo‘lsa, terminal browser'da ochiladi. SSH terminal'idagi kabi Linux command'lari tanlangan server'da bajariladi. [AWS'da Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

![PC browser'idan AWS Console'ga kirish, beshta EC2'dan birini tanlash va browser terminal'ida ssm-user sifatida ishlash.](../../assets/figures/fig06-session-manager-uz.svg)

**1-5-rasm. AWS Console'dan ochilgan terminal.** Strelkalar foydalanuvchi amallari tartibini ko‘rsatadi. Beshta ulanish manzili — Bastion host, Web, DNS, DB va repository. EC2 oldindan tayyorlangan va foydalanuvchida AWS ulanish ruxsati bo‘lishi kerak.

Ochilgan terminal'da tanlangan server OS foydalanuvchisi **ssm-user** sifatida ishlaysiz. Server'dagi **SSM Agent** ulanishni ta’minlaydi. [AWS'da ssm-user](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-getting-started-ssm-user-permissions.html)

### Bastion host ishlamasa va ulanish huquqlarini boshqarish

Masalan, SSH sozlamasini o‘zgartirgandan keyin Bastion host'dan Web server'ga ulana olmay qoldingiz. AWS Console'dan terminal ochsangiz, Web server'da sozlamani tekshirib tuzata olasiz.

Terminal ochishga ruxsati bo‘lgan AWS account egallansa, begona kishi ham shu huquq bilan server'ni boshqaradi. OS huquqlariga qarab, u sozlamani o‘zgartirishi yoki service'ni to‘xtatishi mumkin. AWS login'ini MFA kabi vositalar bilan himoyalang; terminal ochish huquqini kerakli odam va server'lar bilan cheklang. CloudShell orqali ulanish 3-bobda.

## 1.9 Practice va Mission 1'da quriladigan service

Practice va Mission 1'da 1.3-sxemadan **EC2 Web server'da saqlangan fayllarni HTTP orqali uzatish** qismini quramiz. 1-6-rasm 1-1-rasmdagi Web server va foydalanuvchi PC'sidan unga ulanish yo‘lini ajratib ko‘rsatadi.

Tayyor EC2 Web server'ga Nginx o‘rnatiladi. Uzatiladigan fayl va o‘qish permission'i tayyorlanadi. Nginx HTTP request'larini qabul qilib, so‘ralgan fayl mazmunini qaytarishi uchun sozlanadi va ishga tushiriladi.

![EC2 Web server'dagi Nginx HTTP request'ni oladi, saqlangan text file'ni o‘qiydi va qaytaradi.](../../assets/figures/fig03-first-mission-uz.svg)

**1-6-rasm. Practice va Mission 1 service'i.** Nginx HTTP request'ni qabul qiladi va EC2 Web server'da saqlangan fayl mazmunini qaytaradi.

Keyingi bo‘limlarda shu Web service asosiga DNS name resolution va application–DB aloqasini qo‘shamiz.

## 1.10 Xulosa

Browser'da Web sahifa qanday paydo bo‘lishini va kursdagi beshta server vazifasini o‘rgandik.

2-bobda sxemadagi joylashuv va chiziqlarni network sozlamalari bilan bog‘laymiz. Bob va topshiriqlar mosligi [darslik mundarijasida](../../README.md) ko‘rsatilgan.

## Bob yakunidagi savollar

### 1-savol

EC2, Ubuntu va Nginx har biri nimaga javob beradi?

### 2-savol

Bastion host vazifasini tushuntiring.

### 3-savol

VPC ichidagi Bastion host'dan Web server'ga `web.lab.test` nomi bilan ulanilganda ichki DNS qanday ma’lumot qaytaradi?

### 4-savol

Package repository server qachon kerak bo‘lishiga misol keltiring.

## Bob savollariga javoblar

### 1-savol

EC2 — virtual server muhiti; Ubuntu — dastur, fayl va huquqlarni boshqaruvchi OS; Nginx — HTTP request'ni qabul qilib, faylni qaytaradigan yoki request'ni application'ga uzatadigan Web server software.

### 2-savol

U boshqa server'larni boshqarish uchun oraliq server. Boshqaruv kirishlarini bir joyga to‘playdi va internetga bevosita ochiladigan boshqaruv nuqtalarini kamaytiradi. Kursda RDP orqali ochiladigan ish muhiti ham shu server'da.

### 3-savol

`web.lab.test` nomiga mos Web server private IPv4 address'i `10.20.1.20` qaytadi.

### 4-savol

Server'ga software o‘rnatish va yangilashda ishlatiladi. Tashqi manbadan zararli dastur tushish xavfini kamaytirish uchun manba, signature va hash tekshiriladi; tashkilot tekshiruvi va tasdig‘idan o‘tgan resurslar ichki server'da saqlanib tarqatiladi.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Muhitni dastlabki sozlash](../../../../README.md#学生側のコマンド) · **C1** · [Keyingi sahifa（C2）](02-network-paths.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tashqi manbalar 2026-10-30 kuni tekshirilgan. Joylashuv, IP address va topshiriq talablari repository joriy spetsifikatsiyasiga asoslangan.

- [AWS What is Amazon EC2?](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts.html)
- [MDN Browsing the web](https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Environment_setup/Browsing_the_web)
- [AWS What is Amazon EBS?](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html)
- [AWS How Amazon VPC works](https://docs.aws.amazon.com/vpc/latest/userguide/how-it-works.html)
- [AWS What is Amazon VPC?](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html)
- [AWS Subnets for your VPC](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)
- [AWS Security Groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Microsoft Remote Desktop Services overview](https://learn.microsoft.com/en-us/windows-server/remote/remote-desktop-services/overview)
- [Ubuntu OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/)
- [Debian apt-secure](https://manpages.debian.org/bookworm/apt/apt-secure.8.en.html)
- [NIST SP 800-218 SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)
- [AWS Internet Gateway](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- [AWS How to Record SSH Sessions Established Through a Bastion Host](https://aws.amazon.com/blogs/security/how-to-record-ssh-sessions-established-through-a-bastion-host/)
- [Nginx Beginner’s Guide](https://nginx.org/en/docs/beginners_guide.html)
- [BIND 9 Configurations and Zone Files](https://bind9.readthedocs.io/en/v9.18.41/chapter3.html)
- [RFC 6761 Special-Use Domain Names](https://www.rfc-editor.org/rfc/rfc6761.html#section-6.2)
- [PostgreSQL 16 Architectural Fundamentals](https://www.postgresql.org/docs/16/tutorial-arch.html)
- [Joriy P/M materiallari](../../../labs/README.md)
- [Application'ni joylash va sozlash](../../../../development/01_roles/cyber_security/tools/web_lab_catalog/README.md)
