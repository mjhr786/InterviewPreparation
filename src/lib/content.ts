import { useEffect, useMemo, useState } from 'react';
import { useLiveQuery } from 'dexie-react-hooks';
import MiniSearch from 'minisearch';
import { loadSection } from 'virtual:content-manifest';
import { db, hash } from './db';
import type { IndexQuestion, Question, SectionInfo, Topic } from './types';

const topicFiles = import.meta.glob('/content/*/*/_topic.json', { import: 'default', eager: true }) as Record<string, Topic>;
const sectionFiles = import.meta.glob('/content/*/_section.json', { import: 'default', eager: true }) as Record<string, SectionInfo>;

export interface TopicNode extends Topic { questions: Question[] }
export interface SectionNode extends SectionInfo { topics: TopicNode[] }
export interface Library {
  sections: SectionNode[];
  byId: Map<string, Question>;
  flat: Map<string, Question[]>; // sectionId -> questions in reading order
}

const bodies = new Map<string, string>();
const excerpts = new Map<string, string>();
const loadedSections = new Set<string>();
const pendingSections = new Map<string, Promise<void>>();
const listeners = new Set<() => void>();

function notify() {
  for (const l of listeners) l();
}

function hashSectionId(): string | undefined {
  if (typeof location === 'undefined') return;
  const m = location.hash.replace(/^#/, '').match(/^\/s\/([^/]+)/);
  return m?.[1];
}

function buildStatic(questions: IndexQuestion[]): SectionNode[] {
  const sections = new Map<string, SectionNode>();
  for (const [p, s] of Object.entries(sectionFiles)) sections.set(p.split('/')[2], { ...s, topics: [] });
  const topics = new Map<string, TopicNode>();
  for (const [p, t] of Object.entries(topicFiles)) {
    const [, , sId, tDir] = p.split('/');
    const node: TopicNode = { ...t, questions: [] };
    topics.set(`${sId}/${tDir}`, node);
    sections.get(sId)?.topics.push(node);
  }
  for (const q of questions) {
    excerpts.set(q.id, q.excerpt);
    topics.get(`${q.sectionId}/${q.topicId}`)?.questions.push({
      id: q.id,
      number: q.number,
      title: q.title,
      order: q.order,
      aliasOf: q.aliasOf,
      difficulty: q.difficulty,
      tags: q.tags,
      status: q.status,
      reviewed: q.reviewed,
      sectionId: q.sectionId,
      topicId: q.topicId,
      body: '',
      hasBody: q.hasBody,
    });
  }
  const out = [...sections.values()].sort((a, b) => a.order - b.order);
  for (const s of out) {
    s.topics.sort((a, b) => a.order - b.order);
    s.topics.forEach(t => t.questions.sort((a, b) => a.order - b.order));
  }
  return out;
}

let staticSections: SectionNode[] = [];
const staticById = new Map<string, Question>();
let loadPromise: Promise<void> | null = null;

function install(sections: SectionNode[]) {
  staticSections = sections;
  staticById.clear();
  sections.forEach(s => s.topics.forEach(t => t.questions.forEach(q => staticById.set(q.id, q))));
}

/** Download and parse one section's answer markdown. Safe to call repeatedly. */
export function ensureSectionBodies(sectionId: string): Promise<void> {
  if (loadedSections.has(sectionId)) return Promise.resolve();
  const existing = pendingSections.get(sectionId);
  if (existing) return existing;
  const loader = loadSection[sectionId];
  if (!loader) return Promise.resolve();
  const pending = loader().then(mod => {
    for (const [id, body] of Object.entries(mod.default)) bodies.set(id, body);
    loadedSections.add(sectionId);
    pendingSections.delete(sectionId);
    notify();
  }).catch((err: unknown) => {
    pendingSections.delete(sectionId);
    throw err;
  });
  pendingSections.set(sectionId, pending);
  return pending;
}

export function ensureLibrary(): Promise<void> {
  if (!loadPromise) {
    const sid = hashSectionId();
    if (sid) void ensureSectionBodies(sid);
    loadPromise = import('virtual:content-index').then(mod => {
      excerpts.clear();
      install(buildStatic(mod.questions));
    }).catch(err => {
      loadPromise = null;
      throw err;
    });
  }
  return loadPromise;
}

export const shippedBody = (id: string) => bodies.get(id) ?? staticById.get(id)?.body ?? '';
export const shippedTitle = (id: string) => staticById.get(id)?.title ?? '';

function mergeLibrary(edits: { id: string; body: string; title?: string }[] | undefined, mine: { id: string; title: string; body: string; sectionId: string; topicId: string; createdAt: number }[] | undefined): Library {
  const editMap = new Map((edits ?? []).map(e => [e.id, e]));
  const sections: SectionNode[] = staticSections.map(s => ({
    ...s,
    topics: s.topics.map(t => ({
      ...t,
      questions: t.questions.map(q => {
        const e = editMap.get(q.id);
        const shipped = bodies.get(q.id) ?? '';
        if (e) return { ...q, body: e.body, title: e.title ?? q.title, hasBody: true };
        return shipped ? { ...q, body: shipped } : q;
      }),
    })),
  }));
  for (const u of [...(mine ?? [])].sort((a, b) => a.createdAt - b.createdAt)) {
    const t = sections.find(s => s.id === u.sectionId)?.topics.find(t => t.id === u.topicId);
    t?.questions.push({
      id: u.id, number: 0, title: u.title, order: 9999, sectionId: u.sectionId, topicId: u.topicId,
      body: u.body, hasBody: true, status: 'done', tags: ['mine'],
    });
  }
  const byId = new Map<string, Question>();
  const flat = new Map<string, Question[]>();
  for (const s of sections) {
    const list: Question[] = [];
    s.topics.forEach(t => t.questions.forEach(q => { byId.set(q.id, q); list.push(q); }));
    flat.set(s.id, list);
  }
  return { sections, byId, flat };
}

/** Static metadata + local edits. Answer bodies load per section after first paint. */
export function useLibrary(): Library | null {
  const [ready, setReady] = useState(staticSections.length > 0);
  const [gen, setGen] = useState(0);
  const edits = useLiveQuery(() => db.edits.toArray(), []);
  const mine = useLiveQuery(() => db.userQuestions.toArray(), []);
  useEffect(() => {
    const on = () => setGen(g => g + 1);
    listeners.add(on);
    void ensureLibrary().then(() => setReady(true));
    return () => { listeners.delete(on); };
  }, []);
  return useMemo(() => (ready ? mergeLibrary(edits, mine) : null), [edits, mine, ready, gen]);
}

/** The question whose answer should be shown/edited (follows duplicate aliases). */
export const canonical = (lib: Library, q: Question): Question =>
  (q.aliasOf && lib.byId.get(q.aliasOf)) || q;

export const displayNumber = (q: Question) => (q.number ? `Q${q.number}` : '★');

export function useSearch(lib: Library) {
  return useMemo(() => {
    const ms = new MiniSearch<{ id: string; title: string; body: string; tags: string }>({
      fields: ['title', 'body', 'tags'],
      storeFields: ['id'],
      searchOptions: { prefix: true, fuzzy: 0.15, boost: { title: 3, tags: 2 } },
    });
    ms.addAll([...lib.byId.values()].map(q => {
      const c = canonical(lib, q);
      const excerpt = excerpts.get(c.id);
      const body = excerpt || (c.body ? c.body.slice(0, 180) : '');
      return { id: q.id, title: q.title, body, tags: (q.tags ?? []).join(' ') };
    }));
    return (term: string): Question[] =>
      ms.search(term).slice(0, 40).map(r => lib.byId.get(r.id as string)!).filter(Boolean);
  }, [lib]);
}

export { hash };
