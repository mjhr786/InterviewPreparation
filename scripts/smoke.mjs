import { chromium } from 'playwright-core';
const b = await chromium.launch({ channel: 'msedge' });
const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
const errs = [];
p.on('pageerror', e => errs.push(String(e)));
p.on('console', m => m.type() === 'error' && errs.push(m.text()));
const base = 'http://localhost:4173/#';
await p.goto(base + '/');
await p.waitForSelector('.section-card');
console.log('home:', (await p.locator('.section-card').innerText()).replace(/\n/g, ' | '));
// every non-alias question renders with all 5 required sections
const ids = await p.evaluate(async () => {
  const mods = import.meta; return null;
}).catch(() => null);
await p.goto(base + '/s/section1');
await p.waitForSelector('.qlist a');
const links = await p.locator('.qlist a').evaluateAll(as => as.map(a => a.getAttribute('href')));
console.log('question links:', links.length);
let bad = [];
for (const href of links) {
  await p.goto('http://localhost:4173/' + href);
  await p.waitForSelector('h1');
  const titles = await p.locator('.card > summary').allInnerTexts();
  const needed = ['Short answer', 'Detailed explanation', 'Example', 'Pitfalls', 'Follow-up questions', 'Key takeaways'];
  const missing = needed.filter(n => !titles.some(t => t.startsWith(n)));
  const notice = await p.locator('.notice').count();
  if (missing.length) bad.push(href + ' missing ' + missing.join(','));
}
console.log('pages with missing sections:', bad.length, bad.slice(0, 5));
// listen button + search + alias
await p.goto(base + '/s/section1/q/s1-q137');
await p.waitForSelector('.card');
console.log('listen button present:', await p.locator('button', { hasText: 'Listen' }).count());
await p.goto(base + '/s/section1/q/s1-q144');
await p.waitForSelector('.notice');
console.log('alias q144 shows:', (await p.locator('.notice').first().innerText()).slice(0, 70), '| cards:', await p.locator('.card').count());
await p.fill('#q-search', 'explicit interface implementation');
await p.waitForTimeout(500);
console.log('search results:', await p.locator('.search-results li').count());
// mobile viewport
await p.setViewportSize({ width: 390, height: 800 });
await p.goto(base + '/s/section1/q/s1-q025');
await p.waitForSelector('.card');
const overflow = await p.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
console.log('mobile horizontal overflow:', overflow);
await p.screenshot({ path: 'scripts/smoke-mobile.png' });
console.log('errors:', errs);
await b.close();
