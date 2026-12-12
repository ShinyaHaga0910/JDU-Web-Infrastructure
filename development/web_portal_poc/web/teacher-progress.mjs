import { LambdaClient, InvokeCommand } from '@aws-sdk/client-lambda';
import { displayTask, CHECK_MAXIMA, taskScore, tasks } from './checks.mjs';
import { compareClassroomVersions, isClassroomVersion } from './classroom-release.mjs';

const escape=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const labId=v=>typeof v==='string' && /^[a-z0-9][a-z0-9-]{2,31}$/.test(v);
const schoolEmail=v=>typeof v==='string' && /^[^@\s]{1,64}@jdu\.uz$/i.test(v);
const versions={
  ja:{column:'Labの版',latest:'最新',latestUnknown:'最新版を確認できません',unlinked:'未連携',unknown:'確認不可',outdated:'更新が必要',current:'最新版'},
  ru:{column:'Версия Lab',latest:'актуальная',latestUnknown:'актуальная версия неизвестна',unlinked:'Не привязана',unknown:'Недоступна',outdated:'Требуется обновление',current:'Актуальная версия'},
  uz:{column:'Lab versiyasi',latest:'so‘nggi',latestUnknown:'so‘nggi versiya noma’lum',unlinked:'Bog‘lanmagan',unknown:'Tekshirilmadi',outdated:'Yangilash kerak',current:'So‘nggi versiya'},
};
export const teacherText={
  ja:{title:'学生の進捗一覧',student:'学内メール・Lab ID',total:'合計点',unknown:'未確認の課題',latest:'最終提出',none:'記録なし',ok:'なし',emailPending:'連携待ち',unavailable:'取得できません',denied:'教師用の閲覧許可がありません。',error:'進捗を取得できません。教師Labの状態を確認してください。',empty:'担当の学生Labはまだありません。',logout:'ログアウト'},
  ru:{title:'Прогресс студентов',student:'Почта и ID Lab',total:'Сумма баллов',unknown:'Непроверенные задания',latest:'Последняя отправка',none:'Нет записи',ok:'Нет',emailPending:'Ожидает привязки',unavailable:'Недоступно',denied:'Нет разрешения преподавателя на просмотр.',error:'Не удалось получить прогресс. Проверьте Lab преподавателя.',empty:'Назначенных студенческих Lab пока нет.',logout:'Выйти'},
  uz:{title:'Talabalar natijalari',student:'E-pochta va Lab ID',total:'Jami ball',unknown:'Tekshirilmagan vazifalar',latest:'Oxirgi yuborish',none:'Yozuv yo‘q',ok:'Yo‘q',emailPending:'Bog‘lash kutilmoqda',unavailable:'Olib bo‘lmadi',denied:'O‘qituvchi sifatida ko‘rish ruxsati yo‘q.',error:'Natijalarni olib bo‘lmadi. O‘qituvchi Lab holatini tekshiring.',empty:'Hozircha biriktirilgan talaba Lablari yo‘q.',logout:'Chiqish'},
};
export function validTeacherEvent(v) {
  if(!v || typeof v.subject!=='string' || !/^[0-9]{1,128}$/.test(v.subject) || typeof v.email!=='string' || !/^[^@\s]{1,64}@jdu\.uz$/i.test(v.email))return false;
  const fields=['subject','email','operation'];
  if(v.operation==='teacher_list')fields.push('context','after');
  else if(v.operation==='teacher_detail'){
    fields.push('lab_id');
    if(Object.hasOwn(v,'task_id')){
      if(!tasks.includes(v.task_id))return false;
      fields.push('task_id');
    }
  }
  else if(v.operation!=='teacher_access')return false;
  return Object.keys(v).sort().join(',')===fields.sort().join(',') &&
    (v.operation!=='teacher_list' || (['course','verification'].includes(v.context) && (v.after==='' || labId(v.after)))) &&
    (v.operation!=='teacher_detail' || labId(v.lab_id));
}
export function createTeacherClient(env=process.env,client=new LambdaClient({region:'us-east-1'})) {
  const arn=env.GRADE_READER_FUNCTION_ARN,account=env.PORTAL_AWS_ACCOUNT_ID;
  if(!/^[0-9]{12}$/.test(account||'') || !new RegExp(`^arn:aws:lambda:us-east-1:${account}:function:[A-Za-z0-9_-]+$`).test(arn||''))throw Error('Invalid teacher reader');
  return async (event,deadline)=>{
    if(!validTeacherEvent(event))throw Error('Invalid teacher request');
    const timeout=AbortSignal.timeout(18000);
    const abortSignal=deadline?AbortSignal.any([deadline,timeout]):timeout;
    const result=await client.send(new InvokeCommand({FunctionName:arn,InvocationType:'RequestResponse',Payload:Buffer.from(JSON.stringify(event))}),{abortSignal});
    if(result.FunctionError || result.StatusCode!==200 || !result.Payload || result.Payload.length>65536)throw Error('Teacher progress unavailable');
    const value=JSON.parse(Buffer.from(result.Payload).toString('utf8'));
    if(!['ok','unauthorized','unavailable'].includes(value?.status))throw Error('Teacher progress unavailable');
    return value;
  };
}
export function hasTeacherScope(value) {
  return value?.classroom===true || (typeof value?.class_id==='string' && /^[0-9]{1,12}$/.test(value.class_id));
}
export function checkedTeacher(value,{detail=false,context,after='' }={}) {
  if(!hasTeacherScope(value))throw Error('Invalid class');
  const rows=detail?[value.student]:value.students;
  if(!Array.isArray(rows) || rows.length>10 || (!detail && value.context!==context))throw Error('Invalid progress');
  let cursor=after;
  for(const row of rows) {
    if(!row || !labId(row.lab_id) || !['course','verification'].includes(row.context) || (!detail && (row.context!==context || row.lab_id<=cursor)) || !['ok','unavailable'].includes(row.status)
        || (row.student_email!==undefined && !schoolEmail(row.student_email))
        || (row.version!==undefined && (!['ok','unlinked','unavailable'].includes(row.version?.status)
          || (row.version.status==='ok' && !isClassroomVersion(row.version.installed)))))throw Error('Invalid student progress');
    cursor=row.lab_id;
  }
  if(!detail && (value.next_after!==null && (!rows.length || value.next_after!==rows.at(-1).lab_id)))throw Error('Invalid next page');
  return value;
}
export async function loadTeacherProgress(getTeacher,identity) {
  // The Web Function has a 45-second limit. Reserve time to render the page.
  const deadline=AbortSignal.timeout(35000);
  const students=[];
  let after='',scope;
  do {
    deadline.throwIfAborted();
    const result=await getTeacher({...identity,operation:'teacher_list',context:'course',after},deadline);
    if(result?.status==='unauthorized')return null;
    if(result?.status!=='ok')throw Error('Teacher progress unavailable');
    const page=checkedTeacher(result.teacher,{context:'course',after});
    const pageScope=page.classroom===true ? true : page.class_id;
    if(scope!==undefined && pageScope!==scope)throw Error('Teacher scope changed');
    scope=pageScope;
    for(const row of page.students) {
      if(row.status==='ok' && row.grade?.lab_id!==row.lab_id)throw Error('Wrong grade');
      students.push(row);
    }
    after=page.next_after;
  } while(after!==null);
  return students;
}

export function teacherLogoutHtml(lang) {
  return `<div class="page-toolbar"><form action="/auth/logout" method="post"><button type="submit">${teacherText[lang].logout}</button></form></div>`;
}

function versionCell(value,latest,t) {
  if(value?.status!=='ok')return `<td>${value?.status==='unlinked'?t.unlinked:t.unknown}</td>`;
  const number=escape(value.installed);
  if(!isClassroomVersion(latest))return `<td>${number}</td>`;
  const comparison=compareClassroomVersions(value.installed,latest);
  if(comparison>0)return `<td>${number}</td>`;
  const [style,label]=comparison<0?['teacher-version-outdated',t.outdated]:['teacher-version-current',t.current];
  return `<td class="${style}">${number}<span class="teacher-visually-hidden"> · ${label}</span></td>`;
}

export function teacherListHtml(lang,students,{validateGrade,maxima,latest}) {
  maxima={...CHECK_MAXIMA,...maxima};
  const t=teacherText[lang],missions=Object.keys(maxima);
  const v=versions[lang];
  const versionHeading=`${v.column} (${isClassroomVersion(latest)?v.latest+' '+latest:v.latestUnknown})`;
  const stamp=v=>typeof v==='string' && v.length<=40 && Number.isFinite(Date.parse(v))?new Date(v).toISOString().slice(0,16).replace('T',' ')+' UTC':t.none;
  const rows=students.map(row=>{
    const label=row.status==='ok'?row.student_email||t.emailPending:t.unavailable;
    const name=`<th scope="row">${escape(label)}<small class="teacher-lab-id">${escape(row.lab_id)}</small></th>`;
    if(row.status!=='ok')return `<tr>${name}${versionCell(row.version,latest,v)}<td colspan="${missions.length+3}">${escape(t.unavailable)}</td></tr>`;
    const grade=validateGrade(row.grade);
    const cells=missions.map(m=>{
      const saved=taskScore(grade,m);
      if(!saved)return `<td class="teacher-no-record" title="${escape(t.none)}">—</td>`;
      const className=saved.raw_earned===maxima[m]?'score-full':'score-partial';
      return `<td class="${className}">${saved.raw_earned} / ${maxima[m]}</td>`;
    }).join('');
    const dates=[...Object.values(grade.current||{}),...Object.values(grade.selected)].map(r=>r?.received_at).filter(v=>typeof v==='string' && Number.isFinite(Date.parse(v)));
    const submitted=dates.sort((a,b)=>Date.parse(a)-Date.parse(b)).at(-1);
    return `<tr>${name}${versionCell(row.version,latest,v)}<td class="teacher-total">${grade.raw_earned} / ${grade.raw_maximum}</td>${cells}<td>${escape(grade.current_unresolved.length?grade.current_unresolved.map(displayTask).join(', '):t.ok)}</td><td>${escape(stamp(submitted))}</td></tr>`;
  }).join('');
  const table=rows?`<div class="table-wrap teacher-table" tabindex="0" role="region" aria-labelledby="teacher-title"><table><thead><tr><th scope="col">${escape(t.student)}</th><th scope="col">${escape(versionHeading)}</th><th scope="col">${escape(t.total)}</th>${missions.map(m=>`<th scope="col">${displayTask(m)}</th>`).join('')}<th scope="col">${escape(t.unknown)}</th><th scope="col">${escape(t.latest)}</th></tr></thead><tbody>${rows}</tbody></table></div>`:`<p>${escape(t.empty)}</p>`;
  return teacherLogoutHtml(lang)+table;
}
