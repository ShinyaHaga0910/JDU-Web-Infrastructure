import { compareClassroomVersions, isClassroomVersion } from './classroom-release.mjs';

const words={
  ja:{
    title:'学生の演習環境のバージョン', installed:'現在', latest:'配布中の最新版', current:'最新版です',
    unknown:'現在のバージョンを確認できません。', offline:'学生用のLearner Labを開始し、AWSのアイコンが緑色になったら再確認してください。',
    latestUnknown:'配布中の最新版を確認できません。', retry:'バージョンを再確認', open:'更新方法を確認する',
    prompt:'採点前に演習環境を更新してください', step1:'学生用のLearner Labを開始し、AWSコンソールで米国東部（バージニア北部）を選びます。',
    step2:'画面上部のCloudShellを開き、下のコマンドをすべて貼り付けてEnterを押します。',
    step3:'複数のLabが表示されたら、この授業のLabを選びます。', done:'が表示されたら、「バージョンを再確認」を押してください。',
    copy:'コマンドをコピー', copied:'コピーしました', manual:'選択したコマンドを Ctrl+C または ⌘C でコピーしてください。',
    notes:'更新内容と注意点', sg:'P5.5・M5を完了した人は、更新後に演習用のSGルールを再確認してください。'
  },
  ru:{
    title:'Версия учебной среды студента', installed:'Установлена', latest:'Актуальная версия', current:'Установлена актуальная версия',
    unknown:'Не удалось определить версию учебной среды.', offline:'Запустите свой Learner Lab. Когда индикатор AWS станет зелёным, проверьте версию ещё раз.',
    latestUnknown:'Не удалось проверить актуальную версию.', retry:'Проверить версию ещё раз', open:'Как обновить учебную среду',
    prompt:'Обновите учебную среду перед проверкой задания', step1:'Запустите свой Learner Lab. В студенческой консоли AWS выберите регион «США Восток (Сев. Вирджиния)».',
    step2:'В верхней части консоли откройте CloudShell, вставьте все команды ниже и нажмите Enter.',
    step3:'Если появится несколько Lab, выберите Lab этого курса.', done:'Когда появится этот текст, нажмите «Проверить версию ещё раз».',
    copy:'Скопировать команды', copied:'Скопировано', manual:'Скопируйте выделенные команды с помощью Ctrl+C или ⌘C.',
    notes:'Что изменится после обновления', sg:'Если вы уже выполнили P5.5 или M5, после обновления ещё раз проверьте учебные правила групп безопасности.'
  },
  uz:{
    title:'Talabaning amaliy mashg‘ulotlar muhiti versiyasi', installed:'O‘rnatilgan', latest:'So‘nggi versiya', current:'So‘nggi versiya o‘rnatilgan',
    unknown:'Amaliy mashg‘ulotlar muhiti versiyasini aniqlab bo‘lmadi.', offline:'Talaba hisobida Learner Lab’ni ishga tushiring. AWS indikatori yashil bo‘lgach, versiyani qayta tekshiring.',
    latestUnknown:'So‘nggi versiyani tekshirib bo‘lmadi.', retry:'Versiyani qayta tekshirish', open:'Amaliy mashg‘ulotlar muhitini qanday yangilash mumkin?',
    prompt:'Topshiriqni tekshirishdan oldin amaliy mashg‘ulotlar muhitini yangilang', step1:'Learner Lab’ni ishga tushiring. Talaba hisobidagi AWS konsolida US East (N. Virginia) regionini tanlang.',
    step2:'Konsolning yuqori qismida CloudShell’ni oching. Quyidagi buyruqlarning barchasini joylashtiring va Enter tugmasini bosing.',
    step3:'Bir nechta Lab chiqsa, shu kursga tegishli Lab’ni tanlang.', done:'Shu yozuv chiqqach, «Versiyani qayta tekshirish» tugmasini bosing.',
    copy:'Buyruqlarni nusxalash', copied:'Nusxalandi', manual:'Belgilangan buyruqlarni Ctrl+C yoki ⌘C orqali nusxalang.',
    notes:'Yangilanish haqida', sg:'P5.5 yoki M5 ni bajargan bo‘lsangiz, yangilashdan keyin mashq uchun qo‘shilgan Security Group qoidalarini qayta tekshiring.'
  }
};

export const copyScript=`
const button=document.getElementById('copy-update');
const command=document.getElementById('update-code');
if(button && command) {
  const label=button.querySelector('span');
  const initial=label.textContent;
  const feedback=document.getElementById('copy-help');
  let timer;
  button.hidden=false;
  button.addEventListener('click',async()=>{
    clearTimeout(timer);
    feedback.hidden=true;
    try {
      await navigator.clipboard.writeText(command.textContent);
      label.textContent=button.dataset.copied;
      timer=setTimeout(()=>{label.textContent=initial;},2500);
    } catch {
      label.textContent=initial;
      const range=document.createRange();
      range.selectNodeContents(command);
      const selection=window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      feedback.hidden=false;
    }
  });
}`;

function instructions(lang,t,latest) {
  // Only the fixed installer and an allowlisted language go into the shell.
  const command=`setup=$(mktemp) &amp;&amp;
curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &amp;&amp;
bash "$setup" student-update &amp;&amp;
bash "$setup" student-check --lang ${lang}`;
  const docs='https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/development/STUDENT-UPDATE.md'+({ja:'',ru:'#русский',uz:'#ozbekcha'})[lang];
  return `<ol class="update-steps">
    <li>${t.step1} <strong>us-east-1</strong></li>
    <li>${t.step2}
      <div class="update-terminal">
        <div><strong><span aria-hidden="true">&gt;_</span> AWS CloudShell</strong>
          <button type="button" id="copy-update" hidden data-copied="${t.copied}">
            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V4a1 1 0 0 0-1-1H4a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h1"/></svg>
            <span aria-live="polite">${t.copy}</span></button></div>
        <pre tabindex="0"><code id="update-code">${command}</code></pre>
        <p id="copy-help" role="status" hidden>${t.manual}</p>
      </div></li>
    <li>${t.step3} <code>Complete: ${latest}</code> ${t.done}</li>
  </ol><p class="update-notes">${latest==='v1.2.6'?t.sg+' ':''}<a href="${docs}" target="_blank" rel="noopener noreferrer">${t.notes} ↗</a></p>
  <script src="/copy-update.js" defer></script>`;
}

export function versionHtml(lang,result) {
  const t=words[lang];
  const installed=result?.status==='ok' && isClassroomVersion(result.installed)?result.installed:null;
  const latest=isClassroomVersion(result?.latest)?result.latest:null;
  const diff=installed && latest?compareClassroomVersions(installed,latest):null;
  const old=diff!==null && diff<0;
  const retry=`<a class="version-retry" href="/checks?lang=${lang}">${t.retry}</a>`;
  const title=old?t.prompt:diff===0?t.current:!installed?t.unknown:!latest?t.latestUnknown:t.title;
  const heading=`<h2 id="lab-state">${title}</h2>`;
  const info=`<div class="version-numbers">${installed?`<span>${t.installed} <strong>${installed}</strong></span>`:''}
    ${old?'<span aria-hidden="true">→</span>':''}
    ${latest && diff!==0?`<span>${t.latest} <strong>${latest}</strong></span>`:''}</div>`;
  if(diff===0)return `<section class="lab-version lab-current" aria-label="${t.title}"><span aria-hidden="true">✓</span>
    <h2>${t.title} <strong>${installed}</strong></h2><p>${t.current}</p></section>`;
  const guide=latest && (!installed || old)?instructions(lang,t,latest):'';
  return `<section class="lab-version ${old?'lab-outdated':'lab-unknown'}" aria-labelledby="lab-state">
    <div class="version-heading">${heading}${info}</div>
    ${!installed?`<p>${t.offline}</p>`:''}
    ${!installed && !latest?`<p>${t.latestUnknown}</p>`:''}
    ${old?guide:guide?`<details><summary>${t.open}</summary>${guide}</details>`:''}
    ${retry}</section>`;
}

export const updateStyles=`
.lab-version{border-radius:14px;padding:1.3rem 1.55rem;box-shadow:0 3px 12px #17345408}
.version-heading,.version-numbers,.lab-current,.update-terminal>div{display:flex;align-items:center;flex-wrap:wrap;gap:.5rem 1rem}
.version-heading,.update-terminal>div{justify-content:space-between}
.lab-version h2,.lab-version p{margin:0}.lab-version h2{font-size:1.16rem;line-height:1.45}
.version-numbers{font-size:.93rem;color:#435670}.version-numbers strong{color:#173454;font-variant-numeric:tabular-nums}
.lab-outdated{border-top:4px solid #d48a13}.lab-outdated .version-numbers span:last-child strong{color:#056356}
.lab-current{background:#edf9f4;border-color:#b6dfd1;color:#105c49;gap:.5rem .75rem;padding:1rem 1.4rem}
.lab-current h2{font-size:1rem;font-weight:500}.lab-current strong{margin-left:.35rem}
.lab-current>span{font-weight:800;font-size:1.25rem}.lab-current p{margin-inline-start:auto;font-weight:650}
.lab-unknown>p{margin-top:.5rem;color:#455771}
.lab-version details{margin-top:.9rem}.lab-version summary{color:#07578b;font-weight:650;cursor:pointer}
.lab-version summary:focus-visible{outline:3px solid #d34800}
.update-steps{padding:0;list-style:none;counter-reset:step;margin:1rem 0;border-top:1px solid #dee6ed}
.update-steps li{counter-increment:step;position:relative;padding-inline-start:2.4rem;margin-top:1.1rem}
.update-steps li:before{content:counter(step);position:absolute;left:0;top:0;display:grid;place-items:center;width:1.65rem;height:1.65rem;border-radius:50%;font-weight:700;font-size:.9rem;background:#e2f0f5;color:#095779}
.update-steps li>code{color:#065e4d;font-weight:700;white-space:nowrap}
.update-terminal{background:#10263e;color:#f6faff;border-radius:.7rem;margin:.8rem 0;overflow:hidden}
.update-terminal>div{padding:.62rem 1rem;background:#1d3b58;font-size:.93rem}
.update-terminal strong span{margin-right:.45rem;font-family:monospace;color:#78e4cf}
.update-terminal button:not([hidden]){display:inline-flex;align-items:center;gap:.45rem;min-height:42px;color:#062e31;background:#83e8d3;border:none;font-weight:700;padding:.45rem .85rem;border-radius:.45rem}
.update-terminal button:hover{background:#baf5e6}
.update-terminal pre{padding:1rem 1.15rem;margin:0;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65;font-size:.9rem;user-select:all}
.update-terminal code{font:inherit}.update-terminal p{padding:.25rem 1rem 1rem;color:#ffe4ac}
.lab-version .update-notes{font-size:.9rem;color:#465d73;margin-inline-start:2.4rem}
.version-retry{display:inline-block;margin-top:1rem;padding:.55rem .95rem;border-radius:.45rem;border:1px solid #a8bdcc;color:#174668;text-decoration:none;font-weight:650}
.version-retry:hover{background:#eaf3fa}
.lab-outdated .version-retry{margin-left:2.4rem;background:#075f59;color:white;border-color:#075f59}
.lab-outdated .version-retry:hover{background:#034b46}
main:has(.lab-version) nav{align-items:center;gap:.25rem;padding-right:9rem;min-height:3rem}
main:has(.lab-version) nav a{padding:.45rem .7rem;text-decoration:none;border-radius:.45rem;font-weight:650}
main:has(.lab-version) nav a[aria-current]{background:#173454;color:white}
main:has(.lab-version){position:relative}
main:has(.lab-version) .page-toolbar{position:absolute;top:1.5rem;right:1.5rem}
main:has(.lab-version) .page-toolbar button{font-size:.95rem;line-height:1.3}
main:has(.lab-version) h1{margin:1.15rem 0;font-size:clamp(1.55rem,4vw,2rem)}
@media(max-width:40rem){
 main:has(.lab-version){padding:1rem}.lab-version{padding:1rem}
 main:has(.lab-version) .page-toolbar{top:1rem;right:1rem}
 main:has(.lab-version) nav{padding-right:7.5rem}
 .version-numbers{gap:.4rem .65rem}.lab-current p{margin:0}
 .update-terminal{margin-left:-2.4rem}.update-terminal>div{padding:.75rem}
 .update-terminal pre{font-size:.82rem;padding:.9rem}.update-terminal button:not([hidden]){justify-content:center;width:100%}
 .lab-outdated .version-retry,.lab-version .update-notes{margin-left:0}
}
`;
