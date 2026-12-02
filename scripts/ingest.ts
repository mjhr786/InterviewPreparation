/**
 * Parses Docs/<file>.md into content/<sectionId>/<topic>/qNNN.md skeletons.
 * Idempotent: existing files keep their answer body, difficulty, tags and status.
 *
 *   npm run ingest -- Docs/section1.md section1
 */
import fs from 'node:fs';
import path from 'node:path';
import { parseMarkdown, stringifyMarkdown } from '../src/lib/frontmatter';

const [, , srcArg, sectionId] = process.argv;
if (!srcArg || !sectionId) {
  console.error('usage: npm run ingest -- <Docs/file.md> <sectionId>');
  process.exit(1);
}
const sectionPrefix = 's' + (/\d+$/.exec(sectionId)?.[0] ?? sectionId);
const NUMBER_FIXES: Record<number, number> = { 783: 283, 390: 300, 391: 301, 392: 302, 393: 303, 394: 304 }; // section1 source typos only
const root = path.resolve(import.meta.dirname, '..');
const outDir = path.join(root, 'content', sectionId);
const aliasFile = path.join(outDir, 'aliases.json');
const aliases: Record<string, number> = fs.existsSync(aliasFile)
  ? JSON.parse(fs.readFileSync(aliasFile, 'utf8'))
  : {};

const slug = (s: string) =>
  s.toLowerCase().replace(/c#/g, 'csharp').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const pad = (n: number) => String(n).padStart(3, '0');
const idOf = (n: number) => `${sectionPrefix}-q${pad(n)}`;

interface RawQ { number: number; title: string; topic: string }
const topics: { id: string; title: string }[] = [];
const questions: RawQ[] = [];
const warnings: string[] = [];

let current: RawQ | null = null;
let topic = '';
const lines = fs.readFileSync(path.resolve(root, srcArg), 'utf8').split(/\r?\n/);
for (const lineRaw of lines) {
  const line = lineRaw.trim();
  if (!line) continue;
  const m = /^Q?\s*(\d+)\s*\.\s*(.*)$/i.exec(line);
  if (m) {
    let n = Number(m[1]);
    if (sectionId === 'section1' && NUMBER_FIXES[n]) { warnings.push(`number ${n} corrected to ${NUMBER_FIXES[n]}`); n = NUMBER_FIXES[n]; }
    current = { number: n, title: m[2].trim(), topic };
    questions.push(current);
  } else if (current && !/[?.]$/.test(current.title)) {
    current.title += ' ' + line;            // wrapped continuation line
    warnings.push(`Q${current.number}: joined wrapped line`);
  } else {
    topic = line;                             // topic heading
    topics.push({ id: slug(topic), title: topic });
  }
}

// ---- sanity checks -------------------------------------------------------
const seen = new Set<number>();
for (const q of questions) {
  if (seen.has(q.number)) warnings.push(`DUPLICATE NUMBER ${q.number}`);
  seen.add(q.number);
  q.title = q.title.replace(/\s+/g, ' ').replace(/’/g, "'");
}
for (const [a, c] of Object.entries(aliases)) {
  if (a === '_comment') continue;
  if (!seen.has(Number(a)) || !seen.has(Number(c))) warnings.push(`alias ${a}->${c} refers to a missing question`);
}
const min = Math.min(...seen), max = Math.max(...seen);
const gaps: number[] = [];
for (let i = min; i <= max; i++) if (!seen.has(i)) gaps.push(i);
if (gaps.length) warnings.push(`numbering gap: ${gaps[0]}..${gaps.at(-1)} (${gaps.length} missing) - IDs are number-based so this is harmless`);

// ---- write ----------------------------------------------------------------
let created = 0, updated = 0;
topics.forEach((t, i) => {
  const dir = path.join(outDir, t.id);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, '_topic.json'), JSON.stringify({ id: t.id, title: t.title, order: i + 1 }, null, 2) + '\n');
});
const orderInTopic = new Map<string, number>();
for (const q of questions) {
  const tId = slug(q.topic);
  const order = (orderInTopic.get(tId) ?? 0) + 1;
  orderInTopic.set(tId, order);
  const file = path.join(outDir, tId, `q${pad(q.number)}.md`);
  const aliasNum = aliases[String(q.number)];
  const base = {
    id: idOf(q.number),
    number: q.number,
    title: q.title,
    order,
    ...(aliasNum ? { aliasOf: idOf(aliasNum) } : {}),
  };
  if (fs.existsSync(file)) {
    const { data, body } = parseMarkdown<Record<string, unknown>>(fs.readFileSync(file, 'utf8'));
    const merged: Record<string, unknown> = { ...data, ...base };
    if (!aliasNum) delete merged.aliasOf;
    fs.writeFileSync(file, stringifyMarkdown(merged, body));
    updated++;
  } else {
    fs.writeFileSync(file, stringifyMarkdown({ ...base, difficulty: 'medium', tags: [], status: aliasNum ? 'done' : 'todo' }, ''));
    created++;
  }
}

const aliasCount = questions.filter(q => aliases[String(q.number)]).length;
console.log(`topics: ${topics.length}, questions: ${questions.length} (aliases: ${aliasCount}, need answers: ${questions.length - aliasCount})`);
console.log(`files created: ${created}, updated: ${updated}`);
[...new Set(warnings)].forEach(w => console.log('  warn:', w));
