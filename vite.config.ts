import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';

const root = path.dirname(fileURLToPath(import.meta.url));
const contentRoot = path.join(root, 'content');

const MANIFEST_ID = 'virtual:content-manifest';
const SECTION_PREFIX = 'virtual:content-section:';
const RESOLVED_MANIFEST = '\0' + MANIFEST_ID;
const RESOLVED_SECTION_PREFIX = '\0' + SECTION_PREFIX;

function listSections(): string[] {
  return fs.readdirSync(contentRoot, { withFileTypes: true })
    .filter(d => d.isDirectory())
    .map(d => d.name)
    .sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
}

function collectMarkdown(section: string): Record<string, string> {
  const sectionDir = path.join(contentRoot, section);
  const out: Record<string, string> = {};
  for (const topic of fs.readdirSync(sectionDir, { withFileTypes: true }).filter(d => d.isDirectory())) {
    const topicDir = path.join(sectionDir, topic.name);
    for (const name of fs.readdirSync(topicDir).filter(n => /^q.*\.md$/i.test(n))) {
      const key = `/content/${section}/${topic.name}/${name}`;
      out[key] = fs.readFileSync(path.join(topicDir, name), 'utf8');
    }
  }
  return out;
}

/** One JS module per content/<section>/ so Cloudflare's 25 MiB asset cap is not hit. */
function contentSectionsPlugin(): Plugin {
  return {
    name: 'content-sections',
    resolveId(id) {
      if (id === MANIFEST_ID) return RESOLVED_MANIFEST;
      if (id.startsWith(SECTION_PREFIX)) return '\0' + id;
    },
    load(id) {
      if (id === RESOLVED_MANIFEST) {
        const lines = listSections().map(s =>
          `  ${JSON.stringify(s)}: () => import(${JSON.stringify(SECTION_PREFIX + s)}),`,
        );
        return `export const loadSection = {\n${lines.join('\n')}\n};\n`;
      }
      if (id.startsWith(RESOLVED_SECTION_PREFIX)) {
        const section = id.slice(RESOLVED_SECTION_PREFIX.length);
        const files = collectMarkdown(section);
        for (const key of Object.keys(files)) {
          this.addWatchFile(path.join(contentRoot, ...key.split('/').slice(2)));
        }
        return `export default ${JSON.stringify(files)};`;
      }
    },
    handleHotUpdate(ctx) {
      const rel = path.relative(contentRoot, ctx.file);
      if (!rel || rel.startsWith('..') || path.isAbsolute(rel)) return;
      const section = rel.split(path.sep)[0];
      const mod = ctx.server.moduleGraph.getModuleById(RESOLVED_SECTION_PREFIX + section);
      if (!mod) return;
      ctx.server.moduleGraph.invalidateModule(mod);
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
  },
});
