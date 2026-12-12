import assert from 'node:assert/strict';
import fs from 'node:fs';
import { test } from 'node:test';

const site = new URL('./dist/', import.meta.url);
const units = JSON.parse(fs.readFileSync(new URL('./sequence.json', import.meta.url)));
const order = units.flatMap((unit) => unit.items);
const navigation = JSON.parse(fs.readFileSync(new URL('./navigation.json', import.meta.url)));
const curriculum = JSON.parse(fs.readFileSync(new URL('../../course/curriculum.json', import.meta.url)));
const displayTasks = {...curriculum.practice_display_ids, ...curriculum.mission_display_ids};
const languages = ['ja', 'uz', 'ru'];
const setupScreens = [
  '01-course-invitation.png', '02-student-login.png', '03-canvas-login.png', '04-course-200077.png',
  '05-modules.png', '06-launch-learner-lab.png', '07-start-lab.png', '08-open-aws-console.png',
  '09-open-cloudshell.png', '10-select-setup-language.png', '11-paste-enrollment-code.png',
  '12-choose-bastion-password.png',
];
const read = (name) => fs.readFileSync(new URL(name, site), 'utf8');

test('Web Infrastructure lessons and labs are linked in the existing curriculum order', () => {
  assert.equal(order.length, 25);
  assert.deepEqual(units.map((unit) => unit.items), [
    ['c01', 'c02', 'c03', 'p0', 'm0'],
    ['c04', 'c05', 'p1', 'm1'],
    ['c06', 'c07', 'p2', 'm2'],
    ['c08', 'c09', 'p3', 'm3'],
    ['c10', 'c11', 'p4'],
    ['c12', 'p5'],
    ['m4', 'm5'],
    ['c13'],
  ]);
  for (const lang of languages) {
    const home = lang === 'uz' ? 'index.html' : lang + '.html';
    const index = read(home);
    const setup = read(lang + '-setup.html');
    const setupIndex = index.indexOf('class="course-setup"');
    assert.ok(setupIndex >= 0 && setupIndex < index.indexOf('<section class="unit">'));
    const pasteImage = lang === 'ja' ? '15-grading-link-code-pasted-ja.png' : '13-grading-initial-registration-uz.png';
    assert.deepEqual([...setup.matchAll(/<img src="assets\/labs\/setup\/([^"]+)"/g)].map((match) => match[1]),
      [...setupScreens, '14-grading-link-code-cloudshell.png', pasteImage, '16-grading-registration-complete-ja.png']);
    assert.equal((setup.match(/<rect .*?vector-effect="non-scaling-stroke"/g) ?? []).length, setupScreens.length + 4);
    const sidebar = setup.match(/<nav class="sidebar"[^>]*>([\s\S]*?)<\/nav>/)[1];
    assert.match(sidebar, /<a class="sidebar-home" href="[^"]+">1． /);
    assert.match(sidebar, /<a class="sidebar-home" href="[^"]+" aria-current="page">2． /);
    assert.deepEqual([...sidebar.matchAll(/<summary>(\d+)． /g)].map((match) => Number(match[1])),
      units.map((_, index) => index + 3));
    const commandIndex = setup.indexOf('setup-classroom.sh');
    assert.ok(setup.indexOf('09-open-cloudshell.png') < commandIndex);
    assert.ok(commandIndex < setup.indexOf('10-select-setup-language.png'));
    const registration = setup.match(/<h2 id="grading-registration">[^<]+<\/h2>\s*<ol>([\s\S]*?)<\/ol>/);
    assert.ok(registration && registration.index > setup.indexOf('12-choose-bastion-password.png'));
    assert.equal((registration[1].match(/<li>/g) ?? []).length, 4);
    const visibleSteps = [...registration[1].matchAll(/<li>([\s\S]*?)<\/li>/g)].map(match => match[1]);
    if (navigation.grading_url) {
      const gradingHome = new URL('/', navigation.grading_url).href;
      assert.ok(visibleSteps[0].includes('href="' + gradingHome + '"'), lang + ' setup link');
    }
    assert.match(visibleSteps[2], /jdu-link1\.[\s\S]+14-grading-link-code-cloudshell\.png/);
    assert.ok(visibleSteps[2].indexOf(pasteImage) > visibleSteps[2].indexOf('14-grading-link-code-cloudshell.png'));
    assert.ok(visibleSteps[3].includes('16-grading-registration-complete-ja.png'));
    assert.match(registration[1], /@jdu\.uz[\s\S]+CloudShell[\s\S]+jdu-link1\./);
    assert.match(setup, /setup-classroom\.sh[\s\S]+bash [^\n]+ student/);
    assert.ok(setup.includes('href="' + lang + '-c01.html"'));
    assert.equal((index.match(/<section class="unit">/g) ?? []).length, 8);
    assert.match(index, /<p class="course-note">[^<]+<\/p>/);
    for (const [i, id] of order.entries()) {
      const file = lang + '-' + id + '.html';
      const page = read(file);
      assert.ok(index.includes('href="' + file + '"'), file);
      assert.match(page, /<article lang="(?:ja|uz|ru)" class="markdown">\s*<h1\b/);
      assert.match(page, /github\.com\/ShinyaHaga0910\/JDU-Web-Infrastructure\/blob\/main\/course\/(?:textbook|labs)\/docs\//);
      if (id.startsWith('m')) assert.doesNotMatch(page, /<h1[^>]*>[^<]*[（(][0-9０-９]+[）)]<\/h1>/, file);
      assert.ok(!page.includes('JDU-Networking-Basics-portal'), file);
      if (i > 0) assert.ok(page.includes('rel="prev" href="' + lang + '-' + order[i - 1] + '.html"'), file);
      else assert.ok(page.includes('rel="prev" href="' + lang + '-setup.html"'), file);
      if (i < order.length - 1) {
        assert.ok(page.includes('rel="next" href="' + lang + '-' + order[i + 1] + '.html"'), file);
      } else {
        assert.ok(page.includes('class="button primary" href="' + home + '"'), file);
        assert.ok(!page.includes('rel="next"'), file);
        assert.match(page, /<p class="course-note">[^<]+<\/p>/);
      }
      for (const choice of languages) assert.ok(page.includes('href="' + choice + '-' + id + '.html"'), file);
      assert.ok(page.includes('class="course-navigation"'), file);
      assert.ok(!page.includes('JDUCOURSEPOSITION'), file);
      if (id.startsWith('p') || id.startsWith('m')) {
        assert.ok(page.includes('<article lang="' + lang + '"'), file);
        const internalTask = curriculum.active_order.find((key) => (displayTasks[key] ?? key).toLowerCase() === id);
        const gradeLink = navigation.grading_url
          ? navigation.grading_url + '?lang=' + lang + '&amp;task_id=' + internalTask
          : navigation.grading_guide_url;
        assert.ok(page.includes('href="' + gradeLink + '"'), file);
        if (navigation.grading_url) assert.ok(!page.includes(navigation.grading_guide_url), file);
      } else {
        assert.ok(!page.includes(navigation.grading_guide_url), file);
        if (navigation.grading_url) assert.ok(!page.includes(navigation.grading_url), file);
      }
    }
  }
});

test('P5.5 shows the EC2 overview and close-ups with accessible original screenshots', () => {
  const screens = JSON.parse(fs.readFileSync(new URL('../../course/labs/authoring/p5_screens.json', import.meta.url)));
  for (const lang of languages) {
    const page = read(lang + '-p5.html');
    const figures = [...page.matchAll(/<a class="ec2-photo" href="([^"]+)">([\s\S]*?)<\/a>/g)];
    assert.deepEqual(figures.map(m => m[1]), screens.map(s => 'assets/labs/shared/' + s.file));
    figures.forEach(([, url, content], i) => {
      assert.ok(content.includes('src="' + url + '"') && /alt="[^"]+"/.test(content));
      assert.equal((content.match(/<rect /g) || []).length, screens[i].boxes.length);
    });
  }
});

test('P4 keeps each inventory record and its checkbox instruction in one group', () => {
  const expected = [
    ['P5-PUBLIC-001', 'Practice keyboard', '4', 'Training shelf A'],
    ['P5-PRIVATE-001', 'Practice mouse', '2', 'Training shelf B'],
  ];
  for (const language of languages) {
    const page = read(language + '-p4.html');
    const records = [...page.matchAll(/<div class="inventory-record">([\s\S]*?)<\/div>/g)];
    const values = records.map(([, record]) => {
      assert.match(record, /^<h5\b[^>]*>[^<]+<\/h5>/);
      assert.match(record, /<p><strong>[^<]+<\/strong> · [^<]+<\/p>$/);
      return [...record.matchAll(/<code class="language-copy-value">([^\r\n]+)\r?\n/g)]
        .map(([, value]) => value);
    });
    assert.deepEqual(values, expected, language);
  }
});

test('GFM is readable and all local links and figures resolve in a portable static site', () => {
  const files = fs.readdirSync(site).filter((file) => file.endsWith('.html'));
  assert.equal(files.length, 81);
  let table = false;
  let code = false;
  let figures = 0;
  for (const file of files) {
    const page = read(file);
    assert.doesNotMatch(page, /<script\b|<(?:iframe|object|embed)\b/i);
    table ||= page.includes('<table>');
    code ||= page.includes('<pre><code');
    for (const [, url] of page.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
      if (url.startsWith('#') || /^(https?:|mailto:)/.test(url)) continue;
      assert.match(url, /^(?:assets\/(?:textbook|labs)\/[^?#]+|[\w-]+\.(?:html|css))(?:[?#].*)?$/, file);
      assert.ok(fs.existsSync(new URL(url, site)), file + ' → ' + url);
      if (url.startsWith('assets/')) figures++;
    }
  }
  assert.ok(table && code && figures > 0);
  assert.match(read('uz-c01.html'), /src="assets\/textbook\/figures\/fig01-system-overview(?:-uz\.svg|\.png)"/);
  assert.match(read('ru-m0.html'), /<html lang="ru">/);
});
