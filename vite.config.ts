import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import { parseMarkdown } from './src/lib/frontmatter';
import type { IndexQuestion, QuestionMeta } from './src/lib/types';

const root = path.dirname(fileURLToPath(import.meta.url));
const contentRoot = path.join(root, 'content');

const INDEX_ID = 'virtual:content-index';
const MANIFEST_ID = 'virtual:content-manifest';
const SECTION_PREFIX = 'virtual:content-section:';
const RESOLVED_INDEX = '\0' + INDEX_ID;
const RESOLVED_MANIFEST = '\0' + MANIFEST_ID;
const RESOLVED_SECTION_PREFIX = '\0' + SECTION_PREFIX;

interface ContentCache {
  questions: IndexQuestion[];
  bodiesBySection: Record<string, Record<string, string>>;
  watchFiles: string[];
}

function listSections(): string[] {
  return fs.readdirSync(contentRoot, { withFileTypes: true })
    .filter(d => d.isDirectory())
    .map(d => d.name)
    .sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
}

/** Short-answer text for MiniSearch so the index chunk stays small. */
function makeExcerpt(body: string): string {
  const parts = body.split(/^## +/m);
  let text = body;
  for (const p of parts) {
    if (/^short answer\b/i.test(p)) {
      const nl = p.indexOf('\n');
      text = nl < 0 ? '' : p.slice(nl + 1);
      break;
    }
  }
  return text
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/[#*_`[\]()>]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 180);
}

function collectAll(): ContentCache {
  const questions: IndexQuestion[] = [];
  const bodiesBySection: Record<string, Record<string, string>> = {};
  const watchFiles: string[] = [];
  for (const section of listSections()) {
    const bodies: Record<string, string> = {};
    const sectionDir = path.join(contentRoot, section);
    for (const topic of fs.readdirSync(sectionDir, { withFileTypes: true }).filter(d => d.isDirectory())) {
      const topicDir = path.join(sectionDir, topic.name);
      for (const name of fs.readdirSync(topicDir).filter(n => /^q.*\.md$/i.test(n))) {
        const file = path.join(topicDir, name);
        watchFiles.push(file);
        const raw = fs.readFileSync(file, 'utf8');
        const { data, body } = parseMarkdown<QuestionMeta>(raw);
        const trimmed = body.trim();
        const hasBody = trimmed.length > 0;
        questions.push({
          id: data.id,
          number: data.number,
          title: data.title,
          order: data.order,
          sectionId: section,
          topicId: topic.name,
          hasBody,
          excerpt: hasBody ? makeExcerpt(trimmed) : '',
          ...(data.aliasOf ? { aliasOf: data.aliasOf } : {}),
          ...(data.difficulty ? { difficulty: data.difficulty } : {}),
          ...(data.tags ? { tags: data.tags } : {}),
          ...(data.status ? { status: data.status } : {}),
          ...(data.reviewed ? { reviewed: data.reviewed } : {}),
        });
        if (hasBody && data.id) bodies[data.id] = trimmed;
      }
    }
    bodiesBySection[section] = bodies;
  }
  return { questions, bodiesBySection, watchFiles };
}

/** One JS module per content/<section>/ so Cloudflare's 25 MiB asset cap is not hit.
 *  A separate metadata index lets the UI boot without downloading every answer. */
function contentSectionsPlugin(): Plugin {
  let cached: ContentCache | null = null;
  const getAll = () => (cached ??= collectAll());

  return {
    name: 'content-sections',
    resolveId(id) {
      if (id === INDEX_ID) return RESOLVED_INDEX;
      if (id === MANIFEST_ID) return RESOLVED_MANIFEST;
      if (id.startsWith(SECTION_PREFIX)) return '\0' + id;
    },
    load(id) {
      if (id === RESOLVED_INDEX) {
        const { questions, watchFiles } = getAll();
        for (const file of watchFiles) this.addWatchFile(file);
        return `export const questions = ${JSON.stringify(questions)};\n`;
      }
      if (id === RESOLVED_MANIFEST) {
        const lines = listSections().map(s =>
          `  ${JSON.stringify(s)}: () => import(${JSON.stringify(SECTION_PREFIX + s)}),`,
        );
        return `export const loadSection = {\n${lines.join('\n')}\n};\n`;
      }
      if (id.startsWith(RESOLVED_SECTION_PREFIX)) {
        const section = id.slice(RESOLVED_SECTION_PREFIX.length);
        const { bodiesBySection, watchFiles } = getAll();
        for (const file of watchFiles) {
          if (file.startsWith(path.join(contentRoot, section) + path.sep)) this.addWatchFile(file);
        }
        return `export default ${JSON.stringify(bodiesBySection[section] ?? {})};\n`;
      }
    },
    handleHotUpdate(ctx) {
      const rel = path.relative(contentRoot, ctx.file);
      if (!rel || rel.startsWith('..') || path.isAbsolute(rel)) return;
      cached = null;
      const section = rel.split(path.sep)[0];
      const mods = [
        ctx.server.moduleGraph.getModuleById(RESOLVED_INDEX),
        ctx.server.moduleGraph.getModuleById(RESOLVED_SECTION_PREFIX + section),
      ].filter((m): m is NonNullable<typeof m> => !!m);
      for (const mod of mods) ctx.server.moduleGraph.invalidateModule(mod);
      ctx.server.ws.send({ type: 'full-reload' });
      return [];
    },
  };
}

// VITE_BASE lets the same build run on GitHub Pages (/<repo>/) or Cloudflare Pages (/).
export default defineConfig({
  base: process.env.VITE_BASE ?? './',
  plugins: [react(), contentSectionsPlugin()],
  server: { host: true },
  build: {
    // Section markdown chunks are several MB by design; 25 MiB is the Cloudflare cap.
    chunkSizeWarningLimit: 20_000,
    modulePreload: {
      resolveDependencies(filename, deps) {
        // Do not preload every section's answers on first paint.
        return deps.filter(d => !d.includes('virtual_content-section'));
      },
    },
  },
});
