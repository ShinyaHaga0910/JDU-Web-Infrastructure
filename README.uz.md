# JDU Web Infrastructure

[日本語](README.md) · [Русский](README.ru.md) · **O‘zbekcha**

**Baholash portali manzili.** O‘qituvchi o‘z Learner Lab’ining CloudShell terminalida (`us-east-1`) `portal-url --lang uz` buyrug‘i orqali manzilni oladi va uni kurs LMS’ida ulashadi. Talabalar LMS’dagi havolani ochadi. [Nusxalash uchun buyruq](README.md#採点ページのurlを確認する)

JDUning veb-infratuzilmani yaratish bo‘yicha o‘quv materiallari. Bu semestrda ular `Introduction-CyberSecurity` fanining ikkinchi yarmida ishlatiladi. Kelajakda bu materiallardan alohida kurs uchun ham foydalanish mumkin.

Talabalar AWS VPC ichidagi EC2 instanslarida DNS, veb-server va ma’lumotlar bazasini sozlaydi. Ular o‘qituvchi taqdim etgan ilovani veb-server va ma’lumotlar bazasiga ulaydi. Amaliyotda tarmoq yo‘nalishlari, xizmatlarga kirish, portlar, loglar, ma’lumotlarni saqlash va tiklash tekshiriladi. Kursda ilovani dasturlash talab qilinmaydi.

## AWS o‘quv muhitini yaratish

### Har bir rol uchun bir martalik sinov tartibi

AWS Academy’da o‘zingizga tegishli Learner Lab’ni ishga tushiring va quyidagi buyruqlarni Shimoliy Virjiniya (`us-east-1`) regionidagi CloudShell’ga joylang. Avval English, Japanese, Русский yoki O‘zbekcha tilini tanlang. Kiritish ko‘rsatmalari, jarayon holati, yakuniy natijalar va xatolar tanlangan tilda ko‘rsatiladi.

[O‘qituvchi uchun portal sozlamalari (Google Cloud va baholash manzili, yaponcha)](development/web_portal_poc/CLASSROOM-PORTAL.md)

#### O‘qituvchi uchun buyruq

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" teacher
```

Yangi muhit uchun GitHub’dagi joriy versiya ishlatiladi. Talaba sozlashni davom ettirganda, kerakli fayllar sozlash boshlangan versiyadan olinadi.

**O‘qituvchi** buyruqlarni o‘z Learner Lab muhitida `teacher` bilan bajaradi. Besh bosqich infratuzilma, baholash portali, Google kirishi va o‘qituvchi ruxsatini sozlaydi. Til, Toshkent vaqti bo‘yicha semestrning oxirgi kuni va maktab Google manzilini (`@jdu.uz`) kiriting. Google sozlamalari hali saqlanmagan bo‘lsa, ayni ishga tushirishdagi ko‘rsatmalarga amal qilib Google Cloud ga redirect URI ni qo‘shing, client ID va client secret ni kiriting. Secret kiritish yashirin; sozlamalar o‘qituvchi AWS ida saqlanib, keyin qayta ishlatiladi. Alohida `portal-prepare` yoki `portal-enable` bajarish shart emas. Portal yoqilgach URL va umumiy kod ko‘rsatiladi. Jarayon uzilsa, ayni CloudShell da shu buyruqni qayta bajaring. Kodni faqat kurs qatnashchilariga yuboring.

#### Talaba uchun buyruq

Quyidagi buyruqlarni o‘zingizning talaba Learner Lab muhitingizdagi CloudShell’ga (`us-east-1`) o‘zgartirmasdan joylang.

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" student
```

Tilni tanlang, o‘qituvchi bergan umumiy ro‘yxatdan o‘tish kodini nusxalab kiriting va keyin oraliq serverning ish stolini ochish uchun ishlatiladigan 4–128 belgidan iborat parolni o‘zingiz tanlang. Kiritilgan ro‘yxatdan o‘tish kodi ekranda ko‘rinadi. Tasdiqlash uchun bir xil parolni ikki marta kiriting. Har ikki safar ham har bir belgi `*` ko‘rinishida chiqadi. Parolni unutmang. Parolni unutsangiz, serverga ulana olmaysiz va amaliyotni davom ettira olmaysiz. Skript alohida Lab ID va baholash tokenini yaratadi. CloudFormation beshta EC2 instansini yaratadi. Skript serverlarni sozlash fayllarini joylab, ichki SSH aloqasini tekshirgach, oraliq serverdan o‘qituvchining baholash API’siga sinov natijasini yuboradi.

Skript rasmiy manbalardan bir vaqtda sakkiztagacha paketni yuklab, ularni GitHub’da belgilangan versiyalar va SHA-256 qiymatlari bilan solishtiradi. CloudShell fayllarni bir nechta arxivga yig‘adi va AWS Systems Manager orqali ichki paket tarqatish serveriga bir vaqtda beshtagacha arxivni yuboradi. Server arxivlarni ochib, har bir faylni qayta tekshiradi. Yuklangan fayllar va uzatilgan arxivlar soni har 30 soniyada ko‘rsatiladi. Serverlarni sozlash fayllari uchun S3 bucket yaratish va Class ID kiritish shart emas.

Aloqa uzilsa, talaba buyrug‘ini o‘sha CloudShell muhitida qayta ishga tushiring. Skript uy katalogidagi fayllarning SHA-256 qiymatini tekshiradi va mos kelgan fayllardan qayta foydalanadi. Baholash tizimiga sinov natijasi muvaffaqiyatli yuborilgach, skript bu vaqtinchalik nusxalarni o‘chiradi.

Ichki paket repozitoriysi tayyor bo‘lgach, skript beshta serverni bir vaqtda sozlaydi va tekshiradi. Ichki SSH uchun to‘rtta serverning kalitlari parallel olinadi, keyin oraliq server kaliti ularga parallel qo‘shiladi. Serverlarni sozlash fayllari Veb va ma’lumotlar bazasi serverlariga bir vaqtda joylanadi.

O‘qituvchining yangi steki `jdu-web-infrastructure-teacher`, talabaniki esa `jdu-web-infrastructure-student-<Lab ID>` deb nomlanadi.

Yangi tartib Learner Lab’da boshidan oxirigacha hali tekshirilmagan. Google orqali kirish va baholash ayni `teacher` ishga tushirishida sozlanadi.

#### Talaba tomonidan baholash tizimiga ulanishni tekshirish

**Talaba Learner Lab** muhitini ishga tushiring va AWS CloudShell’da (`us-east-1`) quyidagi buyruqni bajaring. Lab ID’ni kiritish shart emas. Bitta AWS hisobida bir nechta Lab bo‘lsa, ro‘yxatdan keraklisini raqam orqali tanlang.

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" student-check --lang uz
```

- `STUDENT_CHECK=ready` · Baholash uchun Lambda funksiyasi javob berdi. Muhit tekshiruvlari, jumladan beshta serverning SSM’ga ulanishi muvaffaqiyatli o‘tdi.
- `STUDENT_CHECK=unavailable` · Lambda funksiyasi javob berdi. Learner Lab va barcha beshta server ishga tushirilganini tekshiring.
- `STUDENT_CHECK=no_checker` · Baholash uchun Lambda funksiyasi topilmadi. O‘quv muhiti yaratilgan talaba AWS hisobini ochganingizni tekshiring.

Buyruq ulanish holatini o‘qiydi. Universitet Google hisobi va Lab bog‘langanini portalga kirganda tekshirish mumkin. Buyruq baholash sahifasiga havola chiqarishi uchun o‘qituvchi bergan portal manzilini ko‘rsating.

```bash
bash "$setup" student-check --lang uz --portal-url 'O‘qituvchi bergan portal manzili'
```

Havolani oching va universitet Google hisobingiz bilan kiring. Lab hali bog‘lanmagan bo‘lsa, **Birinchi ro‘yxatdan o‘tish** sahifasi ochiladi. Sahifadagi buyruqni talaba CloudShell’ida bajaring va `jdu-link1.` bilan boshlanuvchi kodni shu sahifadagi maydonga kiriting. O‘qituvchi bergan umumiy kod AWS o‘quv muhitini dastlabki sozlashda ishlatiladi.

Lab bog‘langan bo‘lsa, topshiriqlar ro‘yxati ochiladi. **Talabaning amaliy mashg‘ulotlar muhiti versiyasi** bo‘limida o‘rnatilgan versiya ko‘rinsa, o‘qituvchi portali talaba muhitidan javob olgan bo‘ladi.

#### RDP parolini unutganingizda

Yangi tartibda yaratilgan oraliq server ishlayotganiga ishonch hosil qiling. Quyidagi buyruqlarni talaba muhitini sozlagan CloudShell’ga (`us-east-1`) joylang.

```bash
setup=$(mktemp)
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&
  bash "$setup" reset-rdp
```

Tilni tanlang. Bir nechta Lab topilsa, keraklisini tanlang. 4–128 belgidan iborat yangi parolni ikki marta kiriting. Har bir belgi `*` ko‘rinishida chiqadi. Eski parol va umumiy ro‘yxatdan o‘tish kodini kiritish shart emas. Sozlash tugagach, `labuser` foydalanuvchisi sifatida yangi parol bilan ulaning.

## S3 orqali tarqatishning avvalgi tartibi

### O‘qituvchi uchun

AWS Academy’da kerakli guruhning **o‘qituvchi uchun Learner Lab** muhitini ishga tushiring. Quyidagi buyruqlarni Shimoliy Virjiniya (`us-east-1`) regionidagi CloudShell’da bajaring.

```bash
url='https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/8b080f940957fe3898e65d5a31978f581aa86dd0/development/01_roles/cyber_security/tools/web_lab_teacher/install_teacher.py'
script=$(mktemp) &&
  curl -fsS "$url" -o "$script" &&
  printf '%s  %s\n' 'f943d815e52f38442e292ffd5f74a15b4327c00618a2b8afa3a0d97ee384a2a6' "$script" |
    sha256sum -c - &&
  python3 -B "$script"
```

Skript AWS hisobini joriy CloudShell seansidan aniqlaydi va CloudFormation orqali o‘qituvchi uchun VPC, EC2 instansi, doimiy IPv4 manzili, topshiriqlarni tekshirish API’si, DynamoDB jadvali va yopiq S3 saqlash joyini yaratadi. Class ID yoki AWS hisob raqamini kiritish shart emas. Skript muhit yaratilgach, API bilan HTTPS aloqasini va saqlash joylarining sozlamalarini tekshiradi. Resurslarni yaratmasdan dastlabki tekshiruvni bajarish uchun oxirgi qatorga `--plan` qo‘shing.

Talabalarni amaliyotga taklif qilishdan oldin o‘quv materiallarini yuklang, yangi tekshirish API’siga mos imzolangan paketni tayyorlang va ta’lim muassasasining Google hisobi bilan kiriladigan topshiriqlar sahifasini sozlang. [O‘qituvchi skripti haqida batafsil (yapon tilida)](development/01_roles/cyber_security/tools/web_lab_teacher/README.md) · [Dastlabki tarqatish va ro‘yxatdan o‘tkazish (yapon tilida)](course/labs/INITIAL-WORKFLOW.md)

### Talaba uchun

O‘zingizga biriktirilgan **talaba uchun Learner Lab** muhitini ishga tushiring va o‘sha regionda CloudShell’ni oching. O‘qituvchi ko‘rsatgan umumiy paketning imzosi va amal qilish muddatini tekshiring hamda shaxsingizga mo‘ljallangan shifrlangan paketni oling. So‘ng dastlabki sozlash yo‘riqnomasiga amal qilib, CloudFormation orqali beshta EC2 instansini yarating va muhitni topshiriqlarni tekshirish tizimida ro‘yxatdan o‘tkazing. [Dastlabki sozlash (yapon tilida)](course/labs/INITIAL-WORKFLOW.md) · [Umumiy tayyorgarlik P0](course/labs/docs/uz/p0.md)

## O‘rganishni boshlash

- [Kursning maqsadi va kerakli bilimlar](course/learning-outcomes.md)
- [O‘rganish ketma-ketligi va kutiladigan natijalar](course/roadmap.md)
- [Darslikni o‘qish ketma-ketligi va kerakli bilimlar](course/textbook-plan.md)
- [13 bob va ularning bo‘limlari rejasi](course/textbook-outline.md)
- [Darslik va boblarning topshiriqlarga mosligi (13 bob)](course/textbook/README.md)
- [WEB-00 Yakuniy arxitektura](modules/WEB-00-overview/README.md)
- [WEB-02 HTTP va Nginx](modules/WEB-02-http/README.md)

Avvalgi 8-bob olib tashlangan va darslik boblari 1 dan 13 gacha ketma-ket raqamlangan. Mashqlar P0–P5, mustaqil topshiriqlar M0–M5 tartibida berilgan. Bir mavzudagi mashq va topshiriq raqami bir xil. P0–P5 va M0–M5 vazifalarining barchasi baholanadi. P uchun 60 ball, M uchun 63 ball: jami 123 ball.

## P mashqlari va M mustaqil topshiriqlari

2026-yil 13-noyabrda [mashqlar va mustaqil topshiriqlar](course/labs/README.md) P3/M3 chiqarilgan holda alohida sahifalarga joylandi. Yapon, rus va o‘zbek tillarida misollar bilan 44 qadam va 59 ballik baholash mezonlari mavjud. Materiallarning ZIP arxiviga A4 formatdagi PDF va internetsiz ko‘rish uchun HTML ham kiritilgan.

r1.1 tahririda avvalgi 49 qadamdagi buyruq va sozlamalarning izohlari, har bir P mashqining ishlash tamoyillari, o‘zini tekshirish savollari, tarmoq yo‘nalishlari va buyruq natijalarini o‘qish misollari qo‘shilgan. M topshiriqlarida ishni va tekshirish usullarini mustaqil rejalash bo‘yicha ko‘rsatmalar berilgan.

r3 imzolangan paketi O‘zbekiston vaqti (UZT) bilan 2027-yil 31-yanvar oxirigacha amal qiladi. 3-noyabr kuni CloudFormation orqali beshta yangi instans yaratish, dastlabki ro‘yxatdan o‘tkazish, materiallarni joylashtirish, Google va AWS hisoblarini bog‘lash, SSM orqali P1/M1 sozlamalarini bajarish, brauzerda tekshirish, baholarni saqlash va o‘qituvchiga ko‘rsatish sinovdan o‘tkazildi. [Birinchi ishga tushirish tartibi va buyruqlar](course/labs/INITIAL-WORKFLOW.md). **Talabalar hali barcha 44 qadamni sinov tariqasida bosib o‘tmagan. Ona tili sohiblarining tahriri va o‘qituvchining ko‘zdan kechirishi ham bajarilmagan.** Bajarilgan tekshiruvlar doirasi [tekshiruv hisobotida](course/labs/VALIDATION.md) ko‘rsatilgan. Butun kurs uchun `CLASS_READY` qiymati `false` holatida.

## Materiallarni tayyorlovchilar uchun

- [Muhit yaratish, tarqatish, topshiriqlarni tekshirish va o‘qituvchi tizimining kodi](development/README.md)
- [Talabaning beshta instansi uchun CloudFormation](development/templates/web-lab-student.template.json) / [O‘qituvchining tekshirish API’si uchun CloudFormation](development/templates/web-teacher-d11.template.json)
- [Material tayyorlash qoidalari](COURSE_POLICY.md)
- [Sun’iy intellekt yordamchisi uchun ko‘rsatmalar](AGENTS.md)
- [Materiallarni yig‘ish va tekshirish tartibi](BUILD.md)

O‘qituvchiga mo‘ljallangan javoblar, talabalar haqidagi ma’lumotlar va autentifikatsiya ma’lumotlari repozitoriydan tashqarida saqlanadi. Tashqi materiallardan foydalanilganda manba va tekshirish sanasi ko‘rsatiladi.
