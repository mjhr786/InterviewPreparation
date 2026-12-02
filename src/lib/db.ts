import Dexie, { type EntityTable } from 'dexie';

export type Status = 'new' | 'learning' | 'confident';
export interface Progress { id: string; status: Status; bookmarked: boolean; views: number; lastViewedAt: number }
/** A user's edit of a shipped answer. baseHash = hash of the shipped body the edit was based on. */
export interface Edit { id: string; body: string; title?: string; baseHash: string; updatedAt: number }
export interface UserQuestion { id: string; sectionId: string; topicId: string; title: string; body: string; createdAt: number }
export interface KV { key: string; value: unknown }

class AppDB extends Dexie {
  progress!: EntityTable<Progress, 'id'>;
  edits!: EntityTable<Edit, 'id'>;
  userQuestions!: EntityTable<UserQuestion, 'id'>;
  kv!: EntityTable<KV, 'key'>;
  constructor() {
    super('interview-prep');
    this.version(1).stores({
      progress: 'id,status,bookmarked,lastViewedAt',
      edits: 'id',
      userQuestions: 'id,sectionId,topicId',
      kv: 'key',
    });
  }
}
export const db = new AppDB();

export async function kvGet<T>(key: string): Promise<T | undefined> {
  return (await db.kv.get(key))?.value as T | undefined;
}
export const kvSet = (key: string, value: unknown) => db.kv.put({ key, value });

export async function setStatus(id: string, status: Status) {
  const p = await db.progress.get(id);
  await db.progress.put({ bookmarked: false, views: 0, lastViewedAt: Date.now(), ...p, id, status });
}
export async function toggleBookmark(id: string) {
  const p = await db.progress.get(id);
  await db.progress.put({ status: 'new', views: 0, lastViewedAt: Date.now(), ...p, id, bookmarked: !p?.bookmarked });
}
export async function recordView(id: string) {
  const p = await db.progress.get(id);
  await db.progress.put({ status: 'new', bookmarked: false, ...p, id, views: (p?.views ?? 0) + 1, lastViewedAt: Date.now() });
}

/** FNV-1a, used to detect that a shipped answer changed after the user edited it. */
export function hash(s: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(16);
}

export async function exportBackup() {
  const [progress, edits, userQuestions, kv] = await Promise.all([
    db.progress.toArray(), db.edits.toArray(), db.userQuestions.toArray(), db.kv.toArray(),
  ]);
  return { app: 'interview-prep', version: 1, exportedAt: new Date().toISOString(), progress, edits, userQuestions, kv };
}
export async function importBackup(data: Awaited<ReturnType<typeof exportBackup>>) {
  if (data?.app !== 'interview-prep') throw new Error('Not an interview-prep backup file');
  await db.transaction('rw', db.progress, db.edits, db.userQuestions, db.kv, async () => {
    await Promise.all([db.progress.clear(), db.edits.clear(), db.userQuestions.clear(), db.kv.clear()]);
    await db.progress.bulkPut(data.progress ?? []);
    await db.edits.bulkPut(data.edits ?? []);
    await db.userQuestions.bulkPut(data.userQuestions ?? []);
    await db.kv.bulkPut(data.kv ?? []);
  });
}
