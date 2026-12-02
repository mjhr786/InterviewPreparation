import fs from 'node:fs';
import path from 'node:path';
import { parseMarkdown } from '../src/lib/frontmatter';
import type { QuestionMeta } from '../src/lib/types';

export const root = path.resolve(import.meta.dirname, '..');

export interface LoadedQuestion extends QuestionMeta { file: string; body: string }

export function loadAll(): LoadedQuestion[] {
  const out: LoadedQuestion[] = [];
  const base = path.join(root, 'content');
  for (const s of fs.readdirSync(base, { withFileTypes: true }).filter(d => d.isDirectory())) {
    for (const t of fs.readdirSync(path.join(base, s.name), { withFileTypes: true }).filter(d => d.isDirectory())) {
      for (const f of fs.readdirSync(path.join(base, s.name, t.name)).filter(f => /^q.*\.md$/.test(f))) {
        const file = path.join(base, s.name, t.name, f);
        const { data, body } = parseMarkdown<QuestionMeta>(fs.readFileSync(file, 'utf8'));
        out.push({ ...data, file, body });
      }
    }
  }
  return out.sort((a, b) => a.number - b.number);
}
