/** Content checks. Exit code 1 if any answer marked `done` breaks the answer standard. */
import path from 'node:path';
import { codeLangFor } from '../src/lib/codeLang';
import { loadAll, root } from './content';

const qs = loadAll();
const byId = new Map(qs.map(q => [q.id, q]));
const errors: string[] = [];
const REQUIRED = ['## Short answer', '## Detailed explanation', '## Pitfalls', '## Follow-up questions', '## Key takeaways'];

/** Text of a "## Heading" section, up to the next "## " heading. */
function sectionText(body: string, heading: string): string {
  const parts = body.split(/^## /m);
  const hit = parts.find(p => p.startsWith(heading));
  return hit ? hit.slice(hit.indexOf('\n') + 1) : '';
}

const ids = new Set<string>();
for (const q of qs) {
  const where = `Q${q.number} (${q.id})`;
  if (ids.has(q.id)) errors.push(`${where}: duplicate id`);
  ids.add(q.id);
  if (!q.title?.trim()) errors.push(`${where}: empty title`);
  if (q.aliasOf) {
    const t = byId.get(q.aliasOf);
    if (!t) errors.push(`${where}: aliasOf ${q.aliasOf} does not exist`);
    else if (t.aliasOf) errors.push(`${where}: aliasOf points to another alias (${t.id})`);
    if (q.body.trim()) errors.push(`${where}: alias must not have its own body`);
    continue;
  }
  if (q.status === 'done') {
    for (const h of REQUIRED) if (!q.body.includes(h)) errors.push(`${where}: missing "${h}"`);
    if (!/^## Example/m.test(q.body)) errors.push(`${where}: missing "## Example" section`);
    const sectionId = path.relative(path.join(root, 'content'), q.file).split(path.sep)[0];
    const lang = codeLangFor(sectionId);
    if (!new RegExp('```' + lang).test(q.body) && !q.tags?.includes('no-code')) errors.push(`${where}: no ${lang} code block (add tag no-code if intentional)`);
    const fu = sectionText(q.body, 'Follow-up questions');
    const items = fu.split(/^### /m).slice(1);
    const good = items.filter(i => /^Q: .+/.test(i) && i.split('\n').slice(1).join('\n').trim().length >= 40);
    if (good.length < 3) errors.push(`${where}: needs >= 3 follow-ups in the form "### Q: ..." each followed by an answer (found ${good.length})`);
    if (items.length !== good.length) errors.push(`${where}: a follow-up has no answer or is not formatted "### Q: ..."`);
    if (q.reviewed && !/^\d{4}-\d{2}-\d{2}$/.test(String(q.reviewed))) errors.push(`${where}: reviewed must be YYYY-MM-DD`);
  } else if (q.body.trim() && q.status === 'todo') {
    errors.push(`${where}: has a body but status is still 'todo'`);
  }
}

const real = qs.filter(q => !q.aliasOf);
const done = real.filter(q => q.status === 'done').length;
const reviewed = real.filter(q => q.reviewed).length;
console.log(`reviewed (independent): ${reviewed}/${real.length}`);
console.log(`questions: ${qs.length} | aliases: ${qs.length - real.length} | answers done: ${done}/${real.length}`);
if (errors.length) { errors.forEach(e => console.log('  ERROR', e)); process.exit(1); }
console.log('content OK');
