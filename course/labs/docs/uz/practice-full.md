# Web Infrastructure: P0-P5 mashqlar va batafsil qadamlar

O‘qituvchi tekshiruvi uchun birinchi nashr. Talabaning qo‘llanma bo‘yicha boshidan oxirigacha o‘tishi hali tekshirilmagan.

Ruscha va o‘zbekcha matn yaponcha asl nusxa bilan bir xil qadam va shartlarga ega. Ona tili mutaxassisi tahriri hali bajarilmagan.

[日本語](../ja/practice-full.md) · [Русский](../ru/practice-full.md) · [O‘zbekcha](../uz/practice-full.md)

[Mashqlar P0–P5](practice.md) · [Topshiriqlar M0–M5](missions.md)

## Qo‘llanmadan foydalanish

Avval P topshirig‘ini o‘qing; kerak bo‘lsa batafsil namunani qadam-baqadam bajaring. P - batafsil qadamli mashq. M da boshqa obyekt/qiymatni mustaqil quring. Topshiriq raqami dars raqami emas; o‘z sur’atingizda ishlang. P tugashi M bajarilganini anglatmaydi.

P0 → M0 → P1 → M1 → P2 → M2 → P3 → M3 → P4 → P5 → M4 → M5

P4 uchun ham M2 DNS kerak. P3 da DB ga IP va nom orqali ulanishni mashq qiling. Ilova db.lab.test dan foydalanadi. Practice → mission almashishdan oldin P5 da setup ni tugating.

P0-P4 va M0-M4 vazifalarining barchasi baholanadi. P uchun 60 ball, M uchun 63 ball: jami 123 ball. Shaxsiy namoyish, backup/restore, qo‘shimcha disk va app dasturlash talab qilinmaydi. 25 ballga o‘tkazishni o‘qituvchi alohida qiladi. E’lon qilingan muddatgacha qayta yuborish mumkin. Turli urinish PASS lari qo‘shilmaydi; eng yuqori ball avtomatik tanlanmaydi.

## Muhit va tayyorgarlik

Avval boshlang‘ich tarqatma imzosi, yangi beshta server yoki mavjud muhitga install, ichki SSH va shaxsiy ro‘yxatni tugating. Yo‘riqnoma zip dagi distribution/STUDENT.md da. Maxfiy kalitni umumiy Windows ga saqlamang; shaxsiy Academy hisobining CloudShell idan foydalaning. O‘qituvchi anonim Lab ID, fingerprint va muddatni beradi.

Umumiy private IP quyida; public IPv4 doimiy emas. AWS region us-east-1, Ubuntu24.04/amd64. RDP: labuser; SSM: ssm-user; ichki SSH: ubuntu. User nomi va server rolini adashtirmang.

| Role | Private IPv4 | Vazifa |
| --- | --- | --- |
| bastion | 10.20.1.10 | RDP3389 / Firefox / SSH |
| web | 10.20.1.20 | HTTP80 / private8080 / loopback8000 |
| dns | 10.20.2.10 | BIND UDP/TCP53 |
| db | 10.20.2.20 | PostgreSQL5432 |
| repo | 10.20.2.30 | Oldindan saqlangan imzolangan resurslar HTTP80 |

P0 va M0 da Session Manager’ni EC2 ro‘yxatidan oching. Keyingi qadam CloudShell orqali ulanishni so‘rasa, u yerda `aws ssm start-session --target i-server-ID` ni bajaring. Har ikkala holatda serverda `ssm-user` sifatida ishlaysiz.

Nano: faylni ochish → matn yozish → Ctrl+O → Enter bilan saqlash → Ctrl+X bilan chiqish. Sozlama bloki shell buyrug‘i emas. Psql ichida prompt o‘zgaradi; SQL/\password shu yerga yoziladi, \q Ubuntu ga qaytaradi. Xatodan keyin natijani tekshirmay davom etmang.

Raqamli izohlar shu qadamdagi tartib va maqsadni bildiradi. # shell, -- psql ichidagi izohdir. Izohni o‘zgartirish shart emas. Ulanish, editor va parol kiritish tugashini kutib, bittadan bajaring. Qatorga bo‘lingan buyruq bitta buyruq bo‘lib qoladi.

## Qadamlarni qanday o‘qish kerak

Avval Practice tavsifi va diagrammasini o‘qing, so‘ng qadamlarni qayerda bajarishni tekshiring. Buyruqlarni bittadan bajarib, natijani ko‘ring. Qator oxiridagi teskari qiya chiziq buyruq keyingi qatorda davom etishini bildiradi.

Bash blokini ko‘rsatilgan muhit terminaliga kiriting. Text bloki config matni, psql ichidagi kiritish yoki natija namunasi bo‘lishi mumkin; oldingi izohni o‘qing. # bilan boshlangan izoh comment hisoblanadi. Terminaldagi $ yoki postgres=# prompt ini command ga qo‘shmang. YOUR- qiymatlarini o‘zingiznikiga almashtiring.

Tekshirish tartibi: saqlangan fayl, sintaksis, service ga qo‘llash, haqiqiy ulanish. To‘g‘ri fayl ishlayotgan service yangi sozlamani ishlatayotganini hali isbotlamaydi. HTTP response, DNS answer yoki SQL natijasini log bilan solishtiring.

## Tayyor tizim va ulanish yo‘llari

| Manba | Manzil | Protocol / port | Maqsad |
| --- | --- | --- | --- |
| Windows PC | Web public IPv4 | TCP/80 | Internet Gateway orqali ochiq ro‘yxat va statik fayllarni ko‘rish. |
| Windows PC | bastion public IPv4 | TCP/3389 | Ruxsatli CIDR dan RDP bilan bastion ish stoliga kirish. |
| bastion | Web/DNS/DB/repo | TCP/22 | Boshqarish uchun ichki SSH; private key bastion ichida qoladi. |
| bastion / Web | DNS 10.20.2.10 | UDP+TCP/53 | lab.test nomlarini yechish. DNS Web sahifa mazmunini qaytarmaydi. |
| Web app | DB 10.20.2.20 | TCP/5432 | App DB role bilan SQL bajaradi. Windows dan DB ga bevosita ulanish ishlatilmaydi. |
| bastion | Web 10.20.1.20 | TCP/8080 | admin.lab.test admin oynasi; ochiq 80 portdan alohida. |
| Nginx on Web | 127.0.0.1 on Web | TCP/8000 | Shu Web ichidagi app ga uzatish; 127.0.0.1 - ayni joriy host. |

Boshlang‘ich SSM CloudShell dan EC2 ga alohida management yo‘lidir. U oddiy Web request yo‘liga qo‘shilmaydi. Jadvaldagi ichki IP va portlar shu Lab uchun, barcha Web tizimlari uchun emas.

## P0 Shaxsiy muhit va buyruqlarni bajarish joyi

### Nimani o‘rganamiz

EC2 ro‘yxatidan kerakli serverni tanlash, Session Manager orqali ulanish va topshiriq natijasini tekshirish.

### Topshiriq

Tayyor muhitingizda beshta serverning instance ID si va rolini tekshiring. Qaysi serverga va qaysi foydalanuvchi sifatida ulanganingizni aniqlang.

### Ulaniladigan serverlar

![Yashil strelka P0.2 da Web serverga ulanishni ko‘rsatadi.](../../assets/uz/p0-ssm.png)

Yashil strelka P0.2 da Web serverga ulanishni ko‘rsatadi.

**Practice0 da bajariladigan ishlar**

O‘z AWS hisobingizni, har bir server rolini va buyruq bajariladigan muhitni tekshiring.

### Yechim namunasi (bajarish tartibi)

#### P0.1 Beshta serverning instance ID sini tekshirish

**Bajarish muhiti:**

Talabaning shaxsiy AWS Console oynasi

**Maqsad va amallar:**

AWS Console tepasidagi Search maydoniga EC2 deb yozib, boshqaruv oynasini oching. EC2 → Instances ro‘yxatida Name ustunidan o‘z muhitingizdagi beshta serverni tekshiring. Shu qatordagi Instance ID ustunidan i- bilan boshlangan to‘liq ID ni ko‘ring.

EC2 ro‘yxatida serverni nomining qalin yozilgan oxirgi qismiga qarab tanlang. `xxxxx` o‘rnida o‘z Lab ID ingiz bo‘ladi.

![EC2 dagi Instances ro‘yxati. P0 uchun nomi `-web`, M0 uchun `-db`, `-dns`, `-repo` va `-bastion` bilan tugaydigan qatorlarni navbat bilan tanlang.](../../assets/shared/ec2-session-manager-instances.png)

EC2 dagi Instances ro‘yxati. P0 uchun nomi `-web`, M0 uchun `-db`, `-dns`, `-repo` va `-bastion` bilan tugaydigan qatorlarni navbat bilan tanlang.

#### P0.2 Session Manager orqali Web serverga ulanish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

**Maqsad va amallar:**

P0.1 da topilgan Web serverning **Instance ID** havolasini bosing. Tafsilotlarda **Connect** yonidagi o‘ng strelkani bosing va **Connect with SSM Session Manager** ni tanlang. Yangi varaqdagi terminalda quyidagi buyruqlarni bittadan bajaring. Dastlabki sozlashda yaratilgan `/etc/jdu-web/bootstrap.json` faylini `cat` bilan ko‘ring va `"role": "web"` yozuvini toping. Web serverga ulangan bo‘lsangiz, uy katalogida `nano` bilan tekshiruv faylini yarating.

![EC2 tafsilot oynasi. Connect yonidagi o‘ng strelkadan Connect with SSM Session Manager ni tanlang. Rasmda Web server ko‘rsatilgan.](../../assets/shared/ec2-session-manager-connect.png)

EC2 tafsilot oynasi. Connect yonidagi o‘ng strelkadan Connect with SSM Session Manager ni tanlang. Rasmda Web server ko‘rsatilgan.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Shu terminaldagi OS user nomini ko‘rsatish.
id -un
# 2. O‘z uy katalogingizga o‘ting.
cd ~
# 3. Joriy ish katalogini ko‘rsatish.
pwd
# 4. Administrator huquqi bilan /etc/jdu-web/bootstrap.json mazmunini o‘qish.
cat /etc/jdu-web/bootstrap.json
# 5. Faqat web deb yozing. Ctrl+O va Enter bilan saqlang, Ctrl+X bilan chiqing.
nano p0-connection.txt
# 6. Administrator huquqi bilan p0-connection.txt mazmunini o‘qish.
cat p0-connection.txt
```

**Kutilgan natija va ma’nosi:**

`id -un` buyrug‘i `ssm-user`, `pwd` esa `/home/ssm-user` ni ko‘rsatadi. JSON faylda `"role": "web"` bor va oxirgi `cat` buyrug‘i faqat bitta `web` satrini chiqaradi.

#### P0.3 RDP orqali bastion ish stolini ochish

**Bajarish muhiti:**

Talabaning Windows PC si (umumiy hisob)

**Maqsad va amallar:**

Windows dagi Remote Desktop Connection orqali o‘z oraliq serveringizning ish stolini oching.

**1. Oraliq serverni tanlang**

EC2 → Instances bo‘limida o‘z muhitingizdagi nomi `-bastion` bilan tugaydigan qatorni toping va shu qatordagi **Instance ID** ni bosing.

![Oraliq serverni tanlang](../../assets/shared/rdp-bastion-select-highlighted.png)

**2. Ommaviy IPv4 manzilini nusxalang**

Instans tafsilotlarida **Public IPv4 address** yonidagi nusxalash belgisini bosing. Keyingi qadamda o‘z oynangizdagi joriy ommaviy IPv4 manzilini ishlating. Rasmdagi manzil misol.

![Ommaviy IPv4 manzilini nusxalang](../../assets/shared/rdp-bastion-public-ip-highlighted.png)

![Windows+R tugmalarini bosib Run oynasini oching. Open maydoniga `mstsc /prompt` yozing va **OK** ni bosing.](../../assets/shared/windows-run-rdp-highlighted.png)

Windows+R tugmalarini bosib Run oynasini oching. Open maydoniga `mstsc /prompt` yozing va **OK** ni bosing.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Windows RDP ni hisob ma’lumotlarini so‘rash bilan ochish.
mstsc /prompt
```

**3. Ommaviy IPv4 manzilini kiritib ulaning**

Remote Desktop Connection oynasidagi **Computer** maydoniga 2-qadamda nusxalangan ommaviy IPv4 manzilini qo‘ying va **Connect** tugmasini bosing.

![Ommaviy IPv4 manzilini kiritib ulaning](../../assets/shared/rdp-connect-highlighted.png)

**4. Sertifikat ogohlantirishini tekshiring**

Bu oyna chiqsa, ulanish manzilini 2-qadamdagi ommaviy IPv4 manzili bilan solishtiring. O‘qituvchi bu sizning oraliq serveringiz va mashq sertifikati ekanini tasdiqlasa, **Yes** ni bosing. Tasdiqlanmasa, **No** ni bosing va o‘qituvchiga murojaat qiling.

![Sertifikat ogohlantirishini tekshiring](../../assets/shared/rdp-certificate-highlighted.png)

**5. Oraliq serverga kiring**

xrdp kirish oynasida **Session** maydonida `Xorg` tanlanganini tekshiring. **username** maydoniga `labuser`, **password** maydoniga dastlab belgilagan RDP parolingizni yozing va **OK** ni bosing.

![Oraliq serverga kiring](../../assets/shared/rdp-xrdp-login-highlighted.png)

**6. Ish stoli ochilganini tekshiring**

Uzoq ish stoli oynasining yuqori chapida **Applications** menyusi va **Home** belgisi ko‘rinsa, oraliq serverga ulangansiz.

![Ish stoli ochilganini tekshiring](../../assets/shared/rdp-desktop.png)

**Buyruq va sozlamalar ma’nosi:**

RDP bastion ekrani va kiritishni uzatadi. RDP ichidagi Firefox request i Windows emas, bastiondan chiqadi. Klaviatura tartibi paroldagi belgilarga ta’sir qiladi; interfeys tili va keyboard layout alohida sozlamadir.

**Kutilgan natija va ma’nosi:**

Oraliq serverning Ubuntu ish stoli (Xfce) ochiladi. Yuqori chapdagi Applications menyusidan Firefox va boshqa dasturlarni ochish mumkin.

**Ishlamasa:**

Login failed bo‘lsa user nomi va klaviatura tartibini tekshiring. Parolni chat ga yubormang. Ulanmasa joriy IP va ruxsatli CIDR ni o‘qituvchi bilan tekshiring; 3389 ni hammaga ochmang. RDP ni yopishdan oldin ishni saqlang.

### Tekshirish va topshirish

O‘qituvchi bergan baholash manzilini o‘z kompyuteringizdagi brauzerda oching va ta’lim muassasasining Google hisobi bilan kiring. Birinchi kirishda o‘z AWS muhitingizni ro‘yxatdan o‘tkazish bo‘limini tanlang va ekrandagi ko‘rsatmalarga amal qiling.

P0 qatoridagi **Baholash** tugmasini bosing. Shu sahifada natijani tekshirib, P0 qatorida **1 / 1** saqlanganiga ishonch hosil qiling.

## P1 HTTP orqali statik faylni qaytarish

### Nimani o‘rganamiz

Nginx, fayl joyi, tinglash porti, HTTP javobi va access log ni bog‘lash.

### Topshiriq

Nginx ni sozlab, `/var/www/jdu-practice/practice.txt` faylini HTTP orqali tarqating.

### Topshiriq diagrammasi

![VPC ochiq subnetida Web va Bastion serverlari, yopiq subnetida paketlar serveri joylashgan. Strelkalar HTTP yo‘llarini ko‘rsatadi.](../../assets/uz/p1.png)

- File: /var/www/jdu-practice/practice.txt
- URL path: /practice.txt

```text
JDU WEB-02 practice: HTTP response verified.
```

**Practice1 da bajariladigan ishlar**

Nginx da HTTP uchun TCP 80 portini oching va `/practice.txt` so‘roviga fayl matnini qaytaring. Web serverning o‘z terminalidan va Bastion terminalidan so‘rov yuboring, so‘ng ularni Nginx access log ida tekshiring.

### Yechim namunasi (bajarish tartibi)

#### P1.1 Ichki APT dan Nginx o‘rnatish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

**Maqsad va amallar:**

P0 dagidek Web serverga SSM orqali ulaning. Nginx paketini ichki Repo serveridan (`10.20.2.30`) yuklab olib, Web serverga o‘rnating.

![Nginx paketi Repo serveridan Web serverga yuklab olinadi.](../../assets/uz/p1-step-1.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ichki serverdagi paketlar ro‘yxatini yangilash.
sudo apt-get update
# 2. Ichki paket serveridan nginx ni o‘rnatish.
sudo apt-get install nginx
```

**Buyruq va sozlamalar ma’nosi:**

`apt-get update` mavjud paketlar ro‘yxatini yangilaydi. `apt-get install nginx` shu ro‘yxat yordamida Nginx ni o‘rnatadi.

**Kutilgan natija va ma’nosi:**

Ro‘yxat yangilanganda ichki server qatorida `Hit:` yoki `Get:` ko‘rinadi. `N: Ignoring file ... ubuntu.sources.jdu-disabled` xabari APT dastlabki sozlashda o‘chirilgan standart Ubuntu manbasi faylini o‘tkazib yuborganini bildiradi. Yuklash yoki imzo tekshiruvida xato bo‘lmasa, o‘rnatishni davom ettiring. Tasdiq so‘ralsa, `Y` kiriting.

**Ishlamasa:**

Paketlar ro‘yxatini olib bo‘lmasa, ichki paket serverining holati va IP manzilini tekshiring.

#### P1.2 Aniq matn yaratish va ruxsatlarni sozlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

**Maqsad va amallar:**

Matnni ish fayliga yozing, keyin uni Nginx fayllarni tarqatadigan katalogga nusxalang.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. O‘z uy katalogingizga o‘ting.
cd ~
# 2. Mashq katalogini yaratish; mavjud bo‘lsa saqlash.
mkdir -p jdu-web-practice/p1
# 3. Ish katalogini jdu-web-practice/p1 ga o‘zgartirish.
cd jdu-web-practice/p1
# 4. Joriy ish katalogini ko‘rsatish.
pwd
# 5. Practice.txt ni ochish: matn yozish, saqlash va chiqish.
nano practice.txt
```

**nano oynasiga yoziladigan matn**

```text
JDU WEB-02 practice: HTTP response verified.
```

nano oynasiga yuqoridagi qatorni aynan yozing va oxirida Enter tugmasini bosing. Ctrl+O va Enter orqali saqlang, Ctrl+X orqali chiqing. Terminalga qaytgach, 6-qadamdan davom eting.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 6. /var/www/jdu-practice katalogini yaratish.
sudo mkdir -p /var/www/jdu-practice
# 7. Fayllarni /var/www/jdu-practice/practice.txt ga nusxalash.
sudo cp practice.txt /var/www/jdu-practice/practice.txt
# 8. /var/www/jdu-practice/practice.txt egasi va guruhini root:www-data ga o‘zgartirish.
sudo chown root:www-data /var/www/jdu-practice/practice.txt
# 9. /var/www/jdu-practice/practice.txt huquqlarini 0640 ga o‘zgartirish.
sudo chmod 0640 /var/www/jdu-practice/practice.txt
# 10. Ko‘rsatilgan fayl owner, guruh, permission va nomini o‘qish.
stat -c '%U:%G %a %n' /var/www/jdu-practice/practice.txt
# 11. Administrator huquqi bilan /var/www/jdu-practice/practice.txt mazmunini o‘qish.
sudo cat /var/www/jdu-practice/practice.txt
```

**Buyruq va sozlamalar ma’nosi:**

`chown root:www-data` egani root, guruhni www-data qiladi. `chmod 0640` egaga o‘qish/yozish, guruhga o‘qish huquqini beradi; boshqalarga ruxsat yo‘q. Nginx worker process lari www-data sifatida ishlaydi va guruh huquqi bilan faylni o‘qiydi.

**Kutilgan natija va ma’nosi:**

`root:www-data 640 /var/www/jdu-practice/practice.txt` ko‘rinadi. Matn bitta qator: `JDU WEB-02 practice: HTTP response verified.`.

**Ishlamasa:**

Nano hali ochiq bo‘lsa, keyingi buyruqdan oldin faylni saqlab chiqing.

#### P1.3 Nginx da tarqatish katalogini sozlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

**Maqsad va amallar:**

`sudo nano /etc/nginx/sites-available/default` bilan sozlamani oching. Quyidagi blokni `listen 80` mavjud `server { ... }` ichiga, boshqa `location` bloklaridan tashqariga qo‘shing. `/practice.txt` so‘ralganda Nginx yo‘lni root ga qo‘shib, `/var/www/jdu-practice/practice.txt` ni o‘qiydi. Saqlang, sintaksisni tekshiring va sozlamani qayta yuklang.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. /etc/nginx/sites-available/default faylini nano da tahrirlash.
sudo nano /etc/nginx/sites-available/default
```

**Qo‘shish joyi**

![nano dagi Nginx ning mavjud sozlamasi. Yangi blok location / ni yopuvchi qavsdan keyin qo‘shiladi.](../../assets/shared/nginx-default-location-before.png)

nano da `location / {` ni toping. Ctrl+W orqali `location /` ni qidirish mumkin. `try_files $uri $uri/ =404;` qatorini ham, undan keyingi `}` ni ham o‘chirmang. Bu qavs mavjud `location /` blokini yopadi. Kursorni shu qavs ostidagi bo‘sh qatorga olib, quyidagi uch qatorni qo‘shing. Ularni `try_files` bilan yopuvchi qavs orasiga yozmang.

**nano da yoziladigan sozlama**

```text
location = /practice.txt {
    root /var/www/jdu-practice;
}
```

**Qo‘shilgandan keyingi joylashuv (parcha)**

Mavjud va yangi bloklar quyidagidek yonma-yon turadi. Ikkalasi ham mavjud `server { ... }` ichida bo‘ladi. Butun faylni bu misol bilan almashtirmang: boshqa sozlamalar va yuqoridagi `root /var/www/html;` qatori saqlansin.

```text
location / {
    try_files $uri $uri/ =404;
}

location = /practice.txt {
    root /var/www/jdu-practice;
}
```

`location = /practice.txt` so‘rov yo‘li `/practice.txt` ga aynan mos kelganda ishlaydi. Faqat shu holatda yangi root ishlatiladi va `/var/www/jdu-practice/practice.txt` o‘qiladi.

Sozlamani Ctrl+O, Enter bilan saqlang, Ctrl+X bilan chiqing. Terminalda keyingi buyruqlarni bajaring.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 2. Nginx ning to‘liq sozlamasini chiqarib, qanday yozilganini tekshirish.
sudo nginx -T
# 3. Nginx config sintaksisi va fayllarini tekshirish.
sudo nginx -t
# 4. nginx ni hozir yoqish va avtomatik start ni yoqish.
sudo systemctl enable --now nginx
# 5. nginx ni to‘xtatmay sozlamani qayta o‘qish.
sudo systemctl reload nginx
# 6. nginx joriy ish holatini o‘qish.
systemctl is-active nginx
# 7. Nginx TCP 80 portini, masalan 0.0.0.0:80 manzilida tinglayotganini tekshirish.
sudo ss -lntp
```

**Buyruq va sozlamalar ma’nosi:**

Nginx -T config ni ko‘rsatadi; -t sintaksisni tekshiradi. Systemctl enable keyingi boot da ishga tushishni, --now hozir ishga tushishni belgilaydi. Fayl saqlangach reload, service holati va portni tekshiring.

**Kutilgan natija va ma’nosi:**

Sintaksis tekshiruvida `syntax is ok` va `test is successful`, xizmat holatida `active` chiqadi. Nginx TCP 80 portini, masalan `0.0.0.0:80` manzilida tinglayotganini tekshiring.

**Ishlamasa:**

Sintaksis xatosida `nginx -t` ko‘rsatgan fayl va qatorni tuzating.

#### P1.4 Web ichidan javobni ko‘rish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

**Maqsad va amallar:**

Web server terminalida `curl` bilan HTTP so‘rov yuboring. `127.0.0.1` buyruq bajarilayotgan Web serverning o‘zini bildiradi.

![Bitta Web server ichida curl 127.0.0.1 manzilidagi Nginx ga so‘rov yuboradi.](../../assets/uz/p1-step-4.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. http://127.0.0.1/practice.txt manziliga HTTP so‘rov yuborish.
curl -i http://127.0.0.1/practice.txt
```

**Buyruq va sozlamalar ma’nosi:**

`127.0.0.1` - loopback manzili. So‘rov shu Web server ichidagi Nginx ga yetib boradi.

**Kutilgan natija va ma’nosi:**

HTTP 200 va practice.txt ichidagi `JDU WEB-02 practice: HTTP response verified.` qatori chiqadi.

**Ishlamasa:**

«Welcome to nginx» chiqsa, curl buyrug‘ida `/practice.txt` ko‘rsatilganini tekshiring. `http://127.0.0.1/` manzili Nginx bosh sahifasini qaytarishi mumkin.

#### P1.5 Ayni faylni Bastion serveridan tekshirish

**Bajarish muhiti:**

**Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)

**Maqsad va amallar:**

Bastion serverga SSM orqali ulaning va `curl` bilan Web serverga HTTP so‘rov yuboring. Ichki tarmoqdan Web serverning ichki IP manzili `10.20.1.20` ni kiriting.

![Bastion serveridagi curl Web serverning ichki IP manziliga so‘rov yuboradi.](../../assets/uz/p1-step-5.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. http://10.20.1.20/practice.txt manziliga HTTP so‘rov yuborish.
curl -i http://10.20.1.20/practice.txt
```

**Buyruq va sozlamalar ma’nosi:**

Manzil Web serverning ichki IP siga o‘zgaradi. Fayl yo‘li P1.4 dagidek `/practice.txt` bo‘lib qoladi.

**Kutilgan natija va ma’nosi:**

HTTP 200 va `JDU WEB-02 practice: HTTP response verified.` qatori chiqadi.

#### P1.6 So‘rovni log bilan bog‘lash va yuborish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

**Maqsad va amallar:**

Web ga qayting. Access log da vaqt, client IP, path va statusni ko‘ring. Bu fayl borligidan tashqari so‘rov ishlanganining dalilidir. Exit bilan CloudShell ga qaytgach, PC dagi Web Portal da P1 ni tanlang va «Baholash» tugmasini bosing.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Access log oxirgi 20 qatoridan oldingi HTTP so‘rovini topish.
sudo tail -n 20 /var/log/nginx/access.log
# 2. Joriy server session ini yopib CloudShell ga qaytish.
exit
```

**Buyruq va sozlamalar ma’nosi:**

Access log dagi vaqt, path va status ni oldingi curl bilan solishtiring. Tail oxirgi qatorlarni o‘qiydi, log ni o‘zgartirmaydi. Exit dan keyin PC brauzerida P1 ni tekshiring.

**Kutilgan natija va ma’nosi:**

Ekranda sakkizta tekshiruv natijasi va bajarilgan mezonlar soni ko‘rinadi. Tizim ochiq IP orqali HTTP ulanishini avtomatik tekshiradi.

**Ishlamasa:**

Ishlov davom etsa natijani yangilang. Saqlash xatosida sababni o‘qing. Checker kutgan matnni o‘zgartirmang.

### Natijani o‘qish namunasi (kiritmang)

```text
HTTP/1.1 200 OK

JDU WEB-02 practice: HTTP response verified.
```

Faqat kerakli qatorlar ko‘rsatilgan; haqiqiy javobda boshqa header lar ham bor. 200, matn va access log dagi path/status ni tekshiring.

### Tushunishni tekshirish (ballsiz)

Web ichida 200, bastiondan ulanish ishlamaydi. Faylni qayta yozishdan oldin nimani tekshirasiz?

**Izoh:**

Manzil IP, listen address/port va bastion → Web ruxsatini tekshiring. Fayl mazmuni va yetib borish alohida tekshiruvdir.

## P2 Ichki DNS va odatiy nom yechimi

**Practice2 da bajariladigan ishlar**

Ichki DNS ga Web va DB nomlarini yozing. Bastion va Web ni shu DNS ga sozlab, P1 faylini nom bilan oching.

### Topshiriq diagrammasi

![So‘rov manbalari - ochiq subnetdagi Bastion 10.20.1.10 va Web server 10.20.1.20. Yopiq subnetdagi DNS server 10.20.2.10 UDP va TCP 53-portda tinglaydi; tashqi nomlar forwarders dagi AWS DNS 10.20.0.2 ga yuboriladi.](../../assets/uz/p2.png)

### Yechim namunasi (bajarish tartibi)

#### P2.1 Paketlar serveridan BIND o‘rnatish

**Bajarish muhiti:**

**DNS server** (jdu-web-infrastructure-student-xxxxx-**dns**)

DNS serverda paketlar ro‘yxatini yangilang, BIND va tekshiruv vositalarini o‘rnating. Sozlashda xato bo‘lsa avvalgi holatga qaytish uchun tahrirlanadigan ikkita faylning backup nusxasini yarating.

![DNS serverga BIND o‘rnatiladi va uchta sozlama fayli tayyorlanadi.](../../assets/uz/p2-step-1.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ichki serverdagi paketlar ro‘yxatini yangilash.
sudo apt-get update
# 2. Ichki paket serveridan bind9 bind9-utils ni o‘rnatish.
sudo apt-get install bind9 bind9-utils
# 3. Sozlashda xato bo‘lsa avvalgi holatga qaytish uchun sozlama faylining backup nusxasini yaratish.
sudo cp -an /etc/bind/named.conf.options /etc/bind/named.conf.options.before-p2
# 4. Sozlashda xato bo‘lsa avvalgi holatga qaytish uchun sozlama faylining backup nusxasini yaratish.
sudo cp -an /etc/bind/named.conf.local /etc/bind/named.conf.local.before-p2
```

**Kutilgan natija va ma’nosi:**

`bind9` va `bind9-utils` o‘rnatiladi va ikkita `.before-p2` nusxasi yaratiladi.

#### P2.2 DNS tinglash manzili va so‘rov manbalarini sozlash

**Bajarish muhiti:**

**DNS server** (jdu-web-infrastructure-student-xxxxx-**dns**)

DNS serverning o‘z sozlamalarini o‘zgartiring. So‘rov yuboruvchining IP manzili, DNS server so‘rov qabul qiladigan manzil va tashqi nomlar uchun DNS manzili turli vazifalarni bajaradi.

| Sozlama | IP manzil nimani bildiradi | Bu ishdagi qiymatlar |
| --- | --- | --- |
| `jdu_clients` | So‘rov yuborishga ruxsat berilgan manbalar | DNS serverning o‘zidan tekshirish: `127.0.0.1`; Bastion: `10.20.1.10`; Web server: `10.20.1.20` |
| `listen-on` | DNS serverning so‘rov qabul qiladigan o‘z manzillari | `127.0.0.1` va DNS serverning ichki IP manzili `10.20.2.10` |
| `forwarders` | Tashqi nomlar haqidagi so‘rov yuboriladigan DNS | AWS DNS `10.20.0.2` |

`jdu_clients` da so‘rov manbalari, `listen-on` da esa DNS serverning o‘z manzillari ko‘rsatiladi. Bastion va Web server so‘rovlarini qabul qilish uchun `listen-on` ga `10.20.2.10` ni yozing.

Fayl tarkibini quyidagi sozlama bilan almashtiring. nano da Ctrl+W qidiradi, Ctrl+O va Enter saqlaydi, Ctrl+X chiqadi.

```bash
sudo nano /etc/bind/named.conf.options
```

**nano da kiritiladigan matn**

```text
acl "jdu_clients" { 127.0.0.1; 10.20.1.10; 10.20.1.20; };
options {
    directory "/var/cache/bind";
    listen-on { 127.0.0.1; 10.20.2.10; };
    listen-on-v6 { none; };
    allow-query { jdu_clients; };
    allow-recursion { jdu_clients; };
    allow-query-cache { jdu_clients; };
    recursion yes;
    forward only;
    forwarders { 10.20.0.2; };
    dnssec-validation no;
    allow-transfer { none; };
};
```

**Kutilgan natija va ma’nosi:**

`listen-on` da DNS serverning ichki IP manzili `10.20.2.10`, `forwarders` da AWS DNS `10.20.0.2` turadi.

#### P2.3 Nom va IPv4 manzillarini yozish

**Bajarish muhiti:**

**DNS server** (jdu-web-infrastructure-student-xxxxx-**dns**)

`named.conf.local` da BIND ga `lab.test` zona fayli yo‘lini ko‘rsating. `db.lab.test` da nomni IPv4 manzili bilan bog‘lovchi A yozuvlarini yozing.

`named.conf.local` oxiriga blokni qo‘shing. `lab.test` bloki mavjud bo‘lsa uni tahrirlang.

```bash
# 1. Zona fayli yo‘lini ko‘rsatish uchun named.conf.local ni ochish.
sudo nano /etc/bind/named.conf.local
```

**nano da kiritiladigan matn**

```text
zone "lab.test" {
    type primary;
    file "/etc/bind/zones/db.lab.test";
    allow-transfer { none; };
    allow-update { none; };
};
```

`zone "lab.test"` ushbu DNS server boshqaradigan nomlar sohasini belgilaydi. `type primary` nom va IP yozuvlari shu serverda saqlanishini bildiradi. `file` yozuvlar saqlanadigan zona faylining yo‘lini ko‘rsatadi. `allow-transfer` va `allow-update` uchun `none` mos ravishda butun zonani uzatish va tashqaridan avtomatik yangilashga ruxsat bermaydi.

`/etc/bind/zones/db.lab.test` faylini nano da ochib, quyidagi sozlamani kiriting va saqlang.

```bash
# 2. Zona fayli saqlanadigan katalogni yaratish.
sudo mkdir -p /etc/bind/zones
# 3. BIND katalogga kira olishi uchun ruxsatni 0755 qilish.
sudo chmod 0755 /etc/bind/zones
# 4. Nom va IP yoziladigan zona faylini ochish.
sudo nano /etc/bind/zones/db.lab.test
```

**nano da kiritiladigan matn**

```text
$TTL 300
@ IN SOA dns.lab.test. hostmaster.lab.test. (
    2026102301 3600 600 604800 300 )
@ IN NS dns.lab.test.
dns IN A 10.20.2.10
guide IN A 10.20.1.20
practice-db IN A 10.20.2.20
```

Faylga `lab.test` zonasining boshqaruv ma’lumotlari va nomlarga mos IP manzillar yozildi. Qisqa `guide` va `practice-db` nomlari `guide.lab.test` va `practice-db.lab.test` sifatida ishlatiladi.

| Yozuv | Kiritilgan sozlama |
| --- | --- |
| `$TTL 300` | Javobni cache da 300 soniya saqlab, qayta ishlatish mumkin |
| `@ IN SOA ...` | `lab.test` zona ma’lumotlari: `dns.lab.test.` - DNS server nomi, `hostmaster.lab.test.` - administratorning `hostmaster@lab.test` manzili |
| `2026102301` | Zona versiyasining seriya raqami. Yozuvlar o‘zgartirilganda joriy qiymatdan kattaroq raqamga yangilang |
| `@ IN NS dns.lab.test.` | Ushbu zonaga xizmat ko‘rsatadigan DNS server |
| `dns IN A 10.20.2.10` | `dns.lab.test` DNS serverning ichki IP manziliga moslanadi |
| `guide IN A 10.20.1.20` | `guide.lab.test` Web serverning ichki IP manziliga moslanadi |
| `practice-db IN A 10.20.2.20` | `practice-db.lab.test` DB serverning ichki IP manziliga moslanadi |

**Kutilgan natija va ma’nosi:**

`guide.lab.test` Web serverning `10.20.1.20`, `practice-db.lab.test` DB serverning `10.20.2.20` manziliga mos keladi.

#### P2.4 BIND ni ishga tushirib DNS serverning o‘zidan so‘rash

**Bajarish muhiti:**

**DNS server** (jdu-web-infrastructure-student-xxxxx-**dns**)

Sozlama va zona faylini tekshirib BIND ni ishga tushiring. `dig` DNS so‘rovini yuborib javobni ko‘rsatadi. `127.0.0.1` DNS serverning o‘zini bildiradi.

![DNS server shell idan 127.0.0.1 ga so‘rov yuborilib, BIND javobi tekshiriladi.](../../assets/uz/p2-step-4.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. BIND config va ulangan zone sintaksisini tekshirish.
sudo named-checkconf -z
# 2. Lab.test zone faylini tekshirish.
sudo named-checkzone lab.test /etc/bind/zones/db.lab.test
# 3. OS yuklanganda named avtomatik ishga tushishini yoqish.
sudo systemctl enable named
# 4. named ni yangi sozlama bilan qayta ishga tushirish.
sudo systemctl restart named
# 5. UDP 53 orqali guide.lab.test ni so‘rab javobini o‘qish.
dig @127.0.0.1 guide.lab.test A
# 6. TCP 53 orqali guide.lab.test ni so‘rab javobini o‘qish.
dig @127.0.0.1 guide.lab.test A +tcp
```

**Kutilgan natija va ma’nosi:**

Zona tekshiruvida `OK` chiqadi. UDP va TCP uchun `NOERROR` hamda `guide.lab.test` uchun `10.20.1.20` qaytadi.

**Ishlamasa:**

Xatoda sudo journalctl -u named -n 30 --no-pager ni o‘qing, sozlamani tuzatib yana tekshiring.

#### P2.5 BIND ni Bastion va Web serveridan tekshirish

**Bajarish muhiti:**

- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Buyruqlarni ikkala serverda bajaring. `dig` dagi `@10.20.2.10` faqat shu so‘rov uchun DNS serverni tanlaydi. `AXFR` zona yozuvlarini to‘liq ko‘chirishni so‘raydi. Unga ruxsat berilmaganini tekshiring.

`@10.20.2.10` - so‘rov yuboriladigan DNS server manzili. Javobdagi Web server IP manzili `10.20.1.20` va DB server IP manzili `10.20.2.20` boshqa vazifani bajaradi. `SERVER` qatorida DNS manzilini, `ANSWER SECTION` dagi A record da esa so‘ralgan nomning IP manzilini tekshiring.

![Bastion va Web serverlaridagi dig ichki DNS ga so‘rov yuboradi va javob oladi.](../../assets/uz/p2-step-5.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. UDP 53 orqali guide.lab.test ni so‘rab javobini o‘qish.
dig @10.20.2.10 guide.lab.test A
# 2. TCP 53 orqali practice-db.lab.test ni so‘rab javobini o‘qish.
dig @10.20.2.10 practice-db.lab.test A +tcp
# 3. UDP 53 orqali absent-p2.lab.test ni so‘rab javobini o‘qish.
dig @10.20.2.10 absent-p2.lab.test A
# 4. UDP 53 orqali aws.amazon.com ni so‘rab javobini o‘qish.
dig @10.20.2.10 aws.amazon.com A
# 5. Butun zone uchun AXFR so‘rab aniq rad etilishini tekshirish.
dig @10.20.2.10 lab.test AXFR
```

**Kutilgan natija va ma’nosi:**

`guide.lab.test` uchun `10.20.1.20`, `practice-db.lab.test` uchun `10.20.2.20` chiqadi. Ro‘yxatda yo‘q nom uchun `NXDOMAIN`, `aws.amazon.com` uchun IP qaytadi, zona uzatish rad etiladi.

#### P2.6 Ubuntu OS odatda ishlatadigan DNS ni sozlash

**Bajarish muhiti:**

- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Bastion va Web serverlarini bittadan sozlang. Brauzer va ilovalar nomni qidirganda Ubuntu ishlatadigan DNS sifatida Netplan da `10.20.2.10` ni belgilang.

![Bastion va Web serverlarining Netplan sozlamasida har bir Ubuntu OS ishlatadigan DNS belgilanadi.](../../assets/uz/p2-step-6.png)

Avval tarmoq interfeysi nomini va Netplan fayli nomini toping.

```bash
ip -br link
ls /etc/netplan
```

`ens5` va `YOUR-NETPLAN-FILE.yaml` o‘rniga haqiqiy nomlarni yozing. `networkctl status` dagi `Network File` kerakli Netplan faylini topishga yordam beradi.

```bash
networkctl status ens5
```

Quyida mavjud faylni tahrirlash namunasi. O‘z interfeysingiz bo‘limida `dhcp4-overrides` va `nameservers` ni qo‘shing yoki tuzating. Interfeys nomi va boshqa sozlamalarni saqlang.

```bash
sudo cp -an /etc/netplan/YOUR-NETPLAN-FILE.yaml /etc/netplan/YOUR-NETPLAN-FILE.yaml.before-p2
sudo nano /etc/netplan/YOUR-NETPLAN-FILE.yaml
```

**nano da kiritiladigan matn**

```text
network:
  version: 2
  ethernets:
    ens5:
      dhcp4: true
      dhcp4-overrides:
        use-dns: false
      nameservers:
        addresses: [10.20.2.10]
```

**Kutilgan natija va ma’nosi:**

IP manzilni DHCP orqali olishni saqlang. Faqat DNS ni avtomatik olishni o‘chiring va YAML chekinishlarini tekislang.

**Ishlamasa:**

Bir interface bir necha YAML da bo‘lsa, qiymatlar birlashadi. resolvectl dns da AWS DNS qolsa, tegishli barcha YAML va amaldagi sozlamani tekshiring.

#### P2.7 DNS sozlamasini qo‘llab sahifani nomi bilan ochish

**Bajarish muhiti:**

- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Netplan sozlamasini qo‘llang. `resolvectl dns` da DNS serverni, `getent` orqali Ubuntu nomni qanday yechishini tekshiring. So‘ng P1 faylini nom bilan oling.

![Bastiondagi curl va Firefox avval DNS orqali IP ni oladi, keyin Web serverga HTTP so‘rov yuboradi.](../../assets/uz/p2-step-7.png)

Ko‘k yo‘l curl ga, yashil yo‘l Firefox ga tegishli. Har ikkalasi 1-bosqichda DNS dan IP ni oladi, 2-bosqichda shu IP dagi Web serverga HTTP so‘rov yuboradi. Diagrammada Bastion tomoni ko‘rsatilgan; P2.7 buyruqlarini Web serverda ham bajaring.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Netplan YAML dan config yaratib, qo‘llashdan oldin sintaksisni tekshirish.
sudo netplan generate
# 2. Saqlangan netplan sozlamasini tarmoqqa qo‘llash.
sudo netplan apply
# 3. systemd-resolved ni yangi sozlama bilan qayta ishga tushirish.
sudo systemctl restart systemd-resolved
# 4. Odatiy resolver ishlatadigan DNS serverlarni ko‘rsatish.
resolvectl dns
# 5. Odatiy resolver orqali guide.lab.test IPv4 sini olish.
getent ahostsv4 guide.lab.test
# 6. Odatiy resolver orqali practice-db.lab.test IPv4 sini olish.
getent ahostsv4 practice-db.lab.test
# 7. http://guide.lab.test/practice.txt manziliga HTTP so‘rov yuborish.
curl -i http://guide.lab.test/practice.txt
```

**Kutilgan natija va ma’nosi:**

`resolvectl dns` da `10.20.2.10` chiqadi. Nomlar `10.20.1.20` va `10.20.2.20` ga yechiladi. HTTP `200` va `JDU WEB-02 practice: HTTP response verified.` qaytadi.

**Ishlamasa:**

dig o‘tib getent o‘tmasa, client resolver ini tekshiring. Firefox dagi DoH o‘chirilgan sozlamani saqlang.

#### P2.8 Sahifani Bastion brauzerida tekshirish

**Bajarish muhiti:**

**Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)

P0 dagidek Bastion serveriga RDP orqali ulanib, desktop ni oching. Ushbu mashqda **Firefox** ishlating.

1. Desktop ning chap yuqori burchagidagi **Applications** ni bosing.
2. **Internet → FireFox** ni tanlang. Qizil ramkalar bosiladigan joylarni ko‘rsatadi.

![Bastionda Applications, Internet va FireFox orqali Firefox ni ochish.](../../assets/shared/firefox-launch-menu.png)

Firefox ochilganini tekshiring. Uni standart brauzer qilish taklif etilsa, **Not now** ni tanlang.

Firefox da `http://10.20.1.20/practice.txt`, keyin `http://guide.lab.test/practice.txt` ni oching. O‘z kompyuteringizdagi baholash sahifasida P2 ni tekshiring.

**Kutilgan natija va ma’nosi:**

Ikkala URL da `JDU WEB-02 practice: HTTP response verified.` ko‘rinadi. Baholash sahifasida P2 ning 13 mezoni chiqadi.

### Natijani o‘qish namunasi (kiritmang)

```text
status: NOERROR
guide.lab.test.  300  IN  A  10.20.1.20
```

Dig ning qisqa namunasi: A dan keyin IPv4, 300 esa TTL. So‘rov SERVER i 10.20.2.10 ekanini alohida tekshiring.

## P3 PostgreSQL ga autentifikatsiya bilan ulanish

**Practice3 da bajariladigan ishlar**

DB serverda PostgreSQL ni sozlab, Web serverdan mashq DB siga parol bilan ulaning.

### Topshiriq diagrammasi

![DB server yopiq subnetdagi Repo serveridan PostgreSQL paketlarini yuklab olib o‘rnatadi. Ochiq subnetdagi Web server ichki DNS orqali DB nomini aniqlaydi va DB ga ulanadi.](../../assets/uz/p3.png)

### Yechim namunasi (bajarish tartibi)

#### P3.1 Paketlar serveridan PostgreSQL o‘rnatish

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

DB serverda PostgreSQL 16 ni o‘rnating. So‘ng DB huquqlarini sozlash va keyingi ilova mashqlari uchun kerakli fayllarni arxivdan chiqaring.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ichki serverdagi paketlar ro‘yxatini yangilash.
sudo apt-get update
# 2. Ichki paket serveridan postgresql-16 postgresql-client-16 ni o‘rnatish.
sudo apt-get install postgresql-16 postgresql-client-16
# 3. Belgilangan hash ni tekshirib o‘qituvchi app/SQL resurslarini ochish.
sudo python3 -B /var/lib/jdu-web/lesson-resources-r1/offline_assets.py
# 4. PostgreSQL version, cluster, port va holatini o‘qish.
pg_lsclusters
# 5. Postgres sifatida DB sozlamasini o‘qish: SHOW data_directory;
sudo -u postgres psql -X -d postgres -c "SHOW data_directory;"
```

**Kutilgan natija va ma’nosi:**

Fayllar ochilgach `Complete: Application and SQL files are ready.` va `PUBLIC_APP_RESOURCES_VERIFIED` chiqadi. App va SQL fayllari tayyor; bu bosqichda app ishga tushirilmaydi va SQL bajarilmaydi. Oldin yaratilgan muhitdagi `PUBLIC_APP_RESOURCES_VERIFIED; no application installed` xabari ham tekshirish va ochish muvaffaqiyatli ekanini bildiradi.

`pg_lsclusters` da `16` versiya va `main` klasteri chiqadi. Ma’lumot katalogi `/var/lib/postgresql/16/main`.

#### P3.2 PostgreSQL manzili va portini sozlash

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

`postgresql.conf` da DB serverning ichki IP manzili `10.20.2.20` va 5432-portni belgilang. Parollar uchun SCRAM-SHA-256 ni tanlang.

![DB serverda nano orqali postgresql.conf tahrirlanadi: DB ning manzili, porti va parol saqlash usuli belgilanadi. PostgreSQL ularni P3.4 dagi restart da o‘qiydi.](../../assets/uz/p3-step-2.png)

```bash
# 1. Xato bo‘lsa tiklash uchun backup yarating; mavjud backup ustiga yozmang.
sudo cp -an /etc/postgresql/16/main/postgresql.conf /etc/postgresql/16/main/postgresql.conf.before-p4
# 2. Manzil, port va parol sozlamalari uchun postgresql.conf ni nano da oching.
sudo nano /etc/postgresql/16/main/postgresql.conf
```

Bitta faylning ikki bo‘limini tahrirlang. Quyida kerakli uchta parametr bor. Qator boshidagi `#` comment hisoblanadi: parametrni yoqish uchun uni olib tashlang. Mavjud qatorlarni o‘zgartiring, takroriy parametr qo‘shmang.

**nano da kiritiladigan matn**

```text
listen_addresses = '10.20.2.20'
port = 5432
password_encryption = 'scram-sha-256'
```

**1. Connection Settings ostida listen_addresses va port ni sozlang**

Ctrl+W bilan `Connection Settings` ni qidiring. Ostidagi `#listen_addresses = 'localhost'` ni `listen_addresses = '10.20.2.20'` ga almashtiring. Yaqindagi `port = 5432` qiymatini 5432 holida qoldiring; boshida `#` bo‘lsa olib tashlang.

![Oldin: Connection Settings ostidagi manzil va port.](../../assets/shared/postgresql-connection-before.png)

Oldin: Connection Settings ostidagi manzil va port.

![Keyin: listen_addresses - DB serverning ichki IP manzili, port - 5432.](../../assets/shared/postgresql-connection-after.png)

Keyin: listen_addresses - DB serverning ichki IP manzili, port - 5432.

**2. Authentication ostida password_encryption ni sozlang**

Ctrl+W bilan `password_encryption` ni qidiring. `# - Authentication -` comment ostidagi boshlang‘ich `#` ni olib, `password_encryption = 'scram-sha-256'` qiling. Bu keyin belgilanadigan parol ma’lumotlarini saqlash usulidir.

![Oldin: Authentication ostida password_encryption comment qilingan.](../../assets/shared/postgresql-authentication-before.png)

Oldin: Authentication ostida password_encryption comment qilingan.

![Keyin: qator boshidagi # olib tashlangan, scram-sha-256 yoqilgan.](../../assets/shared/postgresql-authentication-after.png)

Keyin: qator boshidagi # olib tashlangan, scram-sha-256 yoqilgan.

Ctrl+O → Enter bilan saqlang, Ctrl+X bilan nano ni yoping.

**Kutilgan natija va ma’nosi:**

Uchta parametrni bitta faylga saqlang. Qayta ishga tushirish kirish sozlangach P3.4 da bajariladi.

#### P3.3 Web serveridan DB ulanishiga ruxsat berish

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

`pg_hba.conf` da ulanish manbasi, DB va rollar ko‘rsatiladi. P3 da Web serverning `10.20.1.20` ichki manzilidan mashq DB siga ikkita mashq roli bilan ulanishga ruxsat bering.

**Shu qadamdagi oltita faol qoidani qoldiring. `replication` uchun boshlang‘ich uchta qatorni ham o‘chiring. `#` bilan boshlangan izohlarni qoldirish mumkin.**

![DB serverdagi pg_hba.conf ga Web manbasi IP si, DB, rollar va authentication usuli yoziladi. Web dan haqiqiy ulanish P3.7 da tekshiriladi.](../../assets/uz/p3-step-3.png)

```bash
# 1. Xato bo‘lsa tiklash uchun backup yarating; mavjud backup ustiga yozmang.
sudo cp -an /etc/postgresql/16/main/pg_hba.conf /etc/postgresql/16/main/pg_hba.conf.before-p4
# 2. Manba va authentication sozlamalari uchun pg_hba.conf ni nano da oching.
sudo nano /etc/postgresql/16/main/pg_hba.conf
```

Ctrl+W bilan `Database administrative login` ni qidiring. Ostidagi `local all postgres peer` ni saqlang va qoidalarni quyidagi olti qator tartibiga keltiring. Comment qatorlari qolishi mumkin. Boshlang‘ich 127.0.0.1/32, ::1/128 va `replication` qoidalarini o‘chiring.

![Oldin: Database administrative login ostida local va host boshlang‘ich qoidalari bor.](../../assets/shared/postgresql-hba-before.png)

Oldin: Database administrative login ostida local va host boshlang‘ich qoidalari bor.

**nano da kiritiladigan matn**

```text
local all postgres peer
local all all reject
host jdu_catalog_practice catalog_practice_setup 10.20.1.20/32 scram-sha-256
host jdu_catalog_practice catalog_practice_app 10.20.1.20/32 scram-sha-256
host all all 0.0.0.0/0 reject
host all all ::/0 reject
```

**Qoidalar yuqoridan pastga qanday tekshiriladi**

PostgreSQL ulanish usuli, DB, rol va manbaga birinchi mos kelgan qatorni ishlatadi. Authentication xato bo‘lsa pastdagi qatorda qayta urinmaydi. Quyidagi misollarni ko‘rib chiqing.

1. **DB server ichidagi boshqaruv ulanishi.** `sudo -u postgres psql` shu serverdagi Unix socket orqali ulanadi, shuning uchun `local` tekshiriladi. Birinchi qator DB roli postgres ga mos. `peer` OS dan olingan user nomini DB roli bilan solishtiradi: bu misolda OS user postgres DB roli postgres sifatida tekshiriladi.

2. **Boshqa DB roli bilan server ichidagi ulanish.** Masalan, `catalog_practice_app` bilan Unix socket ulanishi birinchi postgres qatoriga mos kelmaydi va keyingi `local all all reject` da rad etiladi. Birinchi qatorga mos kelgan postgres ulanishi qayta tekshirilmaydi.

3. **Web serverdan ulanish.** `host` TCP/IP ulanishini bildiradi. Bu yerda TCP ulanishi VPC ichidan keladi. Manba `10.20.1.20`, DB `jdu_catalog_practice` va rol `catalog_practice_app` bo‘lsa, mos host qatorida SCRAM paroli tekshiriladi. Ikkinchi ruxsat qatori shu DB ning sozlash roli uchun ishlatiladi.

4. **Ruxsat berilgan juftliklardan boshqa TCP ulanishlari.** Masalan, bastion `10.20.1.10` manbasi ikkita ruxsat qatoriga mos kelmaydi. `host all all 0.0.0.0/0 reject` qolgan IPv4 ulanishlarini, oxirgi `::/0` esa IPv6 ulanishlarini rad etadi. Shu serverning o‘zidan kelgan TCP ham `host` bo‘ladi; local dan farqi ulanish usulidadir.

To‘g‘ri yozilishi - **`scram-sha-256`**. `scream-sha-256` yozilsa usul tanilmaydi va PostgreSQL ishga tushmaydi.

Ctrl+O → Enter bilan saqlang, Ctrl+X bilan nano ni yoping.

**Kutilgan natija va ma’nosi:**

PostgreSQL yuqoridan birinchi mos qatorni ishlatadi. Avval ruxsat qatorlari, oxirida qolgan ulanishlar uchun `reject` turadi.

#### P3.4 PostgreSQL ni qayta ishga tushirib sozlamani tekshirish

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

Saqlangan parametr va kirish qoidalarini qo‘llash uchun PostgreSQL ni qayta ishga tushiring.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. postgresql@16-main ni yangi sozlama bilan qayta ishga tushirish.
sudo systemctl restart postgresql@16-main
# 2. postgresql@16-main joriy ish holatini o‘qish.
systemctl is-active postgresql@16-main
# 3. PostgreSQL 10.20.2.20:5432 da tinglayotganini tekshirish.
sudo ss -lntp
# 4. OS user postgres sifatida psql ni ishga tushirib, quyidagi SQL orqali parol ma’lumotlarini saqlash usulini tekshirish.
sudo -u postgres psql -X -d postgres -c "SHOW password_encryption;"
# 5. OS user postgres sifatida psql ni ishga tushirib, quyidagi SQL orqali pg_hba.conf dagi xatolarni tekshirish. Xato bo‘lmasa 0 qator.
sudo -u postgres psql -X -d postgres -c \
  "SELECT line_number,error FROM pg_hba_file_rules WHERE error IS NOT NULL;"
```

**Kutilgan natija va ma’nosi:**

Xizmat `active`, manzil va port `10.20.2.20:5432`, parol saqlash usuli `scram-sha-256`, kirish xatolari `(0 rows)`.

#### P3.5 Mashq DB va rollarni yaratish, public sxemasi egasini belgilash

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

DB server terminalida `psql` ni oching. `postgres=#` chiqqach `catalog_practice_setup` va `catalog_practice_app` rollarini yarating. `catalog_practice_setup` egasi bilan `jdu_catalog_practice` mashq DB sini yarating. `\connect` bilan mashq DB siga o‘ting. Taklif satri `jdu_catalog_practice=#` ga o‘zgargach, `ALTER SCHEMA` ni kiritib, `public` sxemasi egasi sifatida ham `catalog_practice_setup` ni belgilang. Egasini `\dn public` bilan tekshiring, `\q` bilan terminalga qayting va qolgan huquqlarni tayyor SQL bilan sozlang.

![DB serverdagi psql da rollar va DB ni yarating. Mashq DB siga o‘tib, ALTER SCHEMA bilan public sxemasi egasini belgilang.](../../assets/uz/p3-step-5.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. DB OS terminalida postgres sifatida psql ochish; keyingi amallar psql ichida.
sudo -u postgres psql -X -d postgres
```

Bundan keyin psql ichida kiriting

```sql
-- 2. Kirish huquqiga ega catalog_practice_setup DB rolini yaratish.
CREATE ROLE catalog_practice_setup LOGIN;
-- 3. Kirish huquqiga ega catalog_practice_app DB rolini yaratish.
CREATE ROLE catalog_practice_app LOGIN;
-- 4. Sozlash rolini ega qilib mashq DB sini yaratish.
CREATE DATABASE jdu_catalog_practice OWNER catalog_practice_setup ENCODING 'UTF8' TEMPLATE template0;
-- 5. Yaratilgan mashq DB siga o‘tish.
\connect jdu_catalog_practice
-- 6. Joriy DB da public sxemasi egasini o‘zgartirish.
ALTER SCHEMA public OWNER TO catalog_practice_setup;
-- 7. Public sxemasi egasini ko‘rsatish.
\dn public
-- 8. Psql dan chiqib ayni DB server OS terminaliga qaytish.
\q
```

`\q` bilan OS terminaliga qaytgach, quyidagi buyruqlar bilan DB va `public` sxemasi huquqlarini sozlang. `python3` SQL ga mashq nomlarini qo‘yadi, `psql` esa uni mashq DB sida bajaradi.

```bash
# 9. Ish katalogini /var/lib/jdu-web/lesson-resources-r1/app ga o‘zgartirish.
cd /var/lib/jdu-web/lesson-resources-r1/app
# 10. DB ga ulanish huquqini va catalog_practice_app roliga public sxemasi uchun USAGE huquqini beruvchi SQL ni yaratib postgres orqali kerakli DB ga qo‘llash.
python3 -B profile_sql.py --profile practice 02_prepare_schema.sql | sudo -u postgres \
  psql -X -v ON_ERROR_STOP=1 -d jdu_catalog_practice
```

**Kutilgan natija va ma’nosi:**

`ALTER SCHEMA` chiqadi. `\dn public` natijasidagi `Owner` ustunida `catalog_practice_setup` ko‘rinadi. Tayyor SQL qo‘llangach, oxirida `ALTER ROLE` ikki marta chiqadi.

#### P3.6 Har bir DB roliga parol belgilash

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

DB serverda `psql` ni oching. `\password` ni bittadan bajarib, har bir rolga kamida 4 belgili parol belgilang. Tasdiqlash uchun har bir rolning parolini ikki marta kiriting. Belgilar ekranda ko‘rinmaydi. Bu parollar P4 da ham kerak bo‘ladi.

![DB serverdagi psql da har bir DB roliga parol belgilanadi. PostgreSQL parol ma’lumotlarini SCRAM shaklida saqlaydi; kiritilgan belgilar terminalda ko‘rinmaydi.](../../assets/uz/p3-step-6.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. DB OS terminalida postgres sifatida psql ochish; keyingi amallar psql ichida.
sudo -u postgres psql -X -d postgres
```

Bundan keyin psql ichida kiriting

```sql
-- 2. Psql ichida catalog_practice_setup parolini yashirin kiritish.
\password catalog_practice_setup
-- 3. Psql ichida catalog_practice_app parolini yashirin kiritish.
\password catalog_practice_app
-- 4. Psql ichida mashq DB role atribut va huquqlarini tekshirish.
\du catalog_practice_*
-- 5. Psql dan chiqib ayni DB server OS terminaliga qaytish.
\q
```

**Kutilgan natija va ma’nosi:**

`\du` chiqishida `catalog_practice_setup` va `catalog_practice_app` ko‘rinadi.

#### P3.7 Web serveridan mashq DB ga ulanish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

P0 dagidek Web server uchun Session Manager ni oching. `psql` da avval DB ichki IP manzilini, keyin P2 dagi `practice-db.lab.test` nomini kiriting. Har ikki ulanishda P3.6 dagi `catalog_practice_app` parolini ishlating.

![Web serverdagi psql DB serverning TCP 5432 portiga ulanadi. Nom ishlatilganda ichki DNS 10.20.2.20 ni qaytaradi. SQL natijasi Web dagi psql ga qaytadi.](../../assets/uz/p3-step-7.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ichki paket serveridan postgresql-client-16 ni o‘rnatish.
sudo apt-get install postgresql-client-16
# 2. Web dan kerakli DB ga mavjud parol bilan ulanib SELECT natijasini o‘qish.
psql -X -h 10.20.2.20 -U catalog_practice_app -d jdu_catalog_practice -W -c \
  'SELECT current_database(),current_user,1 AS value;'
# 3. Odatiy resolver orqali practice-db.lab.test IPv4 sini olish.
getent ahostsv4 practice-db.lab.test
# 4. Web dan kerakli DB ga mavjud parol bilan ulanib SELECT natijasini o‘qish.
psql -X -h practice-db.lab.test -U catalog_practice_app -d jdu_catalog_practice -W -c \
  'SELECT current_database(),current_user,1 AS value;'
```

**Kutilgan natija va ma’nosi:**

Ikkala ulanishda `jdu_catalog_practice` DB si, `catalog_practice_app` roli va `1` qiymati chiqadi.

**Ishlamasa:**

IP orqali ulanish ishlasa, nom orqali esa ishlamasa, P2 dagi tizim DNS i va mashq DB nomini tekshiring. Autentifikatsiya rad etilsa, manba, DB, rol va parolni tekshiring. Sinash uchun DB ni Internet ga ochmang.

#### P3.8 Baholash uchun DB parolini Web serverda saqlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

P3.7 da ulanish muvaffaqiyatli bo‘lgach, o‘sha Web server terminalida quyidagi saqlash buyrug‘ini bajaring. Ikkala so‘rovga ham P3.7 da ishlatgan `catalog_practice_app` parolini kiriting. Kiritilgan belgilar ko‘rinmaydi. Baholash avval saqlangan parol bilan ulanishni, keyin noto‘g‘ri parol, ruxsat berilmagan rol yoki DB bilan ulanish rad etilishini tekshiradi. Saqlash tugagani haqida xabar chiqqach, kompyuteringizda baholash sahifasini ochib P3 ni tekshiring.

![Web terminalida P3.6 da belgilangan mavjud parol kiritiladi. database_secret.py uni Web dagi faqat root uchun faylga saqlaydi. DB roli paroli P3.6 da belgilanadi.](../../assets/uz/p3-step-8.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Mavjud mashq DB parolini yashirin kiritib, faqat Web da saqlash.
sudo python3 -B /var/lib/jdu-web/lesson-resources-r1/database_secret.py --profile \
  practice
```

**Kutilgan natija va ma’nosi:**

Terminalda `Complete: The existing database password has been saved on the Web server for grading.` va `D11_EXISTING_DB_PASSWORD_STORED_LOCALLY` chiqadi. Baholash sahifasida P3 ning to‘qqiz mezoni ko‘rinadi.

**Ishlamasa:**

Fayl mavjud bo‘lsa qayta yaratmang. P4 da ayni DB paroli app sozlamasiga kiritiladi. M3 alohida mission DB/rollaridan foydalanadi.

### Natijani o‘qish namunasi (kiritmang)

```text
current_database    | current_user         | value
jdu_catalog_practice | catalog_practice_app | 1
```

SELECT natijasini o‘qish namunasi; ustun kengligi boshqacha bo‘lishi mumkin. DB, role va value=1 ni tekshiring. Bu table o‘zgartirish huquqini isbotlamaydi.

## P4 Berilgan app ni Web va DB bilan bog‘lash

**Practice4 da bajariladigan ishlar**

Web serverda jihozlar ilovasini ishga tushirib DB ga ulang. Ochiq ro‘yxat va Bastiondan boshqaruvni sozlang.

### Topshiriq diagrammasi

![Foydalanuvchi ochiq subnetdagi Web serverga, administrator esa shu subnetdagi Bastion orqali ulanadi. Web server yopiq subnetdagi DB ga ulanadi.](../../assets/uz/p4.png)

**Ishni boshlashdan oldin uchta yordamchi dastur vazifasini ko‘rib chiqing**

- **`configuration.py` (P4.4-P4.5, Web server)** mashq DB nomi va rolini tanlaydi, P3 da belgilangan parolni yashirin kiritishni so‘raydi. Django uchun maxfiy kalit yaratadi va odatiy ish hamda dastlabki sozlash uchun ulanish sozlamalarini faqat `root` o‘qiy oladigan fayllarga yozadi.
- **`manage_secure.py` (P4.5, P4.7, Web server)** sozlama faylini `root` huquqi bilan o‘qiydi, so‘ng `catalog` OS foydalanuvchisiga o‘tib, ko‘rsatilgan Django amalini bajaradi.
- **`profile_sql.py` (P4.6, DB server)** tayyor `03_runtime_grants.sql` faylini tanlangan profilning DB va rol nomlariga moslab chiqaradi. Chiqarilgan SQLni `psql` qabul qilib, DBga qo‘llaydi.

### Yechim namunasi (bajarish tartibi)

#### P4.1 DNS ni tekshirish va Python paketlarini tayyorlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Avval Web serverdan DB va boshqaruv sahifasi nomlarini yeching. So‘ng paketlar serveridan Python vositalarini o‘rnating, ilova va Python paketlarini oching.

![DNS va paketlarni tayyorlash. Server nomlarini tekshirish. Python vositalarini paket serveridan o‘rnatish. Berilgan ilova va wheel fayllarini tekshirib ochish.](../../assets/uz/p4-step-1.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Odatiy resolver orqali db.lab.test IPv4 sini olish.
getent ahostsv4 db.lab.test
# 2. Odatiy resolver orqali admin.lab.test IPv4 sini olish.
getent ahostsv4 admin.lab.test
# 3. Ichki paket serveridan python3-venv python3-pip ni o‘rnatish.
sudo apt-get install python3-venv python3-pip
# 4. Imzo/hash ni tekshirib app va belgilangan wheel larni tayyorlash.
sudo python3 -B /var/lib/jdu-web/lesson-resources-r1/offline_assets.py --wheels
# 5. /var/lib/jdu-web/lesson-resources-r1/app dagi serverlarni sozlash fayllarini ro‘yxatlash.
ls /var/lib/jdu-web/lesson-resources-r1/app
# 6. /var/lib/jdu-web/lesson-resources-r1/wheels dagi serverlarni sozlash fayllarini ro‘yxatlash.
ls /var/lib/jdu-web/lesson-resources-r1/wheels
```

**Kutilgan natija va ma’nosi:**

`db.lab.test` uchun `10.20.2.20`, `admin.lab.test` uchun `10.20.1.20` chiqadi. Terminalda `PUBLIC_APP_RESOURCES_VERIFIED` hamda 7 ta wheel fayli tayyorligini bildiruvchi `OFFLINE_WHEELS_READY=7` yoki `SIGNED_OFFLINE_WHEELS_READY=7` ko‘rinadi.

#### P4.2 Ilovani joylab unga alohida Python muhiti yaratish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Fayllarni `/opt/jdu-catalog/app` ga nusxalang. `venv` orqali ilova muhitini yaratib, tayyor paketlarni o‘rnating. `pip` tashqi saytga murojaat qilmasdan fayllar xeshlarini tekshiradi.

![Ilovani joylash va Python muhiti. Web terminalida ilova fayllarini nusxalash. venv yaratib, tayyor wheel fayllaridan paketlarni o‘rnatish.](../../assets/uz/p4-step-2.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. /opt/jdu-catalog/app katalogini yaratish.
sudo mkdir -p /opt/jdu-catalog/app
# 2. /opt/jdu-catalog/app egasi va guruhini root:root ga o‘zgartirish.
sudo chown root:root /opt/jdu-catalog/app
# 3. /opt/jdu-catalog/app huquqlarini 0755 ga o‘zgartirish.
sudo chmod 0755 /opt/jdu-catalog/app
# 4. Fayllarni /opt/jdu-catalog/app/ ga nusxalash.
sudo cp -a /var/lib/jdu-web/lesson-resources-r1/app/. /opt/jdu-catalog/app/
# 5. App uchun alohida Python venv yaratish.
sudo python3 -m venv /opt/jdu-catalog/venv
# 6. Python bog‘liqliklarini faqat ichki wheel va lock/hash bilan o‘rnatish.
sudo /opt/jdu-catalog/venv/bin/python -m pip --isolated --no-cache-dir install \
  --no-index --find-links=/var/lib/jdu-web/lesson-resources-r1/wheels \
  --only-binary=:all: --require-hashes -r \
  /var/lib/jdu-web/lesson-resources-r1/requirements.lock
# 7. O‘rnatilgan Python bog‘liqliklari mosligini tekshirish.
sudo /opt/jdu-catalog/venv/bin/python -m pip check
```

**Kutilgan natija va ma’nosi:**

Oxirgi `pip check` natijasida `No broken requirements found.` chiqadi.

#### P4.3 Ilovani ishga tushiradigan OS foydalanuvchisini yaratish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Web serverda ilovani ishlatuvchi `catalog` OS foydalanuvchisini yarating. CSS va boshqa fayllar katalogini yaratib, `catalog` ga yozish huquqini bering.

![Xizmat foydalanuvchisi va statik fayllar katalogi. Web terminalida alohida OS foydalanuvchisini yaratish. Statik fayllar katalogini yaratib, catalog ga yozish huquqini berish.](../../assets/uz/p4-step-3.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. App uchun login shell va home siz catalog tizim user ini yaratish.
sudo useradd --system --user-group --home-dir /nonexistent --no-create-home --shell \
  /usr/sbin/nologin catalog
# 2. /var/lib/jdu-catalog katalogini yaratish.
sudo mkdir -p /var/lib/jdu-catalog
# 3. /var/lib/jdu-catalog egasi va guruhini root:root ga o‘zgartirish.
sudo chown root:root /var/lib/jdu-catalog
# 4. /var/lib/jdu-catalog huquqlarini 0755 ga o‘zgartirish.
sudo chmod 0755 /var/lib/jdu-catalog
# 5. /var/lib/jdu-catalog/static katalogini yaratish.
sudo mkdir -p /var/lib/jdu-catalog/static
# 6. /var/lib/jdu-catalog/static egasi va guruhini catalog:catalog ga o‘zgartirish.
sudo chown catalog:catalog /var/lib/jdu-catalog/static
# 7. /var/lib/jdu-catalog/static huquqlarini 0755 ga o‘zgartirish.
sudo chmod 0755 /var/lib/jdu-catalog/static
# 8. Catalog user UID, GID va guruhlarini tekshirish.
id catalog
# 9. Catalog user home va login shell ini tekshirish.
getent passwd catalog
```

**Kutilgan natija va ma’nosi:**

Natijada `catalog` foydalanuvchisi va `/usr/sbin/nologin` ko‘rinadi. `/var/lib/jdu-catalog/static` egasi va guruhi `catalog`.

**Ishlamasa:**

Ruxsat xatosini chmod -R 777 yoki catalog ga sudo berish bilan hal qilmang. Aniq katalog va egasini solishtiring.

#### P4.4 Ilovaning odatiy DB ulanishini sozlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

`YOUR-CURRENT-WEB-PUBLIC-IP` o‘rniga AWS Console dagi Web serverning joriy ochiq IPv4 manzilini yozing. So‘ralganda DB serverda P3.6 da `catalog_practice_app` roliga belgilagan parolni kiriting. Bu P3.7 da mashq DB siga ulanish uchun ishlatgan parolingiz. Yaratilgan mashq sozlamasini ilova uchun tanlang. Kiritilgan belgilar ekranda ko‘rinmaydi.

![Odatiy ish uchun DB ulanish sozlamalari. P3 da belgilangan odatiy rol parolini Web terminalida kiritish. Start uchun sozlamani tanlab, egasi va huquqlarini ko‘rsatish.](../../assets/uz/p4-step-4.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. AWS Console dagi joriy Web public IPv4 ni belgilash.
PUBLIC_WEB_IPV4='YOUR-CURRENT-WEB-PUBLIC-IP'
# 2. Mashq DB si va odatiy ish rolini tanlab, yashirin kiritilgan parol va maxfiy kalitni sozlamaga yozish.
sudo python3 -B /opt/jdu-catalog/app/configuration.py create-runtime --profile \
  practice --public-web-ipv4 "$PUBLIC_WEB_IPV4"
# 3. Saqlangan mashq sozlamasini keyingi start uchun app.env fayliga yozish.
sudo python3 -B /opt/jdu-catalog/app/configuration.py activate --profile practice
# 4. Maxfiy qiymatlarni chiqarmay, app.env formati, ulanish sozlamalari va huquqlarini tekshirish.
sudo python3 -B /opt/jdu-catalog/app/configuration.py check --phase runtime
# 5. app.env faylining huquqlari, egasi va guruhini ko‘rsatish.
sudo ls -la /etc/jdu-catalog/app.env
```

**Kutilgan natija va ma’nosi:**

`CATALOG_ENV_CREATED=practice`, `CATALOG_PROFILE_ACTIVATED=practice` va `CATALOG_ENV_VALID` chiqadi. `ls -la` satri `-rw-------` (`600` huquqi) bilan boshlanishini hamda egasi va guruhi `root root` ekanini tekshiring.

**Ishlamasa:**

**Parolni unutgan bo‘lsangiz**, P3.6 da `catalog_practice_app` roli uchun belgilab, saqlab qo‘ygan parolingizni tekshiring. Uni topa olmasangiz, DB serverdagi `psql` da P3.6 dagi `\password catalog_practice_app` buyrug‘i bilan yangi parol belgilang va P3.7 bo‘yicha ulanishni tekshiring. P3.8 da baholash uchun saqlangan parolni ham yangilash kerak. Saqlash buyrug‘i mavjud fayl ustiga yozmaydi. Yangilash usulini o‘qituvchidan so‘rang.

#### P4.5 Ilova jadvallari va administratorini tayyorlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Vaqtinchalik sozlama yaratishda P3 dagi `catalog_practice_setup` parolini kiriting. Jadvallar va namunaviy jihozlarni yaratish uchun buyruqlarni bittadan bajaring. Oxirida `practice_admin` uchun kamida to‘rt belgili parol tanlang va bir xil parolni ikki marta kiriting. Bu Labning DB paroli bilan bir xil bo‘lishi mumkin. Kiritilgan belgilar ekranda ko‘rinmaydi.

![Vaqtinchalik sozlama va DBni tayyorlash. Web terminalida sozlash roli parolini kiritib, vaqtinchalik fayl yaratish. Faylni root sifatida o‘qib, Django amallarini catalog sifatida bajarish.](../../assets/uz/p4-step-5.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Sozlash roli va uning mavjud paroli bilan vaqtinchalik setup.env faylini tayyorlash.
sudo python3 -B /opt/jdu-catalog/app/configuration.py create-setup --profile practice
# 2. Setup rejimida app sozlama xatolarini tekshirish.
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup check
# 3. O‘qituvchi migration larini bajarib, kerakli DB jadvallarini yaratish.
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup migrate
# 4. Belgilangan boshlang‘ich ma’lumotni mashq DB ga yozish.
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup seed_catalog
# 5. App administratorini yaratib parolini yashirin kiritish.
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase setup create_lab_admin
```

**Kutilgan natija va ma’nosi:**

11 ta ilova jadvali va uchta namunaviy jihoz yaratiladi. Boshqaruv sahifasiga `practice_admin` bilan kirasiz.

**Ishlamasa:**

`PasswordConfirmationMismatch` chiqsa, ikkala so‘rovda ham P3.6 da `catalog_practice_setup` roli uchun belgilangan parolni bir xil kiriting. Parol kiritilgandan keyin `create_lab_admin` buyrug‘ida `CommandError` chiqsa, faqat shu buyruqni takrorlang va kamida to‘rt belgili bir xil parolni ikki marta kiriting.

#### P4.6 Ilovaning DB roliga kerakli huquqlarni berish

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

DB server uchun Session Manager ni oching. `catalog_practice_app` roliga mavjud jadvallar bilan ishlash huquqlarini bering. Avval SQL ni ko‘ring, keyingi buyruq bilan uni qo‘llang.

![Odatiy DB roliga jadval huquqlarini berish. Huquq berish SQLini DB terminalida ko‘rsatish. Shu SQLni psql orqali PostgreSQLga qo‘llash.](../../assets/uz/p4-step-6.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ish katalogini /var/lib/jdu-web/lesson-resources-r1/app ga o‘zgartirish.
cd /var/lib/jdu-web/lesson-resources-r1/app
# 2. practice profilidagi DB va rol nomlari bilan huquq berish SQLini ko‘rsatish.
python3 -B profile_sql.py --profile practice 03_runtime_grants.sql
# 3. Hosil bo‘lgan SQLni pipe orqali psql ga uzatib, mashq DB siga qo‘llash.
python3 -B profile_sql.py --profile practice 03_runtime_grants.sql | sudo -u postgres \
  psql -X -v ON_ERROR_STOP=1 -d jdu_catalog_practice
```

**Kutilgan natija va ma’nosi:**

`COMMIT` chiqadi. `catalog_item` jadvalida o‘qish, qo‘shish, o‘zgartirish va o‘chirish mumkin.

#### P4.7 Ilovani systemd xizmati sifatida ishga tushirish

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Web serverda CSS va boshqa fayllarni Nginx katalogiga yig‘ing. Xizmat ta’rifini `/etc/systemd/system` ga nusxalab, systemd ga yuklang. `enable --now` xizmatni hozir ishga tushiradi va OS yuklanganda avtomatik startni sozlaydi.

![Statik fayllarni yig‘ish va xizmatni ishga tushirish. Web terminalida statik fayllarni tarqatish katalogiga yig‘ish. Xizmat ta’rifini systemd ga yuklab, ilovani ishga tushirish.](../../assets/uz/p4-step-7.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Runtime config bilan CSS va static fayllarni tarqatish katalogiga yig‘ish.
sudo /opt/jdu-catalog/venv/bin/python -B /opt/jdu-catalog/app/manage_secure.py \
  --phase runtime collectstatic
# 2. Administrator huquqi bilan /opt/jdu-catalog/app/config/jdu-catalog.service mazmunini o‘qish.
cat /opt/jdu-catalog/app/config/jdu-catalog.service
# 3. Fayllarni /etc/systemd/system/jdu-catalog.service ga nusxalash.
sudo cp /opt/jdu-catalog/app/config/jdu-catalog.service \
  /etc/systemd/system/jdu-catalog.service
# 4. /etc/systemd/system/jdu-catalog.service egasi va guruhini root:root ga o‘zgartirish.
sudo chown root:root /etc/systemd/system/jdu-catalog.service
# 5. /etc/systemd/system/jdu-catalog.service huquqlarini 0644 ga o‘zgartirish.
sudo chmod 0644 /etc/systemd/system/jdu-catalog.service
# 6. Joylangan systemd unit fayllarini qayta o‘qitish.
sudo systemctl daemon-reload
# 7. jdu-catalog ni hozir yoqish va avtomatik start ni yoqish.
sudo systemctl enable --now jdu-catalog
# 8. jdu-catalog joriy ish holatini o‘qish.
systemctl is-active jdu-catalog
# 9. Gunicorn 127.0.0.1:8000 da tinglayotganini tekshirish.
sudo ss -lntp
```

**Kutilgan natija va ma’nosi:**

Xizmat `active`. Gunicorn shu Web serverdagi Nginx ulanishi uchun `127.0.0.1:8000` da tinglaydi.

**Ishlamasa:**

Xatoda journalctl -u jdu-catalog ni o‘qing. Env mazmunini log ga qo‘ymang; formatni configuration.py check bilan tekshiring.

#### P4.8 Nginx ning ochiq va boshqaruv kirishlarini sozlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Sozlamani nusxalang va `sites-enabled` ichida ramziy havola yarating. Sozlamadan so‘ng 80-port ro‘yxatni, Bastiondan 8080-port boshqaruv sahifasini ochadi. Nginx ilova so‘rovlarini Gunicorn ga yuboradi.

Nusxalangan sozlamada `/practice.txt` va `/mission.txt` uchun ikkita location ni quyidagi bloklarga almashtiring. Bu P1 va M1 kataloglarini saqlaydi. Qolgan sozlamalar o‘zgarmasin.

![Nginx ochiq va boshqaruv kirishlari. Web terminalida sozlamani yoqib yuklash. Oddiy foydalanuvchilar kirishi. Bastiondan boshqaruv kirishi.](../../assets/uz/p4-step-8.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Administrator huquqi bilan /opt/jdu-catalog/app/config/jdu-catalog.nginx.conf mazmunini o‘qish.
cat /opt/jdu-catalog/app/config/jdu-catalog.nginx.conf
# 2. Fayllarni /etc/nginx/sites-available/jdu-catalog ga nusxalash.
sudo cp /opt/jdu-catalog/app/config/jdu-catalog.nginx.conf \
  /etc/nginx/sites-available/jdu-catalog
# 3. /etc/nginx/sites-available/jdu-catalog egasi va guruhini root:root ga o‘zgartirish.
sudo chown root:root /etc/nginx/sites-available/jdu-catalog
# 4. /etc/nginx/sites-available/jdu-catalog huquqlarini 0644 ga o‘zgartirish.
sudo chmod 0644 /etc/nginx/sites-available/jdu-catalog
# 5. Default sayt linkini nusxaga ko‘chirish; mavjud nusxani ustidan yozmaslik.
sudo mv -n /etc/nginx/sites-enabled/default /etc/nginx/default-site.before-p5
# 6. App sayt sozlamasini yoqish uchun link yaratish.
sudo ln -s /etc/nginx/sites-available/jdu-catalog /etc/nginx/sites-enabled/jdu-catalog
# 7. /etc/nginx/sites-available/jdu-catalog faylini nano da tahrirlash.
sudo nano /etc/nginx/sites-available/jdu-catalog
```

**nano da yoziladigan sozlama**

```text
location = /practice.txt { root /var/www/jdu-practice; try_files $uri =404; }
location = /mission.txt { root /var/www/jdu-mission; try_files $uri =404; }
```

Sozlamani Ctrl+O, Enter bilan saqlang, Ctrl+X bilan chiqing. Terminalda keyingi buyruqlarni bajaring.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 8. Nginx config sintaksisi va fayllarini tekshirish.
sudo nginx -t
# 9. nginx ni to‘xtatmay sozlamani qayta o‘qish.
sudo systemctl reload nginx
# 10. http://127.0.0.1/practice.txt manziliga HTTP so‘rov yuborish.
curl -i http://127.0.0.1/practice.txt
```

**Kutilgan natija va ma’nosi:**

`nginx -t` muvaffaqiyatli. `/practice.txt` HTTP `200` va `JDU WEB-02 practice: HTTP response verified.` qaytaradi. Shu usulda `http://127.0.0.1/mission.txt` ni ochib M1 matnini tekshiring.

#### P4.9 Boshqaruv sahifasida bittadan ochiq va yopiq jihoz qo‘shish

**Bajarish muhiti:**

**Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)

**1. O‘z kompyuteringizdan oraliq serverga ulaning**

AWS konsolida **EC2 → Instances** bo‘limini oching. O‘z Lab muhitingizda nomi `-bastion` bilan tugaydigan instansni tanlang va tafsilotlaridan **Public IPv4 address** qiymatini nusxalang. Windows da **Windows+R** tugmalarini bosib, `mstsc /prompt` buyrug‘ini bajaring. Manzilni **Computer** maydoniga qo‘ying va **Connect** ni bosing. xrdp oynasida **Session** uchun `Xorg` ni tanlang. **username** maydoniga `labuser`, **password** maydoniga dastlabki sozlashda belgilagan RDP parolingizni kiriting. **OK** ni bosing. Yuqori chapda **Applications** menyusi bor ish stoli ochilsa, ulanish tayyor. U avvaldan ochiq bo‘lsa, keyingi qadamga o‘ting. Oynalar rasmlari [P0 mashqining 3-qadamida](p0.md) bor.

**2. Oraliq serverdagi Firefox orqali boshqaruv sahifasiga kiring**

Masofaviy ish stolining yuqori chapida **Applications → Internet → FireFox** ni tanlang. Manzil satriga `http://admin.lab.test:8080/admin/` ni yozing va Enter tugmasini bosing.

![Oraliq serverda Firefox ochiladigan joy.](../../assets/shared/firefox-launch-menu.png)

«JDU 備品管理» sahifasi ochilgach, yuqoridan **O‘zbekcha** ni tanlang. Foydalanuvchi nomiga `practice_admin` ni va P4.5 da `create_lab_admin` bilan belgilagan boshqaruv sahifasi parolini kiriting. **Kirish** ni bosing.

![Boshqaruv sahifasiga kirish oynasi. Unda foydalanuvchi nomi, parol maydonlari va kirish tugmasi ko‘rinadi.](../../assets/shared/catalog-admin-login.png)

Yapon tilidagi misol. Oyna sarlavhasidagi IP manzil har bir Lab uchun farq qiladi.

**3. Bittadan ochiq va yopiq yozuv qo‘shing**

![Kirishdan keyingi boshqaruv sahifasi. Til havolalari yuqorida, qo‘shish va o‘zgartirish tugmalari jihozlar qatorining o‘ng tomonida.](../../assets/shared/catalog-admin-items.png)

Kirganingizdan keyin **Jihozlar** qatoridagi **Qo‘shish** ni bosing. «Ochiq yozuv» bo‘limidagi har bir ramkadan qiymatni alohida nusxalab, shakldagi mos maydonga qo‘ying. **Ochiq** katagiga belgi qo‘ying, **Tavsif** maydonini bo‘sh qoldiring va **Saqlash** ni bosing. Ro‘yxatga qaytgach, yana **Qo‘shish** ni bosing va «Yopiq yozuv» qiymatlarini kiriting. **Ochiq** katagidan belgini olib tashlab, yozuvni saqlang.

![Boshqaruv sahifasidan jihoz qo‘shish. Bastiondagi Firefox orqali ikkita yozuv kiritish. Ochiq jihoz miqdorini o‘zgartirib qaytarish.](../../assets/uz/p4-step-9.png)

##### Ochiq yozuv

**Jihoz kodi**

```copy-value
P5-PUBLIC-001
```

**Jihoz nomi**

```copy-value
Practice keyboard
```

**Miqdor**

```copy-value
4
```

**Saqlash joyi**

```copy-value
Training shelf A
```

**Ochiq** · Belgi qo‘ying

##### Yopiq yozuv

**Jihoz kodi**

```copy-value
P5-PRIVATE-001
```

**Jihoz nomi**

```copy-value
Practice mouse
```

**Miqdor**

```copy-value
2
```

**Saqlash joyi**

```copy-value
Training shelf B
```

**Ochiq** · Belgini olib tashlang

**Kutilgan natija va ma’nosi:**

Saqlagach, ro‘yxatda ikkala kod ham chiqadi. Ochiq yozuvning `P5-PUBLIC-001` kodini bosing, **Miqdor** ni `5` ga o‘zgartiring va **Saqlash** ni bosing. Ro‘yxatda `5` ko‘ringach, yozuvni qayta ochib, `4` ga qaytaring va saqlang. O‘chirishni sinash uchun `P4-DELETE-TEST` kodi bilan alohida sinov jihozini qo‘shing. Uni tahrirlash uchun oching, **O‘chirish** ni bosing va tasdiqlash oynasida kodni tekshirgach, o‘chirishni tasdiqlang. Ro‘yxatda sinov yozuvi qolmaganini tekshiring.

**Ishlamasa:**

Kirish sahifasi ochilmasa, oraliq serverdagi Firefox da `http://` va `:8080/admin/` qismlari yozilganini hamda P4.8 dagi Nginx sozlamasini tekshiring. Sahifa ochilib, kira olmasangiz, P4.5 da administrator yaratilganini va o‘sha qadamda belgilangan parolni tekshiring.

#### P4.10 Bitta ochiq sahifani ichki nom va ommaviy IPv4 orqali ochish

**Bajarish muhiti:**

- **Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)
- O‘z kompyuteringizdagi brauzer

**1. Bastiondagi Firefox orqali ichki to‘liq domen nomi (FQDN) bilan oching**

Bastionning masofaviy ish stolida Firefox brauzerining yangi varag‘ini oching. Manzil satriga `http://web.lab.test/` ni kiriting va Enter tugmasini bosing. Bastion ishlatadigan ichki DNS `web.lab.test` uchun Web serverning ichki IPv4 manzili `10.20.1.20` ni qaytaradi.

**2. O‘z kompyuteringizdagi brauzerda ommaviy IPv4 orqali oching**

1. O‘z kompyuteringizda AWS Console ichidan **EC2 → Instances** ni oching. Lab muhitingizda nomi **`-web`** bilan tugaydigan instansni tanlang va tafsilotlaridan **Public IPv4 address** qiymatini nusxalang.
2. O‘z kompyuteringizdagi brauzerda yangi varaq oching. Manzil satriga `http://` ni yozing, nusxalangan IPv4 manzilini qo‘ying, oxiriga `/` ni qo‘shing va Enter tugmasini bosing. O‘zbekistondagi tarmoqdan Internet orqali o‘zingiz sozlagan Web server sahifasi ochilishini tekshiring.

**O‘ylab ko‘ring**　Nega ikkinchi holatda `http://web.lab.test/` ni ochib bo‘lmaydi?

**Javob**　`web.lab.test` yozuvi mashq muhitining ichki DNS ida bor, ommaviy DNS da esa yo‘q. `.test` sinov uchun ajratilgan. Saytni Internet orqali o‘z domen nomingiz bilan ochish uchun boshqa domenni ro‘yxatdan o‘tkazib, ommaviy DNS da yozuv qo‘shasiz. Domenni ro‘yxatdan o‘tkazish va yangilash uchun odatda har yili to‘lov olinadi.

![Bitta ochiq sahifaga olib boradigan ikki yo‘l. 1. Bastion ichki DNS orqali manzilni topadi. 1. Bastion ichki IPv4 orqali ochiq sahifani ochadi. 2. O‘z kompyuteringizdan ommaviy IPv4 orqali oching.](../../assets/uz/p4-step-10.png)

**Kutilgan natija va ma’nosi:**

Ikkala yo‘l orqali ham tizimga kirmasdan bir xil jihozlar ro‘yxati ochiladi. `P5-PUBLIC-001` miqdori `4` bilan ko‘rinadi. `P5-PRIVATE-001` ro‘yxatda chiqmaydi.

**Ishlamasa:**

Ikkinchi holatda sahifa ochilmasa, `http://` va Web serverning joriy ommaviy IPv4 manzilini tekshiring. Agar HTTP 400 faqat ikkinchi holatda chiqsa, P4.4 da sozlangan IPv4 manzili joriy manzil bilan bir xil ekanini o‘qituvchi bilan tekshiring.

#### P4.11 P4 ni baholash sahifasida tekshirish

**Bajarish muhiti:**

Shaxsiy PC brauzeri: Web Portal

O‘z kompyuteringizda baholash sahifasidan **P4** ni oching va **Baholash** tugmasini bosing. `practice_admin` parolini kiriting va **Shu parol bilan baholash** tugmasini bosing.

**Kutilgan natija va ma’nosi:**

Natijani topshiriq sahifasida ko‘ring.

## P5 Vaqtinchalik sozlamalarni olib tashlash, huquqlar va ochiq kirishni cheklash

**Practice5 da bajariladigan ishlar**

DB da jadvallar yaratish uchun keng huquqlarga ega `catalog_practice_setup` rolidan foydalandingiz. Jihozlarni kundalik boshqarish uchun jadval yaratish huquqi kerak emas.

Bu rolni jadvallar egasi sifatida saqlang va **shu rol bilan DB ga kirishni taqiqlang**. Web serverdan **dastlabki sozlash uchun ishlatilgan ikkita faylni o‘chiring**.

Ilova `catalog_practice_app` roliga berilgan eng kam huquqlar bilan ishlashini tekshiring. Ochiq sayt orqali boshqaruv sahifasi va sozlama fayllarini ochib bo‘lmasligini ham tekshiring.

### Topshiriq diagrammasi

![Web va Bastion ochiq subnetda, DB yopiq subnetda joylashgan. Tashqaridan boshqaruv sahifasiga kirish rad etiladi; DB ni sozlash roli NOLOGIN qilinadi.](../../assets/uz/p5.png)

### Yechim namunasi (bajarish tartibi)

#### P5.1 Ilova DB da bajara oladigan amallarni ko‘rish

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

DB terminalida `psql` ni oching. `\du` mashq rollari atributlarini, `\dp` jadval huquqlarini ko‘rsatadi.

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. DB OS terminalida postgres sifatida psql ochish; keyingi amallar psql ichida.
sudo -u postgres psql -X -d jdu_catalog_practice
```

Bundan keyin psql ichida kiriting

```sql
-- 2. Psql ichida mashq DB role atribut va huquqlarini tekshirish.
\du catalog_practice_*
-- 3. Psql ichida public schema jadval huquqlarini o‘qish.
\dp public.*
-- 4. Psql dan chiqib ayni DB server OS terminaliga qaytish.
\q
```

**Kutilgan natija va ma’nosi:**

`\du catalog_practice_*` ro‘yxatida `catalog_practice_app` va `catalog_practice_setup` chiqadi. `catalog_practice_app` uchun `Attributes` ustuni bo‘sh bo‘ladi. `\dp public.*` natijasidagi `Name` ustunidan `catalog_item` qatorini toping. `Access privileges` ustunida `catalog_practice_app=arwd/catalog_practice_setup` chiqsa, natija to‘g‘ri. `a` - qo‘shish (INSERT), `r` - o‘qish (SELECT), `w` - o‘zgartirish (UPDATE), `d` - o‘chirish (DELETE). Ilova rolining huquq harflarida butun jadvalni bo‘shatish (TRUNCATE) uchun `D` bo‘lmasligini ham tekshiring. Ekran pastida `:` yoki `(END)` chiqsa, ro‘yxatni yopish uchun `q` tugmasini bosing, so‘ng psql ichida `\q` ni kiriting.

![Rollar ro‘yxati namunasi. catalog_practice_app va catalog_practice_setup qatorlarini toping.](../../assets/shared/p5-1-role-list.png)

Rollar ro‘yxati namunasi. catalog_practice_app va catalog_practice_setup qatorlarini toping.

![Jadval huquqlari namunasi (parcha). catalog_item qatorida ilova roli uchun arwd ko‘rsatilgan.](../../assets/shared/p5-1-table-privileges.png)

Jadval huquqlari namunasi (parcha). catalog_item qatorida ilova roli uchun arwd ko‘rsatilgan.

#### P5.2 Boshlang‘ich sozlama uchun DB roli kirishini yopish

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)

`catalog_practice_setup` DB roli dastlabki sozlashda, masalan jadval yaratishda ishlatiladi. Sozlash tugagach, ilova odatiy ishda `catalog_practice_app` bilan ulanadi. Sozlash roli jadvallar egasi bo‘lib qoladi. Bu rol bilan login qilishni `NOLOGIN` orqali yoping.

![Sozlash roli uchun yangi kirishni yoping, ilova roliga kirish huquqini qoldiring.](../../assets/uz/p5-step-2.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ish katalogini /var/lib/jdu-web/lesson-resources-r1/app ga o‘zgartirish.
cd /var/lib/jdu-web/lesson-resources-r1/app
# 2. Setup role login ini o‘chirish SQL i ni ko‘rsatish; hali qo‘llamaslik.
python3 -B profile_sql.py --profile practice 04_disable_setup.sql
# 3. Setup role login ini o‘chirish SQL i ni yaratib postgres orqali kerakli DB ga qo‘llash.
python3 -B profile_sql.py --profile practice 04_disable_setup.sql | sudo -u postgres \
  psql -X -v ON_ERROR_STOP=1 -d jdu_catalog_practice
# 4. Sozlash uchun DB roli atributlarini o‘qib, login yopilganini tekshirish.
sudo -u postgres psql -X -d jdu_catalog_practice -c '\du catalog_practice_setup'
```

**Kutilgan natija va ma’nosi:**

SQL qo‘llanganda `ALTER ROLE` chiqadi. Shu DB server terminalida 4-buyruqni bajaring. `catalog_practice_setup` rolidagi `Attributes` ustunida **`Cannot login`** chiqsa, login yopilgan.

#### P5.3 Web serverdagi vaqtinchalik sozlama fayllarini olib tashlash

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Ikkita vaqtinchalik sozlama faylini o‘chiring. Ilovani to‘xtating, P4 dagi `practice` sozlamasini tanlang va ilovani ishga tushiring. `catalog` OS foydalanuvchisi ilova kodiga yoza olmasligini tekshiring.

![Web serverdagi /etc/jdu-catalog/ ichidan faqat setup.env va profiles/practice.setup.env fayllarini o‘chiring. profiles/practice.app.env sozlamalarini app.env ga qo‘llang.](../../assets/uz/p5-step-3.png)

Buyruqlar: raqamlar shu qadam ichidagi tartib

```bash
# 1. Ko‘rsatilgan fayllarning huquqlari, egasi, guruhi va nomini ko‘rsatish.
sudo ls -la /etc/jdu-catalog/setup.env /etc/jdu-catalog/profiles/practice.setup.env
# 2. Tekshirilgan ikkita vaqtinchalik setup maxfiy faylini o‘chirish.
sudo rm -- /etc/jdu-catalog/setup.env /etc/jdu-catalog/profiles/practice.setup.env
# 3. Ko‘rsatilgan fayllarning huquqlari, egasi, guruhi va nomini ko‘rsatish.
sudo ls -la /etc/jdu-catalog/app.env /etc/jdu-catalog/profiles/practice.app.env \
  /etc/jdu-web/db-practice.runtime.env
# 4. Sozlamani tanlashdan oldin jdu-catalog ni to‘xtatish.
sudo systemctl stop jdu-catalog
# 5. Saqlangan mashq sozlamasini keyingi start uchun app.env fayliga yozish.
sudo python3 -B /opt/jdu-catalog/app/configuration.py activate --profile practice
# 6. Maxfiy qiymatlarni chiqarmay, app.env formati, ulanish sozlamalari va huquqlarini tekshirish.
sudo python3 -B /opt/jdu-catalog/app/configuration.py check --phase runtime
# 7. jdu-catalog ni tanlangan sozlama bilan ishga tushirish.
sudo systemctl start jdu-catalog
# 8. jdu-catalog joriy ish holatini o‘qish.
systemctl is-active jdu-catalog
# 9. Catalog foydalanuvchisi yoza oladigan ilova fayl va kataloglarini qidirish.
sudo -u catalog find /opt/jdu-catalog/app -writable -print
```

**Kutilgan natija va ma’nosi:**

`CATALOG_PROFILE_ACTIVATED=practice` va `VALID` chiqadi. Ilova `active` holatida bo‘ladi. 1- va 3-buyruqlardagi `ls -la` natijasida har bir fayl satri `-rw-------` (`600` huquqi) bilan boshlanishini, egasi va guruhi `root root` ekanini tekshiring. Oxirgi `find` natija chiqarmaydi.

**Ishlamasa:**

Boshqa profil faol bo‘lsa, to‘xtang. O‘chirilgan fayllarni qayta o‘chirmang. To‘xtatish, profilni tanlash yoki tekshirishda xato bo‘lsa, ilovani ishga tushirishdan oldin sababini aniqlang.

#### P5.4 Ochiq 80-portda boshqaruv sahifasi va sozlama fayllari yopilganini tekshirish

**Bajarish muhiti:**

**Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)

RDP orqali ochilgan Bastion ish stolida **Applications → Internet → FireFox** ni tanlang. Firefox ochiq bo‘lsa, shu oynadan foydalaning.

![Bastiondagi Firefox orqali Web serverning 80-portida faqat ochiq ro‘yxat ochiladi.](../../assets/uz/p5-step-4.png)

![Bastiondagi Applications menyusidan Firefox ni oching.](../../assets/shared/firefox-launch-menu.png)

Bastiondagi Applications menyusidan Firefox ni oching.

Avval Firefox manzil qatoriga `http://web.lab.test/` ni kiritib, ochiq `Practice keyboard` ko‘rinishini va yopiq `Practice mouse` ko‘rinmasligini tekshiring. Keyin jadvaldagi har bir URL ni `http://` dan boshlab to‘liq kiriting va Enter tugmasini bosing.

| Kiritiladigan URL | Ekranda nimani tekshirish kerak |
| --- | --- |
| `http://web.lab.test/admin/` | `404 Not Found` chiqadi. |
| `http://web.lab.test/app.env` | Xato sahifasi chiqadi. |
| `http://web.lab.test/static/app.env` | Xato sahifasi chiqadi. |

**Kutilgan natija va ma’nosi:**

Web server uchala URL uchun xato sahifasini qaytarsa, tekshiruv muvaffaqiyatli. Firefox server topilmaganini bildirsa, avval ochiq ro‘yxat ochilishini tekshiring.

**Ishlamasa:**

Sozlama fayli mazmuni chiqsa yoki fayl yuklab olinsa, uni ulashmang va shu zahoti o‘qituvchiga xabar bering.

#### P5.5 Security Group orqali keraksiz ulanishni bloklang

**Bajarish muhiti:**

- **DB server** (jdu-web-infrastructure-student-xxxxx-**db**)
- **Web server** (jdu-web-infrastructure-student-xxxxx-**web**)

Ikkala serverning Security Group (SG) sozlamalarini EC2 oynasida o‘zgartirasiz. Session Manager orqali buyruqlarni **faqat DB serverda** bajarasiz.

Administrator Web serverdagi boshqaruv sahifasini (TCP 8080) Bastion serverdagi Firefox orqali ochadi. DB server Web serverdan kelgan jihozlarni qidirish va qo‘shish so‘rovlariga javob beradi. DB serverdan boshqaruv sahifasiga ulanish kerak emas.

Shuning uchun **DB serverdan Web serverning 8080 portiga ulanishga** ruxsat beruvchi ikkita Security Group (SG) qoidasini o‘chiring. Chiqish va kirish qoidalarining ikkalasida ham tavsif `JDU-P5-exercise` deb yozilgan.

![DB dan Web ga TCP 8080 ni yoping. Bastiondan Web ga TCP 8080 va Web dan DB ga TCP 5432 ni saqlang.](../../assets/uz/p5-step-5.png)

##### 1. EC2 oynasida DB serverning chiqish qoidasini tekshiring

**Amallar**

**EC2 → Instances** da nomi `-db` bilan tugaydigan qatorni toping. **Instance ID** ni bosing va **Security** varag‘ini oching.

![DB instansi sahifasi. Pastda Security varag‘i ajratilgan.](../../assets/shared/p5-db-instance.jpg)

Pastga siljiting va **Security details** bo‘limidan **Security groups** maydonini toping.

![Security varag‘i. Pastki chapdagi Security groups maydoni keyingi rasmda kattalashtirilgan.](../../assets/shared/p5-db-security.jpg)

**Kattalashtirilgan ko‘rinish · Security groups** Qavs ichidagi nomida **DbSg** bor havolani bosing. SG sozlamalari ochiladi. `BootstrapSg` ni o‘zgartirmang.

![Security groups maydoni kattalashtirilgan. DbSg havolasini tanlang.](../../assets/shared/p5-db-security-groups.png)

**DbSg sozlamalari** **Details** ostida **Inbound rules** kirish qoidalarini, **Outbound rules** chiqish qoidalarini ko‘rsatadi. **Outbound rules** ni bosing.

![DbSg sahifasining umumiy ko‘rinishi. Kirish va chiqish varaqlari Details ostida.](../../assets/shared/p5-db-sg.jpg)

**Kattalashtirilgan ko‘rinish · Outbound rules**

![Chiqish qoidalari kattalashtirilgan. 8080 va JDU-P5-exercise bir qatorda.](../../assets/shared/p5-db-outbound-rules.jpg)

**Kutilgan natija va ma’nosi**

**Description** ustunida `JDU-P5-exercise`, **Port range** ustunida `8080`, **Destination** ustunida esa nomida `WebSg` bo‘lgan guruh ko‘rinadi. Guruh nomi qisqartirilgan bo‘lsa, **Description** va port raqamiga qarang. Uni 5-qadamgacha saqlang.

##### 2. Qoidani o‘chirishdan oldin DB server terminalida javobni tekshiring

**Amallar**

SG ulanishga ruxsat berib turganda, DB serverdan yuborilgan so‘rov Web serverdagi Nginx ga yetib borishini tekshiring.

**EC2 → Instances** da DB serverni (`-db`) tanlang va **Connect → Session Manager → Connect** ni bosing. Ochilgan terminalda quyidagi buyruqni bajaring. Terminalni 4-qadam uchun ochiq qoldiring.

```bash
curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/
```

**Kutilgan natija va ma’nosi**

Birinchi qatorda **`HTTP/1.1 403 Forbidden`** chiqsa, qoida o‘chirilishidan oldingi tekshiruv muvaffaqiyatli o‘tdi. SG ulanishga ruxsat bergani uchun so‘rov Web serverning 8080 portiga yetib boradi. Nginx boshqaruv sahifasiga faqat Bastion serverdan (`10.20.1.10`) kirishga ruxsat beradi. So‘rov DB serverdan kelgani uchun **Nginx kirishni rad etdi va 403 javobini qaytardi**.

##### 3. EC2 oynasida Web serverning kirish qoidasini o‘chiring

**Amallar**

![WebSg da DB serverdan TCP 8080 orqali kirish ruxsatini o‘chiring. DbSg da chiqishga hali ruxsat bor.](../../assets/uz/p5-step-5-sg-3.png)

**EC2 → Instances** ga qayting. **Name** ustunida nomi `-web` bilan tugaydigan qatorni toping va shu qatordagi **Instance ID** ni bosing.

![Web server nomining oxiri va instansiya ID raqami](../../assets/shared/p5-web-list.jpg)

Pastga aylantirib, **Security** varag‘ini oching. **Security groups** bo‘limida nomida **WebSg** bo‘lgan havolani bosing.

![Security varag‘i va WebSg havolasi](../../assets/shared/p5-web-groups.jpg)

**Inbound rules** varag‘ida jadvalni o‘ngga suring. TCP `8080` qoidalari orasidan **Source** ustunida `DbSg` ID raqami, **Description** ustunida `JDU-P5-exercise` yozilgan qatorni toping. **Edit inbound rules** ni bosing.

![DB serverdan kirish qoidasi va Edit inbound rules tugmasi](../../assets/shared/p5-web-source.jpg)

Tahrirlash oynasida **Description** maydonida `JDU-P5-exercise` yozilgan qoidani toping. Faqat shu qoida uchun **Delete** ni, so‘ng sahifa pastidagi **Save rules** ni bosing.

![JDU-P5-exercise qoidasi uchun port, manba, tavsif va Delete tugmasi](../../assets/shared/p5-web-delete.jpg)

**Kutilgan natija va ma’nosi**

Sahifaning yuqorisida o‘zgarishlar saqlangani haqida yashil xabar chiqadi. `WebSg` guruhining **Inbound rules** varag‘idan `JDU-P5-exercise` qatori yo‘qoladi. Xuddi shu TCP 8080 portiga Bastion serverdan (`BastionSg`) ulanishga ruxsat beruvchi qoida qoladi.

![Saqlangan WebSg qoidalari. TCP 8080 uchun faqat Bastion serverdan kirish qoidasi qoldi.](../../assets/shared/p5-web-result.jpg)

##### 4. Qoida o‘chirilgach, DB server terminalida natijalarni solishtiring

**Amallar**

![DB serverdan curl orqali ulanish DbSg dan o‘tadi. WebSg uni bloklaydi va Nginx ga yetmasdan kutish vaqti tugaydi.](../../assets/uz/p5-step-5-sg-4.png)

2-qadamda ochgan DB serverning Session Manager terminaliga qayting va o‘sha buyruqni yana bajaring.

```bash
curl -I --connect-timeout 3 http://10.20.1.20:8080/admin/
```

**Kutilgan natija va ma’nosi**

Taxminan 3 soniyadan keyin **`curl: (28)`** chiqadi. Ulanishni kutish vaqti tugaydi. Endi Web serverning SG si ulanishni tarmoq darajasida to‘xtatadi. So‘rov Nginx ga yetib bormaydi, shu sababli 2-qadamdagi 403 javobi ham kelmaydi.

##### 5. EC2 oynasida DB serverning chiqish qoidasini o‘chiring

**Amallar**

![DbSg da Web serverga TCP 8080 orqali chiqish ruxsatini ham o‘chiring. Yangi ulanish DB server tomonida bloklanadi.](../../assets/uz/p5-step-5-sg-5-outbound.png)

EC2 oynasiga qayting va 1-qadamdagi kabi DB serverning **DbSg** guruhini oching. **Outbound rules** varag‘ida **Edit outbound rules** ni bosing.

![DbSg chiqish qoidalari. WebSg uchun 8080-port va tahrirlash tugmasi.](../../assets/shared/p5-egress-rules.jpg)

**Description** maydonida `JDU-P5-exercise` yozilgan qoidani toping. **Destination** maydonida `WebSg` ID raqami, **Port range** maydonida `8080` ko‘rsatilganini tekshiring. Shu qoida uchun **Delete** ni bosing.

![WebSg ga chiqish qoidasi va shu qoida uchun Delete tugmasi.](../../assets/shared/p5-egress-delete.jpg)

Sahifa pastidagi **Save rules** ni bosing.

![O‘zgarishlarni saqlash uchun Save rules tugmasi.](../../assets/shared/p5-egress-save.jpg)

**Kutilgan natija va ma’nosi**

`DbSg` guruhining **Outbound rules** varag‘idan ham `JDU-P5-exercise` qatori yo‘qoladi. Endi DB serverdagi chiqish va Web serverdagi kirish uchun keraksiz ruxsatlar olib tashlandi.

![Saqlash tugagani haqidagi xabar. DbSg chiqish qoidalari ro‘yxatida JDU-P5-exercise endi yo‘q.](../../assets/shared/p5-egress-result.jpg)

**Ishlamasa**

Mashqni birinchi marta bajarayotganda kerakli qator topilmasa yoki 2-qadamda kutish vaqti tugasa, boshqa qoidalarni o‘chirmang va o‘qituvchiga xabar bering. 4-qadamda hali ham 403 qaytsa, bir necha soniya kutib qayta tekshiring va 3-qadamdagi o‘zgarishlar saqlanganini tekshiring. Ikkala qoidani avval o‘chirgan bo‘lsangiz, 4-qadamda kutish vaqti tugashini tekshirish kifoya.

#### P5.6 Parol saqlangan faylga kirish huquqlarini tekshiring

**Bajarish muhiti:**

**Web server** (jdu-web-infrastructure-student-xxxxx-**web**)dagi Session Manager terminali

![Web serverda app.env faylini faqat egasi root o‘qishi va o‘zgartirishi mumkin. Ilovani ishga tushiruvchi catalog foydalanuvchisi /opt/jdu-catalog/app ichiga yoza olmaydi.](../../assets/uz/p5-step-6.png)

P5.3 da ko‘rgan `app.env` sozlamalar fayliga kirish huquqlarini yana tekshiring. Web server terminalida quyidagi ikkita buyruqni bajaring.

```bash
sudo ls -la /etc/jdu-catalog/app.env
sudo -u catalog find /opt/jdu-catalog/app -writable -print
```

Birinchi buyruq natijasi `-rw-------` bilan boshlansa va fayl egasi hamda guruhi `root root` bo‘lsa, faylni faqat egasi `root` o‘qishi va o‘zgartirishi mumkin. Ikkinchi buyruq hech narsa chiqarmasa, ilova ishga tushadigan `catalog` foydalanuvchisi ilova katalogidagi hech bir fayl yoki katalogga yoza olmaydi.

#### P5.7 PostgreSQL ulanish qoidalari va rollarning huquqlarini tekshiring

**Bajarish muhiti:**

**DB server** (jdu-web-infrastructure-student-xxxxx-**db**)dagi Session Manager terminali

Ulanish qoidalari P3.3 da sozlangan DB serverdagi `pg_hba.conf` faylida tahrirlanadi. DB server Session Manager terminalida quyidagi buyruqni bajaring. `#` bilan boshlanmagan qatorda `jdu_catalog_practice` DB si, `catalog_practice_app` roli, Web serverning `10.20.1.20/32` IP manzili va `scram-sha-256` usuli borligini tekshiring. Ulanishdan keyingi SQL huquqlari P4.6 da DB serverdagi `psql` orqali berilgan. `arwd` ni P5.1 natijasidan, sozlash rolining `Cannot login` holatini P5.2 natijasidan tekshiring.

```bash
sudo grep -n catalog_practice_app /etc/postgresql/16/main/pg_hba.conf
```

#### P5.8 SG o‘zgargach, bastiondan boshqaruv sahifasiga kirishni tekshiring

**Bajarish muhiti:**

**Bastion server** (jdu-web-infrastructure-student-xxxxx-**bastion**)dagi Firefox (RDP orqali)

![SG o‘zgargach ham bastiondan Web serverning 8080-porti orqali boshqaruv sahifasida ochiq va yopiq jihozlarni ko‘rish mumkin.](../../assets/uz/p5-step-8.png)

P5.5 da saqlab qolgan bastion ulanishini tekshiring. Bastiondagi Firefox da `http://admin.lab.test:8080/admin/` sahifasini oching va P4.5 da yaratgan `practice_admin` hisobingiz bilan kiring. Jihozlar ro‘yxatini oching.

Ro‘yxatda ochiq `Practice keyboard`, yopiq `Practice mouse` va qo‘shish tugmasi ko‘rinadi. Jihoz kodini bosib, tahrirlash sahifasida o‘chirish tugmasini toping. Tugmani bosmasdan ro‘yxatga qayting.

#### P5.9 Baholash sahifasida kirish cheklovlarini tekshirish

**Bajarish muhiti:**

Shaxsiy PC brauzeri: Web Portal

Baholash sahifasida P5 ni ochib, **Baholash** tugmasini bosing. `practice_admin` parolini kiriting va **Shu parol bilan baholash** tugmasini bosing. Tekshiruv muvaffaqiyatli kirish va tizimga kirmasdan jihozni qo‘shish yoki o‘zgartirish rad etilishini solishtiradi.

**Kutilgan natija va ma’nosi:**

P5 ning 16 mezoni natijalari ko‘rinadi. P5.5 dagi vaqtinchalik qoidalar qolsa, yakuniy ball tasdiqlanmaydi.

## Davom ettirish va natijalar

Keyingi safar o‘z Lab va ayni besh serverni ishga tushirib, running/SSM Online va joriy public IP ni tekshiring. Web Portal ga maktab Google orqali kirib, M0 tayyorligidan boshlang. Yaratish, kalit va ro‘yxatni har safar takrorlamang. Muddat tugasa o‘qituvchidan yangilashni so‘rang.

Natijalar avtomatik saqlanadi. Ishlov paytida natijani yangilang; baholarni saqlangan baholar bo‘limidan ko‘ring. Nechta band bajarilganini va nimalarni tuzatish kerakligini ko‘ring. UNKNOWN o‘lchab bo‘lmagan holat, muvaffaqiyat yoki tasdiqlangan nol emas. Tekshirilmagan M ning tasdiqlangan ballari saqlanadi. Oxirgi baholanadigan natija olinadi; turli urinish PASS lari qo‘shilmaydi, maksimum avtomatik tanlanmaydi.

Parol/token/cookie/maxfiy kalit/env ni hisobot yoki chat ga yubormang.

## Ma’lumot manbalari

- [Nginx Beginner’s Guide](https://nginx.org/en/docs/beginners_guide.html)
- [BIND 9: configurations and zones](https://bind9.readthedocs.io/en/v9.18.39/chapter3.html)
- [PostgreSQL 16: pg_hba.conf](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html)
- [EC2 instance states](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
