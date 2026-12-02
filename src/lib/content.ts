import { useEffect, useMemo, useState } from 'react';
import { useLiveQuery } from 'dexie-react-hooks';
import MiniSearch from 'minisearch';
import { loadSection } from 'virtual:content-manifest';
import { parseMarkdown } from './frontmatter';
import { db, hash } from './db';
import type { Question, QuestionMeta, SectionInfo, Topic } from './types';

const topicFiles = import.meta.glob('/content/*/*/_topic.json', { import: 'default', eager: true }) as Record<string, Topic>;
const sectionFiles = import.meta.glob('/content/*/_section.json', { import: 'default', eager: true }) as Record<string, SectionInfo>;

export interface TopicNode extends Topic { questions: Question[] }
export interface SectionNode extends SectionInfo { topics: TopicNode[] }
export interface Library {
  sections: SectionNode[];
  byId: Map<string, Question>;
  flat: Map<string, Question[]>; // sectionId -> questions in reading order
}

function buildStatic(mdFiles: Record<string, string>): SectionNode[] {
  const sections = new Map<string, SectionNode>();
  for (const [p, s] of Object.entries(sectionFiles)) sections.set(p.split('/')[2], { ...s, topics: [] });
  const topics = new Map<string, TopicNode>();
  for (const [p, t] of Object.entries(topicFiles)) {
    const [, , sId, tDir] = p.split('/');
    const node: TopicNode = { ...t, questions: [] };
    topics.set(`${sId}/${tDir}`, node);
    sections.get(sId)?.topics.push(node);
  }
  for (const [p, raw] of Object.entries(mdFiles)) {
    const [, , sId, tDir] = p.split('/');
    const { data, body } = parseMarkdown<QuestionMeta>(raw);
    topics.get(`${sId}/${tDir}`)?.questions.push({ ...data, sectionId: sId, topicId: tDir, body: body.trim() });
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

export function ensureLibrary(): Promise<void> {
  if (!loadPromise) {
    loadPromise = Promise.all(Object.values(loadSection).map(load => load())).then(parts => {
      const mdFiles = Object.assign({}, ...parts.map(p => p.default)) as Record<string, string>;
      install(buildStatic(mdFiles));
    }).catch(err => {
      loadPromise = null;
      throw err;
    });
  }
  return loadPromise;
}

export const shippedBody = (id: string) => staticById.get(id)?.body ?? '';
export const shippedTitle = (id: string) => staticById.get(id)?.title ?? '';

function mergeLibrary(edits: { id: string; body: string; title?: string }[] | undefined, mine: { id: string; title: string; body: string; sectionId: string; topicId: string; createdAt: number }[] | undefined): Library {
  const editMap = new Map((edits ?? []).map(e => [e.id, e]));
  const sections: SectionNode[] = staticSections.map(s => ({
    ...s,
    topics: s.topics.map(t => ({
      ...t,
      questions: t.questions.map(q => {
        const e = editMap.get(q.id);
        return e ? { ...q, body: e.body, title: e.title ?? q.title } : q;
      }),
    })),
  }));
  for (const u of [...(mine ?? [])].sort((a, b) => a.createdAt - b.createdAt)) {
    const t = sections.find(s => s.id === u.sectionId)?.topics.find(t => t.id === u.topicId);
    t?.questions.push({
      id: u.id, number: 0, title: u.title, order: 9999, sectionId: u.sectionId, topicId: u.topicId,
      body: u.body, status: 'done', tags: ['mine'],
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

/** Static content + the user's local edits + the user's own questions. Null until markdown chunks load. */
export function useLibrary(): Library | null {
  const [ready, setReady] = useState(staticSections.length > 0);
  const edits = useLiveQuery(() => db.edits.toArray(), []);
  const mine = useLiveQuery(() => db.userQuestions.toArray(), []);
  useEffect(() => {
    void ensureLibrary().then(() => setReady(true));
  }, []);
  return useMemo(() => (ready ? mergeLibrary(edits, mine) : null), [edits, mine, ready]);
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
      return { id: q.id, title: q.title, body: c.body, tags: (q.tags ?? []).join(' ') };
    }));
    return (term: string): Question[] =>
      ms.search(term).slice(0, 40).map(r => lib.byId.get(r.id as string)!).filter(Boolean);
  }, [lib]);
}

export { hash };
