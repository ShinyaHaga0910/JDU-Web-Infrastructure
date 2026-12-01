import assert from 'node:assert/strict';
import fs from 'node:fs';
import { test } from 'node:test';

const site = new URL('./dist/', import.meta.url);
const units = JSON.parse(fs.readFileSync(new URL('./sequence.json', import.meta.url)));
const order = units.flatMap((unit) => unit.items);
const languages = ['ja', 'uz', 'ru'];
const read = (name) => fs.readFileSync(new URL(name, site), 'utf8');

test('Web Infrastructure lessons and labs are linked in the existing curriculum order', () => {
  assert.equal(order.length, 25);
  assert.deepEqual(order.slice(-8), ['c10', 'c11', 'p4', 'c12', 'p5', 'm4', 'm5', 'c13']);
  for (const lang of languages) {
    const home = lang === 'uz' ? 'index.html' : lang + '.html';
    const index = read(home);
    for (const [i, id] of order.entries()) {
      const file = lang + '-' + id + '.html';
      const page = read(file);
      assert.ok(index.includes('href="' + file + '"'), file);
      assert.match(page, /<article lang="(?:ja|uz|ru)" class="markdown">\s*<h1\b/);
      assert.match(page, /github\.com\/ShinyaHaga0910\/JDU-Web-Infrastructure\/blob\/main\/course\/(?:textbook|labs)\/docs\//);
      assert.ok(!page.includes('JDU-Networking-Basics-portal'), file);
      if (i > 0) assert.ok(page.includes('rel="prev" href="' + lang + '-' + order[i - 1] + '.html"'), file);
      if (i < order.length - 1) {
        assert.ok(page.includes('rel="next" href="' + lang + '-' + order[i + 1] + '.html"'), file);
      } else {
        assert.ok(page.includes('class="button primary" href="' + home + '"'), file);
      }
      for (const choice of languages) assert.ok(page.includes('href="' + choice + '-' + id + '.html"'), file);
      if (id.startsWith('p') || id.startsWith('m')) assert.ok(page.includes('<article lang="' + lang + '"'), file);
    }
  }
});

test('GFM is readable and all local links and figures resolve in a portable static site', () => {
  const files = fs.readdirSync(site).filter((file) => file.endsWith('.html'));
  assert.equal(files.length, 78);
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

