# 3-bob. Server'ga ulanish va ish joyini aniqlash

<!-- jdu:top:start -->
[日本語](../ja/03-connecting-and-working.md) · **O‘zbekcha** · [Русский](../ru/03-connecting-and-working.md)
<!-- jdu:top:end -->

## Bu bobda nimalarni o‘rganamiz

Maktab jihozlari tizimida Web sahifa sozlamalari Web server'da, ma’lumot saqlash sozlamalari DB server'da bajariladi. Ikkalasi AWS'da, siz ularga o‘z PC'ingizdan ulanasiz.

Boshqa kompyuter desktop'ini ochish yoki unga command yuborish mumkin. Bir ekranda ko‘rinsa ham, usulga qarab boshqariladigan kompyuter o‘zgaradi. Qayerdan, qaysi server'ga ulanib, qaysi amalni bajarishni ajratamiz.

- Foydalanuvchi PC'si, CloudShell, Bastion host va boshqa server'lar nimasi bilan farqlanadi?
- RDP, SSH va SSM nima uchun ishlatiladi?
- PC va Bastion host browser'larining traffic source'i qanday farq qiladi?
- Server sozlamalari va application boshqaruv sahifasidagi amallar nimasi bilan farqlanadi?

## 3.1 Mahalliy PC va boshqariladigan server'ni ajratish

Stoldagi PC, ekran, klaviatura va sichqonchani tasavvur qiling. Qo‘lingiz bilan ishlatadigan, bu kursda Windows ishlaydigan kompyuterni **foydalanuvchi PC'si** deymiz. Bastion host, Web, DNS va DB server'lari AWS'dagi alohida kompyuterlardir.

PC'da «Remote Desktop Connection» dasturini ochib, Bastion host'ga RDP bilan ulansangiz, Windows oynasi ichida Bastion host'ning Ubuntu desktop'i ko‘rinadi. Shu oyna masofadagi kompyuterni o‘z PC'ingizdan boshqarish uchun xizmat qiladi.

Oyna ichida browser ikonkasini ikki marta bosganingizda, siz PC sichqonchasini ishlatasiz, ammo bosish RDP orqali Bastion host'ga yetadi. U browser'ni ishga tushirib tasvirni PC'ga yuboradi. Ekran amallaringiz bilan birga yangilanadi. [Remote desktop asoslari](https://learn.microsoft.com/en-us/windows-server/remote/remote-desktop-services/remotepc/understanding-security-warnings)

Bastion host desktop'ida terminal oching va Web server'ga SSH orqali ulaning. Command Bastion host'dan Web server'ga yuboriladi va u yerda bajariladi. Natija Bastion host terminal'ida chiqadi, terminal tasviri esa RDP orqali PC'ga yetadi.

![PC ekranidagi RDP oyna ichida browser va SSH terminal bor. O‘ngda ishni bajaruvchi AWS Bastion host va Web server tasvirlangan.](../../assets/figures/ch03-fig01-nested-screen-uz.svg)

**3-1-rasm. PC, RDP oyna va SSH terminal.** Tashqi ramka PC ekranidir. Ichki yashil ramka Bastion host desktop'i, uning ichidagi terminal Web server'ga SSH orqali ulangan. Oynalar ichma-ich; ikki server esa AWS'da alohida.

Kursdagi ish muhitlarini ajratib olaylik.

| Muhit | Tavsifi | Asosiy vazifa |
| --- | --- | --- |
| Foydalanuvchi PC'si | Mahalliy kompyuter | Web ko‘rish, AWS Console va RDP boshlash |
| CloudShell | Browser'dan ochiladigan AWS muhiti | AWS command'lari, tanlangan EC2'ga SSM boshlash |
| Bastion host | Boshqaruv desktop'li EC2 | Ichki Web, application boshqaruvi, ichki SSH |
| Web, DNS, DB va package repository server'lari | Service ishlaydigan EC2 instance'lari | Mos software'ni o‘rnatish, sozlash va ishga tushirish |

**AWS Console** AWS resurslarini boshqaruvchi Web interfeys. EC2 ro‘yxatidan tanlash PC browser'idan AWS'da bajariladigan amal. CloudShell yoki server terminal'ida command kiritish esa shu muhitdagi dasturga ta’sir qiladi.

## 3.2 Bastion host desktop'ini RDP orqali ochish

**RDP** (Remote Desktop Protocol) masofadagi desktop'ni ekrandan boshqarish protocol'i. PC Bastion host'ning public IP'siga TCP 3389 orqali boshqaruv ma’lumotini yuboradi. Internet aloqasi AWS Internet Gateway (IGW) orqali o‘tadi.

Windows'da «Remote Desktop Connection»ni ochib, Bastion host'ning joriy public IP'sini kiriting. RDP foydalanuvchisi `labuser`. Dastlabki sozlashda berilgan shaxsiy password'ni ishlating. Bu Windows login account'idan alohida.

RDP oynasida web browser ikonkasini bosib jihozlar ro‘yxatini ochsangiz, browser Bastion host Ubuntu'sida ishga tushadi. Bastion host Web server'dan sahifani so‘raydi va browser'da ko‘rsatadi. PC'ingizda esa shu desktop va browser tasvirini ko‘rasiz.

«Terminal» ikonkasi dastlab Bastion host command oynasini ochadi. Unda Bastion host sozlamalari ko‘rinadi. Web server sozlamalarini tekshirish uchun terminal'dan Web server'ga SSH ulanishini oching. Bu keyingi qadam 3.3-bo‘limda tushuntiriladi.

![Microsoft misolida Windows RDP oynasi ichida Linux Xfce desktop'i va ikonkalari.](../../assets/figures/ch03-fig02-rdp-desktop-example-uz.svg)

**3-2-rasm. Windows'dan Linux'ga RDP ulanishi misoli.** Tashqi title bar Windows RDP oynasiniki, ichida Linux desktop'i. Lab'da ham Xfce ishlatiladi, lekin fon, ikonka va ulanish address'i farq qiladi. Manba: Microsoft Learn «[Use xrdp with Linux](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/use-remote-desktop)», © Microsoft, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rasm o‘zgartirilmagan.

## 3.3 Bastion host'dan SSH orqali server'ni boshqarish

Web service yoki DB sozlamalari uchun tegishli server'ga ulaning. Bastion host yo‘lida RDP desktop ichida terminal oching va undan maqsad server'ga SSH boshlang.

**SSH** (Secure Shell) boshqa kompyuterga xavfsiz ulanib, command bilan boshqarishga xizmat qiladi. Bastion host'dan server private IP'siga TCP 22 orqali ulanamiz. Web server manzili `10.20.1.20` va port'i 22.

![PC AWS IGW orqali Bastion host'ga RDP bilan ulanadi. Bastion terminal'i Web server private IP'siga SSH ulanishini boshlaydi.](../../assets/figures/ch03-fig03-rdp-ssh-uz.svg)

**3-3-rasm. PC'dan Bastion host orqali Web server'ni boshqarish.** RDP Bastion host desktop'ini ochadi. Terminal'da SSH boshlangandan keyin command'lar Web server'da bajariladi. Yashil strelkalar boshqaruv aloqasini bildiradi.

SSH faqat u ochilgan terminal muhitini o‘zgartiradi. Bastion host desktop'i o‘z joyida qoladi. Terminal'da Web sozlamalarini tekshirib, Bastion host'ning boshqa oynadagi browser'ida Web sahifani ochish mumkin.

Command Web server'da, browser Bastion host'da ishlaydi. Bir desktop'dagi ikki oynaga turli kompyuterlar xizmat qiladi. [OpenSSH remote ulanishi](https://man.openbsd.org/ssh)

## 3.4 CloudShell'dan SSM orqali server'ni boshqarish

### CloudShell — AWS tomondagi ish muhiti

**AWS CloudShell** AWS Console'dan ochilib, browser'da command ishlatish imkonini beradi. U Windows PC va sozlanadigan Ubuntu server'laridan alohida muhit.

Asosan CloudShell'dan **AWS Systems Manager Session Manager** orqali EC2'ga ulanamiz. U tanlangan server'ga ulanish beradi. Darslikda buni **SSM ulanishi** deymiz. Ulangach command'lar server OS'ida bajariladi. [AWS CloudShell](https://docs.aws.amazon.com/cloudshell/latest/userguide/welcome.html)

### EC2 panelida instance ID'ni tekshirish

AWS har EC2'ga `i-` bilan boshlanadigan **instance ID** beradi. SSM orqali boshqariladigan server shu ID bilan tanlanadi.

AWS Management Console'da Lab yaratilgan Region'ni tanlang (kursda `us-east-1`, Shimoliy Virjiniya). **EC2 → Instances** bo‘limini oching. «Instance state» ustunida «Running» bo‘lgan server'lar ishlayapti.

«Name» ustunidan server'ni toping, o‘sha qatordagi «Instance ID» ustunidan ID'ni `i-` bilan birga to‘liq nusxalang. Web server nomi `-web` bilan tugaydi. ID link'i ochilsa, tafsilotlarda ham shu qiymat ko‘rsatiladi.

![EC2 ro‘yxatida «Instances» va «Instance ID» ustuni to‘q sariq ramkada, beshta server Running holatida.](../../assets/figures/ch03-fig04-ec2-instance-id-highlighted-uz.svg)

**3-4-rasm. EC2 instance ro‘yxati.** Lab ekrani misoli. Chap ramkada ochiladigan «Instances», jadvaldagi ramkada ID ustuni. O‘z Lab muhitingizdagi ID'ni ishlating. [AWS tekshirish yo‘riqnomasi](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/tutorial-launch-my-first-ec2-instance.html)

### Nusxalangan instance ID bilan ulanish

CloudShell'ni Lab Region'ida oching. EC2 panelidan olingan ID'ni quyidagi command'da `--target` dan keyin qo‘ying.

**Bajarish joyi: shaxsiy CloudShell. ID'ni o‘z Web server'ingiz instance ID'siga almashtiring.**

```bash
aws ssm start-session --target i-YOUR-WEB-INSTANCE-ID
```

`aws` AWS CLI dasturi, `ssm start-session` ulanishni boshlaydi, `--target` manzilni tanlaydi. Ulanishdan oldin CloudShell'da, keyin tanlangan Web server OS'ida ishlaysiz.

![PC browser'ida CloudShell ochiladi va Session Manager orqali Web server OS'iga ulanish boshlanadi.](../../assets/figures/ch03-fig05-ssm-uz.svg)

**3-5-rasm. CloudShell'dan SSM ulanishida amal joyi.** CloudShell'da Web instance ID tanlanadi, keyingi command'lar Web server'da bajariladi. Doira — CloudShell muhiti, to‘rtburchak — sozlanadigan EC2. Strelka yonidagi Session Manager ulanish funksiyasidir.

SSM AWS boshqaruv vositasi va EC2'dagi SSM Agent orqali ulanadi. CloudShell'dan EC2 SSH port'i 22'ga bevosita ulanish shart emas. Bastion, DNS, DB va repository server'lari ham o‘z ID'lari bilan tanlanadi. [AWS Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html), [Session boshlash](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html)

### Sozlash uchun asosan SSM ishlatiladi

SSM'dan keyin OS foydalanuvchisi `ssm-user` va sudo mavjud. Bastion host RDP foydalanuvchisi `labuser` da sudo yo‘q. Ichki SSH'da masofadagi OS foydalanuvchisi `ubuntu` ishlatiladi.

Practice'da software o‘rnatish va tizimni sozlash asosan SSM orqali `ssm-user` nomidan bajariladi. Bastion host desktop'i ichki Web sahifalari va application boshqaruvi uchun ishlatiladi.

## 3.5 Traffic source'i browser ishga tushirilgan joyga bog‘liq

### PC browser'ida public sahifani ochish

Jihoz ro‘yxati uchun PC browser'i public IP'ga HTTP bilan ulanadi. Request internetdan IGW orqali Web server TCP 80'ga yetadi. Shu yo‘l oddiy foydalanuvchi uchun.

### Bastion host browser'idan ichki kirishni ochish

RDP desktop ichidagi browser'dan murojaat qilinganda source Bastion host bo‘ladi. U VPC ichidan Web server private IP'si `10.20.1.20` ga ulanadi. Ichki DNS sozlangach shu IP'ga mos nom ham ishlatiladi.

Keyin quriladigan application boshqaruvi uchun Bastion host browser'ida `http://admin.lab.test:8080/admin/` ni oching. Ichki DNS nomni private IP'ga hal qiladi, browser 8080-port'ga ulanadi.

![PC browser'i IGW orqali public IP va port 80'ga, Bastion host browser'i private IP va port 8080'ga ulanadi.](../../assets/figures/ch03-fig06-browsers-uz.svg)

**3-6-rasm. Browser joyi va ulanish nuqtasi.** Ko‘k — PC'dan oddiy ko‘rish, yashil — Bastion host'dan application boshqaruvi. RDP bilan boshqarsangiz ham browser'ning HTTP source'i Bastion host.

PC browser'i va RDP oynasidagi browser alohida kompyuterlarda ishlaydi. Bir odam ishlatsa ham network source'i turlicha. Web server'ning 8080-port'i faqat Bastion host'dan ulanishga ruxsat beradi.

### Application va server boshqaruvi

Jihoz qo‘shish yoki soni va joyini o‘zgartirish uchun Bastion host browser'ida application boshqaruviga login qiling. Server software sozlamalari uchun Web server OS'iga SSH yoki SSM orqali ulaning.

RDP faqat Bastion host desktop'ini ochadi. Jihozlarni boshqarish uchun browser'da application'ga alohida login kerak. Application ma’lumotlari va OS sozlamalari turli amallardir.

## 3.6 Sozlash va tekshirish joylari

Service u ishlaydigan server'da sozlanadi. Sahifa software'i Web server'ga, ichki nomlar software'i DNS server'ga, ma’lumot software'i DB server'ga o‘rnatiladi. CloudShell faqat ulanishni boshlash uchun ishlatiladi.

Tekshirish joyi traffic'ga bog‘liq. Public sahifa uchun PC browser'i, ichki boshqaruv uchun Bastion host browser'i ishlatiladi.

| Vazifa | Ish joyi | Ulanish va amallar |
| --- | --- | --- |
| Web server uzatish sozlamasi | Web server OS'i | CloudShell'dan SSM yoki Bastion host'dan ichki SSH |
| Ichki DNS sozlash | DNS server OS'i | DNS server'ga boshqaruv ulanishi |
| DB sozlash | DB server OS'i | DB server'ga boshqaruv ulanishi |
| Public Web'ni tekshirish | PC browser'i | Public IP va HTTP 80 orqali |
| Ichki DNS nomi bilan Web ochish | Bastion host browser'i | DNS sozlangach, nomga mos private IP va port 80 |
| Jihoz qo‘shish yoki tahrirlash | Bastion host browser'i | HTTP 8080 orqali boshqaruv sahifasi |

Maqsadga qarab sozlash va sinash joylarini ajrating. Command misolini oldidagi bajarish joyi bilan birga o‘qing. Linux command'lari, foydalanuvchi, fayl huquqlari va terminal'dan chiqish [OS va Linux materiallarida](https://github.com/ShinyaHaga0910/OS-Linux-Control) tushuntirilgan.

4-bobda PC browser'i sahifa so‘raganda nimalarni yuborishi va qabul qilishini ko‘ramiz.

## Bob yakunidagi savollar

### 1-savol

PC'dan RDP orqali Bastion host'ni ochib, uning browser'idan Web server'ga ulanasiz. HTTP request'ni qaysi kompyuter yuboradi?

### 2-savol

Bastion host desktop terminal'idan Web server'ga SSH ochildi. Shu terminal'dagi sozlash command'lari qayerda bajariladi?

### 3-savol

CloudShell'dan DB server'ga SSM ulanishida public IP, private IP yoki instance ID ko‘rsatiladimi?

### 4-savol

Jihoz sonini va Web server software sozlamasini o‘zgartirishda qaysi alohida ulanish va interfeys ishlatiladi?

## Bob savollariga javoblar

### 1-savol

Bastion host. Browser u yerda ishlaydi va request'ni Web server'ga yuboradi. Mahalliy PC RDP orqali tasvirni ko‘rsatadi va kiritish amallarini uzatadi.

### 2-savol

Web server'da. SSH terminal command'ni masofadagi Web server'ga yuboradi. Bastion host browser'i va boshqa oynalar o‘z kompyuterida qoladi.

### 3-savol

O‘z DB server'ingiz instance ID'si. CloudShell'da SSM boshlanadi, keyin command'lar DB server OS'ida bajariladi.

### 4-savol

Jihoz soni uchun Bastion host browser'idan Web 8080 boshqaruv sahifasiga kirib application'ga login qiling. Software sozlamalari uchun SSM yoki Bastion host'dan SSH orqali Web server OS'iga ulaning.

<!-- jdu:bottom:start -->
## Oldingi va keyingi materiallar

← [Oldingi sahifa（C2）](02-network-paths.md) · **C3** · [Keyingi sahifa（P0）](../../../labs/docs/uz/p0.md) →

## Mundarijaga qaytish

[Mundarijaga qaytish](README.md)
<!-- jdu:bottom:end -->

## Manbalar

Tekshiruv: 2026-10-30. RDP mexanizmi, port va ekran misoli 2026-11-03 kuni qo‘shimcha tekshirilgan. Manzil va OS foydalanuvchilari Lab sozlamalariga mos.

- [AWS CloudShell](https://docs.aws.amazon.com/cloudshell/latest/userguide/welcome.html)
- [AWS Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)
- [AWS — session boshlash](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html)
- [Microsoft — remote desktop asoslari](https://learn.microsoft.com/en-us/windows-server/remote/remote-desktop-services/remotepc/understanding-security-warnings)
- [Microsoft — RDP va Xfce ekrani](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/use-remote-desktop)
- [RDP rasmi manbasi va litsenziyasi](../../assets/third-party/rdp-desktop-example.md)
- [OpenSSH ssh(1)](https://man.openbsd.org/ssh)
- [Practice va umumiy tayyorgarlik](../../../labs/docs/uz/practice.md)
- [OS va Linux materiallari](https://github.com/ShinyaHaga0910/OS-Linux-Control)
- [2-bob](02-network-paths.md)
