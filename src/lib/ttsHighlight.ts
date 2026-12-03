import type { SpokenChunk } from './spoken';

const SKIP_SELECTOR = 'nav, .toolbar, .pager, .crumbs, .hint, .notice, .player, script, style';

/** Collapse punctuation so spoken needles can match rendered DOM text. */
export function normalizeMatchText(s: string): string {
  return s.replace(/[^A-Za-z0-9]+/g, ' ').toLowerCase().trim().replace(/\s+/g, ' ');
}

export type TtsHit =
  | { type: 'element'; el: HTMLElement }
  | { type: 'parts'; parts: { node: Text; start: number; end: number }[] };

interface MapPt {
  node: Text;
  offset: number;
  synthetic?: boolean;
}

function isSkipped(el: Element | null): boolean {
  return !el || !!el.closest(SKIP_SELECTOR);
}

function buildIndex(root: HTMLElement): { haystack: string; map: MapPt[] } {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode(n) {
      const el = (n as Text).parentElement;
      if (!el || isSkipped(el) || el.closest('pre')) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    },
  });
  let haystack = '';
  const map: MapPt[] = [];
  let node: Text | null;
  while ((node = walker.nextNode() as Text | null)) {
    const raw = node.data;
    if (!raw) continue;
    for (let i = 0; i < raw.length; i++) {
      const ch = raw[i];
      if (/[A-Za-z0-9]/.test(ch)) {
        haystack += ch.toLowerCase();
        map.push({ node, offset: i });
      } else if (haystack.length && haystack[haystack.length - 1] !== ' ') {
        haystack += ' ';
        map.push({ node, offset: i, synthetic: true });
      }
    }
    if (haystack.length && haystack[haystack.length - 1] !== ' ') {
      haystack += ' ';
      map.push({ node, offset: raw.length, synthetic: true });
    }
  }
  return { haystack: haystack.trimEnd(), map: map.slice(0, haystack.trimEnd().length) };
}

function needleVariants(needle: string): string[] {
  const n = needle.trim();
  if (!n) return [];
  const out: string[] = [];
  const seen = new Set<string>();
  const add = (s: string) => {
    const k = normalizeMatchText(s);
    if (k && !seen.has(k)) { seen.add(k); out.push(k); }
  };
  add(n);
  add(n.replace(/[.\s]+$/, ''));
  const words = normalizeMatchText(n).split(' ').filter(Boolean);
  if (words.length > 10) {
    add(words.slice(0, 10).join(' '));
    add(words.slice(-10).join(' '));
  }
  return out;
}

function partsFromMatch(map: MapPt[], start: number, end: number): { node: Text; start: number; end: number }[] {
  const parts: { node: Text; start: number; end: number }[] = [];
  for (let i = start; i < end && i < map.length; i++) {
    const pt = map[i];
    if (pt.synthetic) continue;
    const last = parts[parts.length - 1];
    if (last && last.node === pt.node) last.end = Math.max(last.end, pt.offset + 1);
    else parts.push({ node: pt.node, start: pt.offset, end: pt.offset + 1 });
  }
  return parts;
}

export function locateChunk(root: HTMLElement, chunks: SpokenChunk[], idx: number): TtsHit | null {
  if (!chunks.length) return null;
  const { haystack, map } = buildIndex(root);
  const pres = [...root.querySelectorAll('pre')];
  let codeI = 0;
  let cursor = 0;
  let hit: TtsHit | null = null;
  const n = Math.max(0, Math.min(idx, chunks.length - 1));

  for (let i = 0; i <= n; i++) {
    const chunk = chunks[i];
    if (chunk.kind === 'code') {
      const pre = pres[codeI++];
      if (i === n && pre) hit = { type: 'element', el: pre };
      continue;
    }
    let found: { start: number; end: number } | null = null;
    for (const v of needleVariants(chunk.needle)) {
      const at = haystack.indexOf(v, cursor);
      if (at >= 0) { found = { start: at, end: at + v.length }; break; }
    }
    if (!found) continue;
    cursor = found.end;
    if (i !== n) continue;

    const parts = partsFromMatch(map, found.start, found.end);
    if (chunk.kind === 'title' || chunk.kind === 'heading') {
      const el = parts[0]?.node.parentElement?.closest('h1, h2, h3, h4, h5, h6, summary');
      if (el instanceof HTMLElement) {
        hit = { type: 'element', el };
        continue;
      }
    }
    hit = parts.length ? { type: 'parts', parts } : null;
  }
  return hit;
}

let marks: HTMLElement[] = [];
let classed: HTMLElement[] = [];

function unwrap(mark: HTMLElement) {
  const parent = mark.parentNode;
  if (!parent) return;
  while (mark.firstChild) parent.insertBefore(mark.firstChild, mark);
  parent.removeChild(mark);
  if (parent instanceof HTMLElement) parent.normalize();
}

export function clearTtsHighlight() {
  for (const m of marks) unwrap(m);
  for (const el of classed) el.classList.remove('tts-hl', 'tts-code');
  marks = [];
  classed = [];
}

function wrapPortion(node: Text, start: number, end: number): HTMLElement | null {
  const text = node.data;
  const safeStart = Math.max(0, start);
  const safeEnd = Math.min(end, text.length);
  if (safeStart >= safeEnd) return null;
  const parent = node.parentNode;
  if (!parent) return null;
  const mark = document.createElement('mark');
  mark.className = 'tts-hl';
  mark.setAttribute('data-tts', '1');
  mark.textContent = text.slice(safeStart, safeEnd);
  const after = text.slice(safeEnd);
  node.data = text.slice(0, safeStart);
  parent.insertBefore(mark, node.nextSibling);
  if (after) parent.insertBefore(document.createTextNode(after), mark.nextSibling);
  if (!node.data) parent.removeChild(node);
  return mark;
}

export function applyTtsHighlight(hit: TtsHit | null): HTMLElement | null {
  clearTtsHighlight();
  if (!hit) return null;
  if (hit.type === 'element') {
    hit.el.classList.add('tts-hl');
    if (hit.el.tagName === 'PRE') hit.el.classList.add('tts-code');
    classed = [hit.el];
    hit.el.closest('details')?.setAttribute('open', '');
    return hit.el;
  }
  const made: HTMLElement[] = [];
  for (const p of [...hit.parts].reverse()) {
    const m = wrapPortion(p.node, p.start, p.end);
    if (m) made.push(m);
  }
  marks = made.reverse();
  const first = marks[0];
  first?.closest('details')?.setAttribute('open', '');
  return first ?? null;
}

export function followTts(el: HTMLElement | null) {
  if (!el) return;
  const header = document.querySelector('.topbar')?.getBoundingClientRect().height ?? 56;
  const player = document.querySelector('.player')?.getBoundingClientRect().height ?? 0;
  const rect = el.getBoundingClientRect();
  const topBound = header + 12;
  const bottomBound = window.innerHeight - player - 12;
  if (rect.top >= topBound && rect.bottom <= bottomBound && rect.height > 0) return;
  const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  el.scrollIntoView({ block: 'center', inline: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
}
