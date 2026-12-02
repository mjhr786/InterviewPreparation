import { parse, stringify } from 'yaml';

/** Splits a markdown file into YAML frontmatter + body. Works in browser and Node. */
export function parseMarkdown<T = Record<string, unknown>>(raw: string): { data: T; body: string } {
  const text = raw.replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
  const m = /^---\n([\s\S]*?)\n---\n?([\s\S]*)$/.exec(text);
  if (!m) return { data: {} as T, body: text };
  return { data: (parse(m[1]) ?? {}) as T, body: m[2].replace(/^\n+/, '') };
}

export function stringifyMarkdown(data: object, body: string): string {
  return `---\n${stringify(data, { lineWidth: 0 }).trimEnd()}\n---\n\n${body.trim()}\n`;
}
