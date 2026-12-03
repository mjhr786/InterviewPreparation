/** Converts a markdown answer into sentences that sound natural when read by a speech engine. */

export type SpokenKind = 'title' | 'heading' | 'code' | 'text';

export interface SpokenChunk {
  /** Text sent to the speech engine. */
  spoken: string;
  /** On-screen text used to find this chunk in the rendered answer. Empty for code blocks. */
  needle: string;
  kind: SpokenKind;
  /** Silence after this chunk, in milliseconds, before the next one starts. */
  pauseAfter: number;
}

/** Pause lengths at 1×. The player scales them with speech rate. */
export const PAUSE = {
  title: 520,
  heading: 640,
  leadin: 420,
  sentence: 280,
  comma: 90,
  code: 420,
} as const;

const CODE_MARK = '\u0001CODE\u0001';
const H_OPEN = '\u0002';
const H_CLOSE = '\u0003';
const LEAD_OPEN = '\u0004';
const LEAD_CLOSE = '\u0005';
const CODE_SPOKEN = 'A code example is shown on screen.';

const ABBREV = /\b(?:e\.g|i\.e|etc|vs|cf|al|mr|mrs|ms|dr|prof|inc|ltd|jr|sr|u\.s|u\.k|n\.b|q)\.$/i;

/** All-caps tokens engines spell letter-by-letter; speak these as words instead. */
const SAY_AS_WORD: Record<string, string> = {
  JSON: 'json', BSON: 'bson', YAML: 'yaml', LINQ: 'link', GUID: 'guid', UUID: 'uuid',
  CRUD: 'crud', REST: 'rest', SOAP: 'soap', ASCII: 'askee', AJAX: 'ajax',
  SOLID: 'solid', ACID: 'acid', SAGA: 'saga', FIFO: 'fifo', LIFO: 'lifo',
  NUGET: 'nugget', REDIS: 'redis', KAFKA: 'kafka', GRPC: 'grpc', OWIN: 'owen',
  SWAGGER: 'swagger', DOCKER: 'docker',
};

function sayAsWords(s: string): string {
  return s.replace(/\b[A-Z]{2,}\b/g, tok => SAY_AS_WORD[tok] ?? tok);
}

function pronounce(s: string): string {
  return sayAsWords(s
    .replace(/=>/g, ' returns ')
    // Pipeline arrows: pause, do not say "arrow" or "to".
    .replace(/\s*(?:→|←|⇒|⟶|➜|➡|↦|⇢|->)\s*/g, ', ')
    .replace(/!=/g, ' not equals ')
    .replace(/==/g, ' equals ')
    .replace(/&&/g, ' and ')
    .replace(/\|\|/g, ' or ')
    .replace(/<([A-Za-z,\s]+)>/g, ' of $1 ')
    .replace(/C#/g, 'C sharp')
    .replace(/ASP\.NET/g, 'asp dot net')
    .replace(/\.NET/g, 'dot net')
    .replace(/\(\s*\)/g, ''))
    // Read parenthetical asides and brackets as a paused clause, not "open parenthesis".
    .replace(/\s*\(([^)]{1,120})\)/g, ', $1,')
    .replace(/\s*\[([^\]]{1,80})\]/g, ', $1,')
    .replace(/\s*\{([^}]{0,80})\}/g, ', $1,')
    .replace(/(?<=[A-Za-z])\s*&\s*(?=[A-Za-z])/g, ' and ')
    .replace(/(?<=[A-Za-z])\/(?=[A-Za-z])/g, ' or ')
    .replace(/,\s*,+/g, ',')
    .replace(/[ \t]+/g, ' ')
    .replace(/ ?,/g, ',')
    .trim();
}

/** Markdown → visible prose, with sentinels for headings, lead-ins, and fenced code. */
function stripToVisible(md: string): string {
  let t = md.replace(/\r\n/g, '\n');
  t = t.replace(/```[\s\S]*?```/g, `\n${CODE_MARK}\n`);
  t = t
    .split('\n')
    .filter(l => !/^\s*\|?[\s:-]+\|[\s|:-]*$/.test(l))
    .map(l => (/^\s*\|.*\|\s*$/.test(l) ? l.replace(/^\s*\||\|\s*$/g, '').split('|').map(c => c.trim()).join(', ') + '.' : l))
    .join('\n');
  t = t
    .replace(/^#{1,6}\s*(.+)$/gm, `${H_OPEN}$1.${H_CLOSE}`)
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    // List markers before emphasis. Otherwise "* **Controllers**" is parsed as
    // italic around a space and TTS reads a leftover asterisk.
    .replace(/^\s*[-*+]\s+/gm, '')
    .replace(/^\s*\d+\.\s+/gm, '')
    .replace(/^>\s?/gm, '')
    // Bold term at the start of a line: pause after "Controllers" before the definition.
    .replace(/^(\*\*|__)(.+?)\1:\s+/gm, `${LEAD_OPEN}$2:${LEAD_CLOSE} `)
    .replace(/^(\*\*|__)(.+?)\1\s+(?=[a-z])/gm, `${LEAD_OPEN}$2${LEAD_CLOSE} `)
    .replace(/(\*\*|__|\*|_)(.+?)\1/g, '$2')
    .replace(/[ \t]+/g, ' ');
  return t;
}

function splitSentences(p: string): string[] {
  const out: string[] = [];
  let buf = '';
  for (let i = 0; i < p.length; i++) {
    buf += p[i];
    const ch = p[i];
    const next = p[i + 1];
    const atBreak = !next || /\s/.test(next);
    if (!atBreak) continue;
    if (ch === '.' || ch === '!' || ch === '?') {
      if (ch === '.' && ABBREV.test(buf)) continue;
      out.push(buf.trim());
      buf = '';
      while (i + 1 < p.length && /\s/.test(p[i + 1])) i++;
    } else if (ch === ':' && buf.length <= 90) {
      out.push(buf.trim());
      buf = '';
      while (i + 1 < p.length && /\s/.test(p[i + 1])) i++;
    }
  }
  if (buf.trim()) out.push(buf.trim());
  return out.filter(s => s && !/^[.\s]+$/.test(s));
}

/** Commas, semicolons, and arrows become phrase boundaries so the engine actually pauses. */
function splitPhrases(s: string): string[] {
  return s
    .split(/(?<=[;,])\s+|\s*(?:→|←|⇒|⟶|➜|➡|↦|⇢|->)\s*/)
    .map(x => x.trim())
    .filter(Boolean);
}

function emitPiece(s: string, kind: SpokenKind, chunks: SpokenChunk[], pauseAfter: number) {
  while (pronounce(s).length > 220 && s.length > 40) {
    const comma = s.lastIndexOf(',', 200);
    let cut = comma > 80 ? comma + 1 : s.lastIndexOf(' ', 200);
    if (cut <= 40) cut = Math.min(200, s.length);
    if (cut >= s.length) break;
    const piece = s.slice(0, cut).trim();
    const spoken = pronounce(piece);
    if (spoken) chunks.push({ spoken, needle: piece, kind, pauseAfter: PAUSE.comma });
    s = s.slice(cut).trim();
  }
  const spoken = pronounce(s);
  if (spoken) chunks.push({ spoken, needle: s, kind, pauseAfter });
}

function emitSentence(s: string, kind: SpokenKind, chunks: SpokenChunk[], pauseAfter: number) {
  const phrases = kind === 'code' ? [s] : splitPhrases(s);
  phrases.forEach((piece, i) => {
    emitPiece(piece, kind, chunks, i === phrases.length - 1 ? pauseAfter : PAUSE.comma);
  });
}

function pauseFor(kind: SpokenKind): number {
  if (kind === 'title') return PAUSE.title;
  if (kind === 'heading') return PAUSE.heading;
  if (kind === 'code') return PAUSE.code;
  return PAUSE.sentence;
}

function emitParagraph(p: string, kind: SpokenKind, chunks: SpokenChunk[]) {
  if (p.startsWith(LEAD_OPEN)) {
    const end = p.indexOf(LEAD_CLOSE);
    if (end > 0) {
      const lead = p.slice(LEAD_OPEN.length, end);
      const rest = p.slice(end + LEAD_CLOSE.length).trim();
      if (lead) emitSentence(lead, 'text', chunks, PAUSE.leadin);
      if (rest) emitParagraph(rest, kind, chunks);
      return;
    }
  }
  for (const s of splitSentences(p)) emitSentence(s, kind, chunks, pauseFor(kind));
}

function unwrapHeading(p: string): { text: string; kind: SpokenKind } {
  if (p.startsWith(H_OPEN) && p.endsWith(H_CLOSE)) {
    return { text: p.slice(H_OPEN.length, p.length - H_CLOSE.length), kind: 'heading' };
  }
  return { text: p.replaceAll(H_OPEN, '').replaceAll(H_CLOSE, ''), kind: 'text' };
}

export function toSpokenChunks(title: string, md: string): SpokenChunk[] {
  const chunks: SpokenChunk[] = [];
  const visible = stripToVisible(md);
  const paragraphs = `${title}\n${visible}`.split(/\n+/).map(s => s.trim()).filter(Boolean);
  let isTitle = true;
  for (const p of paragraphs) {
    if (isTitle) {
      isTitle = false;
      emitParagraph(p, 'title', chunks);
      continue;
    }
    const parts = p.split(CODE_MARK);
    parts.forEach((part, i) => {
      const trimmed = part.trim();
      if (trimmed) {
        const { text, kind } = unwrapHeading(trimmed);
        if (text) emitParagraph(text, kind, chunks);
      }
      if (i < parts.length - 1) chunks.push({ spoken: CODE_SPOKEN, needle: '', kind: 'code', pauseAfter: PAUSE.code });
    });
  }
  return chunks;
}

export function toSpokenSentences(title: string, md: string): string[] {
  return toSpokenChunks(title, md).map(c => c.spoken);
}
