import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {versionHtml,copyScript} from './student-update.mjs';
import {createApp} from './router.mjs';

const state=(installed,latest='v1.2.6')=>({status:installed?'ok':'unavailable',installed,latest});
for(const lang of ['ja','ru','uz']){
  test(lang+' shows a complete CloudShell example only when necessary',()=>{
    const patch=versionHtml(lang,state('v1.2.6','v1.2.7'));
    assert.match(patch,/student-update/);
    assert.doesNotMatch(patch,/P5\.5/);
    const html=versionHtml(lang,state('v1.2.5'));
    assert.match(html,/lab-outdated/);
    assert.doesNotMatch(html,/<details>/);
    const retry={ja:'バージョンの再確認',ru:'Проверить версию ещё раз',uz:'Versiyani qayta tekshirish'}[lang];
    for(const view of [html,patch]){
      assert.equal(view.match(/<li>/g).length,2);
      assert.doesNotMatch(view,/us-east-1|Learner Lab|STUDENT-UPDATE|画面上部|複数のLab|В верхней|несколько Lab|yuqori qismida|Bir nechta Lab/);
      assert.ok(view.includes('href="/checks?lang='+lang+'">'+retry+'</a>'));
      assert.equal(view.split(retry).length,3);
      assert.ok(view.indexOf('Complete:')<view.indexOf(retry));
    }
    assert.match(html,/Complete: v1\.2\.6/);
    assert.match(html,/P5\.5/);
    assert.match(html,/M5/);
    assert.ok(html.includes('/checks?lang='+lang));
    const code=html.match(/<code id="update-code">([^<]+)<\/code>/)[1].replaceAll('&amp;','&');
    assert.deepEqual(code.split('\n'),['setup=$(mktemp) &&',
      'curl -q -fsS https://raw.githubusercontent.com/ShinyaHaga0910/JDU-Web-Infrastructure/refs/heads/main/development/setup-classroom.sh -o "$setup" &&',
      'bash "$setup" student-update &&','bash "$setup" student-check --lang '+lang]);
    const current=versionHtml(lang,state('v1.2.6'));
    assert.match(current,/lab-current/);
    const title={ja:'学生の演習環境のバージョン',ru:'Версия учебной среды студента',uz:'Talabaning amaliy mashg‘ulotlar muhiti versiyasi'}[lang];
    assert.ok(current.includes('<h2>'+title+' <strong>v1.2.6</strong></h2>'));
    assert.equal(current.match(/v1\.2\.6/g).length,1);
    for(const view of [current,versionHtml(lang,state('v1.2.10')),versionHtml(lang,state('v1.2.5',null))])
      assert.doesNotMatch(view,/student-update|copy-update/);
    for(const value of [state(null),state(null,null),state('v1.2.5',null),undefined]){
      const offline=versionHtml(lang,value);
      assert.match(offline,/^<p class="lab-version lab-unknown">.*<\/p>$/);
      assert.equal(offline.match(/<a /g)?.length,1);
      assert.ok(offline.includes('href="/checks?lang='+lang+'"'));
      assert.doesNotMatch(offline,/lab-outdated|lab-current|<details|<section|<h2|<button|copy-update|CloudShell|v1\.2\.6/);
      if(!value?.installed)assert.match(offline,/Learner Lab/);
    }
    assert.doesNotMatch(versionHtml(lang,state(null,'<script>')),/<script>|student-update/);
  });
}

test('copy script is served locally and copies only the visible commands, with a manual fallback',async()=>{
  const app=createApp({env:{PORTAL_MODE:'closed'}});
  const response=await app(new Request('https://portal.example/copy-update.js'));
  assert.equal(response.status,200);
  assert.equal(await response.text(),copyScript);
  const label={textContent:'Copy'}, feedback={hidden:true}, command={textContent:'one &&\ntwo'};
  let click, written, selected;
  const button={dataset:{copied:'Copied'},querySelector:()=>label,hidden:true,addEventListener:(name,fn)=>{if(name==='click')click=fn;}};
  const nodes={'copy-update':button,'update-code':command,'copy-help':feedback};
  const navigator={clipboard:{writeText:async text=>{written=text;}}};
  vm.runInNewContext(copyScript,{document:{getElementById:id=>nodes[id],createRange:()=>({selectNodeContents:node=>{selected=node;}})},
    window:{getSelection:()=>({removeAllRanges(){},addRange(){}})},navigator,clearTimeout(){},setTimeout(){}});
  assert.equal(button.hidden,false);
  await click();
  assert.equal(written,command.textContent);
  assert.equal(label.textContent,'Copied');
  navigator.clipboard=undefined;
  await click();
  assert.equal(selected,command);
  assert.equal(feedback.hidden,false);
});
