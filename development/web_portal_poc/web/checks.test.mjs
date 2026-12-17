import test from 'node:test';
import assert from 'node:assert/strict';
import { createApp, checkedGrade } from './router.mjs';
import { taskActions,checkToken,verifyCheckToken,displayTask,tasks,checkHtml,taskDetailHtml,CHECK_MAXIMA,ASSESSMENT_MAXIMUM } from './checks.mjs';
import { readFileSync } from 'node:fs';
import { configFrom } from './auth.mjs';
import {generateKeyPairSync,privateDecrypt,constants} from 'node:crypto';
import {sealApplicationPassword} from './checks.mjs';
const env={PORTAL_MODE:'enabled',PORTAL_CHECKER_ENABLED:'true',PUBLIC_ORIGIN:'https://portal.example',GOOGLE_CLIENT_ID:'123-example.apps.googleusercontent.com',GOOGLE_CLIENT_SECRET:'synthetic-secret-only'};
const session='a'.repeat(64),token='valid',cookie=`__Host-jdu-session=${token}; __Host-jdu-access=${session}`;
const value={operation:'start',task_id:'M1',job_id:'11111111-1111-4111-8111-111111111111'};
const headers={cookie,origin:env.PUBLIC_ORIGIN,'content-type':'application/x-www-form-urlencoded'};
const credentials={env,verify:async t=>{if(t!==token)throw Error();return{sub:'1234567890'};},sessions:{check:async s=>s===session}};
const request=(path,options={})=>new Request(env.PUBLIC_ORIGIN+path,{headers:{cookie},...options});

test('each task has a single grading button, with functional checks for both app units',()=>{
  const config=configFrom(env);
  for(const [lang,label] of Object.entries({ja:'採点する',ru:'Оценить',uz:'Baholash'})){
    for(const task of tasks){
      const html=taskActions(lang,task,{config,session,token});
      assert.equal(html.match(/<button /g)?.length,1);
      assert.ok(html.includes('>'+label+'</button>'));
      assert.equal(html.includes('name="check_mode" value="functional"'),
        ['P4','M4','P5','M5'].includes(displayTask(task)));
    }
  }
});

test('shows the caller’s Lab version or an unknown status on the task list without starting a check',async()=>{
  const grade={raw_earned:0,raw_maximum:123,selected:{},current_unresolved:[],missing_or_unresolved:[]};
  for(const installed of ['v1.0','v1.2.1','v1.2.3',null]) {
    const lookedUp=[];
    const app=createApp({...credentials,getGrade:async()=>({status:'ok',grade}),checker:async()=>{throw Error('unexpected check');},
      getVersion:async subject=>{lookedUp.push(subject);return installed?{status:'ok',installed,latest:'v1.2.3'}:{status:'unavailable'};}});
    const html=await (await app(request('/checks?lang=ja'))).text();
    assert.deepEqual(lookedUp,['1234567890']);
    if(installed)assert.match(html,/v1\.2\.3/);else assert.match(html,/学生の演習環境のバージョンを確認できません/);
    assert.equal(html.includes('STUDENT-UPDATE.md'),installed!==null && installed!=='v1.2.3');
  }
});

test('the task list never calls the installed version current when GitHub cannot be checked',async()=>{
  const grade={raw_earned:0,raw_maximum:123,selected:{},current_unresolved:[],missing_or_unresolved:[]};
  const app=createApp({...credentials,getGrade:async()=>({status:'ok',grade}),checker:async()=>{throw Error();},
    getVersion:async()=>({status:'ok',installed:'v1.2.5',latest:null})});
  const html=await (await app(request('/checks?lang=ja'))).text();
  assert.match(html,/現在 <strong>v1\.2\.5<\/strong>/);
  assert.match(html,/配布中の最新版を確認できません/);
  assert.doesNotMatch(html,/最新版です|STUDENT-UPDATE\.md/);
});

test('DB criteria identify the exact database, role and connection instead of P/M shorthand',()=>{
  const labels=JSON.parse(readFileSync(new URL('./check-labels.json',import.meta.url),'utf8'));
  for(const lang of ['ja','ru','uz']) {
    assert.match(labels[lang].WEB05_DATABASE_OWNER_M4,/catalog_app.*USAGE/);
    assert.equal(labels[lang].WEB05_DATABASE_OWNER,labels[lang].WEB05_DATABASE_OWNER_M4);
    assert.doesNotMatch(labels[lang].WEB05_DATABASE_OWNER_P4,/USAGE/);
    assert.match(labels[lang].WEB05_WEB_SQL_P4,/10\.20\.2\.20/);
    assert.match(labels[lang].WEB05_WEB_SQL_P4,/jdu_catalog_practice/);
    assert.match(labels[lang].WEB05_WEB_SQL_P4,/catalog_practice_app/);
    assert.match(labels[lang].WEB05_WEB_SQL_M4,/db\.lab\.test/);
    assert.match(labels[lang].WEB05_WRONG_TARGET_DENIED_P4,/postgres/);
    assert.match(labels[lang].WEB05_BAD_PASSWORD_DENIED_P4,/catalog_practice_app/);
  }
});
test('legacy practice list and detail retain their old score projection',()=>{
  const grade={raw_earned:5,raw_maximum:64,selected:{P0:{raw_earned:1},M0:{raw_earned:4}},
    current:{P1:{raw_earned:3,raw_maximum:8,evaluable:false}}};
  for(const lang of ['ja','ru','uz']) {
    const list=checkHtml(lang,{grade,maxima:{P0:1,M0:4},blocked:true});
    assert.match(list,/task_id=P1[\s\S]*?3 \/ 8/);
    assert.match(taskDetailHtml(lang,'P1',grade),/<strong>3 \/ 8<\/strong>/);
  }
  assert.equal(grade.raw_earned,5);
  assert.deepEqual(Object.keys(grade.selected),['P0','M0']);
  grade.current.P1.raw_earned='<script>';
  assert.doesNotMatch(checkHtml('ja',{grade,blocked:true}),/<script>/);
});

test('all P/M count toward 123 points and the completed P0/M0/P1/M1 total is 21',async()=>{
  assert.equal(ASSESSMENT_MAXIMUM,123);
  const selected={P0:{raw_earned:1},M0:{raw_earned:4},P1:{raw_earned:8},M1:{raw_earned:8}};
  const grade={raw_earned:21,raw_maximum:123,selected,current:selected,current_unresolved:[],missing_or_unresolved:['P2','M2']};
  assert.equal(checkedGrade(grade),grade);
  for(const lang of ['ja','ru','uz']) {
    const app=createApp({...credentials,env,getGrade:async()=>({status:'ok',grade}),checker:async()=>{throw Error('GET cannot grade');}});
    const response=await app(request(`/checks?lang=${lang}`));
    const html=await response.text();
    assert.equal(response.status,200);
    assert.match(html,/<strong>21<\/strong>\s*<span>\/ 123<\/span>/);
    assert.match(html,/task_id=P1[\s\S]*?8 \/ 8/);
  }
  assert.throws(()=>checkedGrade({...grade,raw_earned:13}));
});

test('every active task shows its point count and criteria on completion and in the overview',()=>{
  const registry=JSON.parse(readFileSync(new URL('../../01_roles/cyber_security/tools/web_lab_assessment/assessment-registry.json',import.meta.url),'utf8'));
  for(const task of tasks) {
    const maximum=CHECK_MAXIMA[task],counted=true;
    const ids=task==='P0'?['WEB01_WEB_MARKER']:task==='M0'?['WEB01_DB_MARKER','WEB01_DNS_MARKER','WEB01_REPO_MARKER','WEB01_BASTION_MARKER']
      :registry.tasks.find(t=>t.id===task).progress_scored_checks;
    const checks=ids.map((id,i)=>({id,status:i===0?'FAIL':'PASS'}));
    const score={raw_earned:maximum-1,raw_maximum:maximum,counts_toward_assessment:counted,evaluable:true};
    const selected={...value,task_id:task},result={status:'ok',job:{...selected,phase:'report_ready'},
      result:{task_id:task,checked_at:'2026-11-27T00:00:00Z',checks,score}};
    const grade={current:{[task]:score},selected:counted?{[task]:score}:{}};
    for(const lang of ['ja','ru','uz']) {
      const html=checkHtml(lang,{selected,result,config:configFrom(env),session,token});
      assert.ok(html.includes(`<strong>${maximum-1} / ${maximum}</strong>`),`${task}/${lang}`);
      assert.equal((html.match(/data-check-id=/g)||[]).length,maximum,`${task}/${lang}`);
      assert.match(html,/score-unmet/);
      const list=checkHtml(lang,{grade,blocked:true});
      assert.ok(list.includes(`${maximum-1} / ${maximum}`),`${task}/${lang}`);
      assert.ok(taskDetailHtml(lang,task,{...grade,task_checks:checks}).includes(`<strong>${maximum-1} / ${maximum}</strong>`));
    }
  }
});
function body(v=value){return new URLSearchParams({...v,csrf:checkToken(configFrom(env),session,token,v)}).toString();}

test('DNS results name the task records, DNS destination and transport without changing the 13-point rubric',()=>{
  const registry=JSON.parse(readFileSync(new URL('../../01_roles/cyber_security/tools/web_lab_assessment/assessment-registry.json',import.meta.url),'utf8'));
  for(const task of ['P2','M2']) {
    const ids=registry.tasks.find(t=>t.id===task).progress_scored_checks;
    assert.equal(ids.length,13);
    const selected={...value,task_id:task};
    const result={status:'ok',job:{...selected,phase:'report_ready'},result:{task_id:task,checked_at:'2026-11-30T00:00:00Z',
      checks:ids.map(id=>({id,status:'PASS'})),score:{raw_earned:13,raw_maximum:13,counts_toward_assessment:true,evaluable:true}}};
    for(const lang of ['ja','ru','uz']) {
      const html=checkHtml(lang,{selected,result,config:configFrom(env),session,token});
      assert.equal((html.match(/data-check-id=/g)||[]).length,13);
      assert.match(html,/10\.20\.2\.10/);assert.match(html,/UDP 53/);assert.match(html,/TCP 53/);
      assert.ok(html.includes(task==='P2'?'guide.lab.test':'web.lab.test'));
      assert.ok(html.includes(task==='P2'?'/practice.txt':'/mission.txt'));
      assert.doesNotMatch(html,/水増し|追加の正当な練習名/);
      if(task==='P2')assert.match(html,/practice-db\.lab\.test/);
    }
  }
});

test('a failed environment gate is distinguished from unconfirmed task criteria and clears after a valid recheck',()=>{
  for(const task of tasks) {
  const selected={...value,task_id:task},maximum=CHECK_MAXIMA[task];
  const result={status:'ok',job:{...selected,phase:'report_ready'},result:{task_id:task,checked_at:'2026-11-30T00:00:00Z',
    checks:[{id:'WEB03_SERVICE',status:'PASS'}],score:{raw_earned:maximum,raw_maximum:maximum,counts_toward_assessment:true,evaluable:false,readiness_ok:false,unresolved:0}}};
  for(const lang of ['ja','ru','uz']) {
    const render=()=>checkHtml(lang,{selected,result,config:configFrom(env),session,token});
    assert.match(render(),/check-outcome-blocked/);assert.doesNotMatch(render(),/check-outcome-unknown|check-outcome-pass/);
    result.result.score.unresolved=1;
    assert.match(render(),/check-outcome-unknown/);
    Object.assign(result.result.score,{unresolved:0,readiness_ok:true,evaluable:true});
    assert.match(render(),/check-outcome-pass/);assert.doesNotMatch(render(),/check-outcome-blocked/);
    Object.assign(result.result.score,{readiness_ok:false,evaluable:false});
  }
  }
});
test('displayed P and M labels are consecutive and match the course',()=>{
  const policy=JSON.parse(readFileSync(new URL('../../../course/curriculum.json',import.meta.url),'utf8'));
  const labels={...policy.practice_display_ids,...policy.mission_display_ids};
  assert.deepEqual(tasks,policy.active_order);
  const registry=JSON.parse(readFileSync(new URL('../../01_roles/cyber_security/tools/web_lab_assessment/assessment-registry.json',import.meta.url),'utf8'));
  for(const task of tasks) {
    const expected=policy.intro_points[task]??registry.tasks.find(t=>t.id===task).progress_points_max;
    assert.equal(CHECK_MAXIMA[task],expected);
    for(const lang of ['ja','ru','uz']) {
      assert.match(taskDetailHtml(lang,task,{selected:{},current:{}}),new RegExp(`<strong>0 / ${expected}</strong>`));
    }
  }
  const initial=checkHtml('ja',{grade:{selected:{},current:{}},blocked:true});
  assert.doesNotMatch(initial,/未採点|—|undefined/);
  assert.equal((initial.match(/class="task-score /g)||[]).length,12);
  for(const prefix of ['P','M']){
    assert.deepEqual(tasks.filter(id=>id.startsWith(prefix)).map(displayTask),
      [0,1,2,3,4,5].map(number=>prefix+number));
  }
  for(const id of tasks) assert.equal(displayTask(id),labels[id]??id);
});

test('old HTTP reports cannot appear as passes under the custom-root rubric',()=>{
  const selected={...value,task_id:'P1'};
  const html=checkHtml('ja',{config:configFrom(env),session,token,selected,
    result:{status:'ok',job:{...selected,phase:'report_ready'},result:{task_id:'P1',current_rubric:false}}});
  assert.match(html,/変更前の採点結果/);
  assert.doesNotMatch(html,/8 \/ 8|check-status/);
  assert.match(html,/name="operation" value="start"/);
});
test('GET lists fixed tasks without invoking a checker; POST uses verified subject and redirects',async()=>{
  const calls=[];const app=createApp({...credentials,checker:async event=>{calls.push(event);return {status:'ok'};}});
  const get=await app(request('/checks'));assert.equal(get.status,200);assert.equal(calls.length,0);
  assert.equal(get.headers.get('referrer-policy'),'same-origin');
  const html=await get.text();
  assert.match(html,/task_id=P4">P3<\/a>/);
  assert.match(html,/task_id=P5">P4<\/a>/);
  assert.match(html,/task_id=P6">P5<\/a>/);
  assert.doesNotMatch(html,/>P6<\/a>/);
  assert.match(html,/task_id=M4">M3<\/a>/);
  assert.match(html,/task_id=M5">M4<\/a>/);
  assert.match(html,/task_id=M6">M5<\/a>/);
  assert.doesNotMatch(html,/>M6<\/a>/);
  const post=await app(request('/checks',{method:'POST',headers,body:body()}));
  assert.equal(post.status,303);assert.match(post.headers.get('location'),/task_id=M1&job_id=/);
  assert.deepEqual(calls,[{subject:'1234567890',...value}]);
});
test('no authentication, wrong origin, altered task/action/session, extra fields denied',async()=>{
  let calls=0;const app=createApp({...credentials,checker:async()=>{calls++;}});
  assert.equal((await app(request('/checks',{headers:{}}))).status,403);
  for(const opts of [
    {headers:{...headers,origin:'https://evil.example'},body:body()},
    {headers,body:body().replace('task_id=M1','task_id=M2')},
    {headers,body:body()+'&score=62'},
    {headers,body:body().replace('operation=start','operation=advance')},
  ]) assert.equal((await app(request('/checks',{method:'POST',...opts}))).status,403);
  assert.equal(calls,0);
  assert.equal(verifyCheckToken(configFrom(env),'b'.repeat(64),token,value,checkToken(configFrom(env),session,token,value)),false);
});
test('a repeated start redirects each language to the original job and mode',async()=>{
  const old='22222222-2222-4222-8222-222222222222';
  const selected={...value,task_id:'M5',check_mode:'functional'};
  const app=createApp({...credentials,checker:async event=>({status:'ok',resumed:true,
    job:{job_id:old,task_id:event.task_id,check_mode:event.check_mode,phase:'observing'}})});
  for(const lang of ['ja','ru','uz']) {
    const post=await app(request('/checks?lang='+lang,{method:'POST',headers,body:body(selected)}));
    assert.equal(post.status,303);
    assert.equal(post.headers.get('location'),
      `/checks?lang=${lang}&task_id=M5&job_id=${old}&check_mode=functional#resumed-from=${value.job_id}`);
  }
  const wrong=createApp({...credentials,checker:async()=>({status:'ok',resumed:true,
    job:{job_id:old,task_id:'M5',phase:'observing'}})});
  const rejected=await wrong(request('/checks',{method:'POST',headers,body:body(selected)}));
  assert.equal(rejected.status,503);
});
test('GET result cannot advance; pending has manual fallback and bounded automatic POST',async()=>{
  const calls=[];const app=createApp({...credentials,checker:async event=>{calls.push(event);return {status:'ok',job:{...value,phase:'observing'}};}});
  const res=await app(request(`/checks?task_id=M1&job_id=${value.job_id}`));
  assert.equal(res.status,200);const text=await res.text();
  assert.equal(calls[0].operation,'result');assert.match(text,/data-check-progress/);assert.match(text,/method="post"/);assert.match(text,/check-progress.js/);
  assert.match(text,/<progress class="check-spinner"/);
  assert.match(text,/課題を選び直す/);
  assert.match(res.headers.get('content-security-policy'),/connect-src 'self'/);
  assert.doesNotMatch(text,/今回の素点: 0/);
});
test('an interrupted POST retains a link to the same job rather than a second start',async()=>{
  const app=createApp({...credentials,checker:async()=>{throw Error('temporary network loss');}});
  const res=await app(request('/checks',{method:'POST',headers,body:body()}));
  assert.equal(res.status,503);const text=await res.text();
  assert.ok(text.includes(`task_id=M1&amp;job_id=${value.job_id}`));assert.doesNotMatch(text,/operation" value="start/);
});
test('completed checks show actual task points, UNKNOWN and escaped rows in all languages',async()=>{
  const result={status:'ok',job:{...value,phase:'report_ready'},result:{task_id:'M1',checked_at:'2026-10-29T12:00:00Z',saved_grade_changed:false,
    checks:[{id:'WEB02_PUBLIC_HTTP',status:'UNKNOWN'}],score:{raw_earned:7,raw_maximum:8,counts_toward_assessment:true,evaluable:false}}};
  const app=createApp({...credentials,checker:async()=>result});
  for(const lang of ['ja','ru','uz']){
    const res=await app(request(`/checks?lang=${lang}&task_id=M1&job_id=${value.job_id}`));assert.equal(res.status,200);const text=await res.text();assert.match(text,/7 \/ 8/);assert.match(text,/WEB02_PUBLIC_HTTP/);assert.doesNotMatch(text,/data-check-progress/);
    assert.ok(text.includes(`?lang=ru&amp;task_id=M1&amp;job_id=${value.job_id}`));
  }
  result.result.checks[0].id='<script>';
  const malformed=await app(request(`/checks?task_id=M1&job_id=${value.job_id}`));assert.equal(malformed.status,503);assert.doesNotMatch(await malformed.text(),/<script>/);
});
test('saved results show a compact outcome and counts without timestamps or a receipt banner',async()=>{
  const id='22222222-2222-4222-8222-222222222222';
  for(const [task,counted,evaluable,earned,word] of [
    ['M1',true,true,8,'合格'],['M0',true,true,2,'修正が必要'],
    ['M5',true,false,8,'確認できない項目があります'],['P1',false,true,8,'確認完了'],
  ]){
    const maximum=task==='M0'?4:8;
    const result={status:'ok',job:{...value,task_id:task,phase:'report_ready'},result:{task_id:task,request_id:id,checked_at:'2026-10-29T12:00:00Z',
      checks:[{id:'WEB02_PUBLIC_HTTP',status:'PASS'}],score:{raw_earned:earned,raw_maximum:maximum,counts_toward_assessment:counted,evaluable}},
      submission:{status:'saved',request_id:id,received_at:'2026-10-29T12:01:00Z',counts_toward_assessment:counted,evaluable}};
    const app=createApp({...credentials,checker:async()=>result});
    const res=await app(request(`/checks?task_id=${task}&job_id=${value.job_id}`));
    assert.equal(res.status,200);const text=await res.text();
    assert.ok(text.includes(`<h3>${word}</h3>`));
    assert.equal(text.includes(`<strong>${earned} / ${maximum}</strong> 項目クリア`),counted || task==='P1');
    assert.doesNotMatch(text,/2026-10-29T12:0|成績原本に保存|name="operation" value="submit"/);
    result.submission.request_id='33333333-3333-4333-8333-333333333333';
    assert.equal((await app(request(`/checks?task_id=${task}&job_id=${value.job_id}`))).status,503);
  }
});
test('pending result offers a same-report POST retry without automatic GET writes',async()=>{
  const calls=[];const ready={status:'ok',job:{...value,phase:'report_ready'},result:{task_id:'M1',checked_at:'2026-10-29T12:00:00Z',
    checks:[{id:'WEB02_PUBLIC_HTTP',status:'PASS'}],score:{raw_earned:8,raw_maximum:8,counts_toward_assessment:true,evaluable:true}},submission:{status:'pending'}};
  const app=createApp({...credentials,checker:async event=>{calls.push(event);return ready;}});
  const get=await app(request(`/checks?task_id=M1&job_id=${value.job_id}`));const text=await get.text();
  assert.match(text,/name="operation" value="submit"/);assert.doesNotMatch(text,/data-check-progress/);assert.equal(calls[0].operation,'result');
  const submit={...value,operation:'submit'};
  assert.equal((await app(request('/checks',{method:'POST',headers,body:body(submit)}))).status,303);
  assert.deepEqual(calls[1],{subject:'1234567890',...submit});
});

test('functional browser POST sends only an owned RSA ciphertext to the private checker',async()=>{
  const keys=generateKeyPairSync('rsa',{modulusLength:4096});
  const recipient={job_id:value.job_id,public_key:keys.publicKey.export({type:'spki',format:'pem'})};
  const selected={...value,task_id:'M5',check_mode:'functional',operation:'functional_start'};
  const password='SyntheticアプリPassword2026',calls=[];
  const app=createApp({...credentials,checker:async event=>{
    calls.push(event);
    return {status:'ok',job:{...selected,phase:'awaiting_password'},functional_recipient:recipient};
  }});
  const payload=new URLSearchParams(body(selected));payload.set('password',password);
  const response=await app(request('/checks?lang=ja',{method:'POST',headers,body:payload.toString()}));
  assert.equal(response.status,303);assert.match(response.headers.get('location'),/check_mode=functional/);
  assert.equal(calls.length,2);assert.equal(calls[0].operation,'functional_context');
  assert.equal(calls[1].operation,'functional_start');
  assert.ok(!JSON.stringify(calls).includes(password));assert.ok(!Object.hasOwn(calls[1],'password'));
  const plain=privateDecrypt({key:keys.privateKey,padding:constants.RSA_PKCS1_OAEP_PADDING,oaepHash:'sha256'},Buffer.from(calls[1].sealed_password,'base64'));
  assert.deepEqual(JSON.parse(plain),[selected.job_id,password]);
  const get=await app(request(`/checks?task_id=M5&job_id=${value.job_id}&check_mode=functional`));
  const html=await get.text();assert.equal(get.status,200);assert.match(html,/type="password"/);assert.match(html,/name="check_mode" value="functional"/);
  assert.ok(!html.includes(password));assert.ok(!html.includes('BEGIN PUBLIC KEY'));assert.doesNotMatch(html,/data-check-progress/);
  assert.ok(html.includes(`lang=ru&amp;task_id=M5&amp;job_id=${value.job_id}&amp;check_mode=functional`));
});

test('retired storage tasks cannot be selected or execute any checker',async()=>{
  let calls=0;
  const app=createApp({...credentials,checker:async()=>{calls++;return {status:'ok'};}});
  for(const task of ['P3','M3']) {
    const response=await app(request(`/checks?task_id=${task}&job_id=${value.job_id}&check_mode=storage`));
    assert.equal(response.status,403);
    const input=new URLSearchParams({operation:'start',task_id:task,job_id:value.job_id,csrf:'a'.repeat(64)});
    assert.equal((await app(request('/checks',{method:'POST',headers,body:input.toString()}))).status,403);
  }
  const html=await (await app(request('/checks'))).text();
  assert.doesNotMatch(html,/name="task_id" value="[PM]3"/);
  assert.equal(calls,0);
});

test('mode changes and plaintext or ciphertext injection cannot bypass the form action',async()=>{
  let calls=0;const app=createApp({...credentials,checker:async()=>{calls++;return {status:'ok'};}});
  for(const selected of [
    {...value,task_id:'M1',check_mode:'functional'},
    {...value,task_id:'M5',check_mode:'storage'},
  ]) {
    const input=new URLSearchParams({...selected,csrf:'a'.repeat(64)});
    assert.equal((await app(request('/checks',{method:'POST',headers,body:input.toString()}))).status,403);
  }
  assert.equal((await app(request('/checks',{method:'POST',headers,body:body()+'&password=SyntheticOnly'}))).status,403);
  assert.equal((await app(request('/checks',{method:'POST',headers,body:body()+'&sealed_password=SyntheticOnly'}))).status,403);
  const changed={...value,task_id:'M5',check_mode:'functional'};
  const input=new URLSearchParams(body(changed));input.set('check_mode','read_only');
  assert.equal((await app(request('/checks',{method:'POST',headers,body:input.toString()}))).status,403);
  assert.equal(calls,0);
});

test('password seal rejects a different job or key and bounds Unicode without storing a password',()=>{
  const keys=generateKeyPairSync('rsa',{modulusLength:4096});
  const recipient={job_id:value.job_id,public_key:keys.publicKey.export({type:'spki',format:'pem'})};
  assert.equal(Buffer.from(sealApplicationPassword('あ'.repeat(128),recipient,value.job_id),'base64').length,512);
  assert.throws(()=>sealApplicationPassword('SyntheticOnly',recipient,'22222222-2222-4222-8222-222222222222'));
  for(const password of ['', 'a'.repeat(129),'contains\ncontrol','contains\0control'])assert.throws(()=>sealApplicationPassword(password,recipient,value.job_id));
  assert.throws(()=>sealApplicationPassword('SyntheticOnly',{...recipient,public_key:'invalid'},value.job_id));
});
