import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useLiveQuery } from 'dexie-react-hooks';
import { canonical, displayNumber, type Library } from '../lib/content';
import { db, exportBackup, importBackup } from '../lib/db';

export function SectionPage({ lib }: { lib: Library }) {
  const { sectionId } = useParams();
  const s = lib.sections.find(x => x.id === sectionId);
  const progress = useLiveQuery(() => db.progress.toArray(), []) ?? [];
  const pmap = new Map(progress.map(p => [p.id, p]));
  if (!s) return <p>Section not found.</p>;
  const first = lib.flat.get(s.id)?.[0];
  return (
    <div>
      <h1>{s.title}</h1>
      <p>{s.description}</p>
      {first && <Link className="btn primary" to={`/s/${s.id}/q/${first.id}`}>Start from the beginning</Link>}
      {s.topics.map(t => {
        const real = t.questions.filter(q => !q.aliasOf);
        const conf = real.filter(q => pmap.get(q.id)?.status === 'confident').length;
        return (
          <section key={t.id} className="topic-block">
            <h2>{t.title} <small>{conf}/{real.length} confident</small></h2>
            <ol className="qlist">
              {t.questions.map(q => (
                <li key={q.id}>
                  <Link to={`/s/${s.id}/q/${q.id}`}>
                    <i className={'dot ' + (pmap.get(canonical(lib, q).id)?.status === 'confident' ? 'dot-confident' : pmap.get(canonical(lib, q).id)?.status === 'learning' ? 'dot-learning' : '')} />
                    <b>{displayNumber(q)}</b> {q.title}
                  </Link>
                </li>
              ))}
            </ol>
          </section>
        );
      })}
    </div>
  );
}

export function Bookmarks({ lib }: { lib: Library }) {
  const progress = useLiveQuery(() => db.progress.toArray(), []) ?? [];
  const [tab, setTab] = useState<'bookmarked' | 'learning'>('bookmarked');
  const ids = new Set(progress.filter(p => (tab === 'bookmarked' ? p.bookmarked : p.status === 'learning')).map(p => p.id));
  const items = [...lib.byId.values()].filter(q => ids.has(canonical(lib, q).id) && !q.aliasOf);
  return (
    <div>
      <h1>Review list</h1>
      <div className="seg">
        <button className={tab === 'bookmarked' ? 'on' : ''} onClick={() => setTab('bookmarked')}>★ Bookmarked</button>
        <button className={tab === 'learning' ? 'on' : ''} onClick={() => setTab('learning')}>Still learning</button>
      </div>
      {items.length === 0 && <p className="hint">Nothing here yet.</p>}
      <ol className="qlist">
        {items.map(q => <li key={q.id}><Link to={`/s/${q.sectionId}/q/${q.id}`}><b>{displayNumber(q)}</b> {q.title}</Link></li>)}
      </ol>
    </div>
  );
}

export function BackupPage() {
  const [msg, setMsg] = useState('');
  const doExport = async () => {
    const data = await exportBackup();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
    a.download = `interview-prep-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    setMsg(`Exported ${data.progress.length} progress records, ${data.edits.length} edits, ${data.userQuestions.length} added questions.`);
  };
  const doImport = async (f?: File) => {
    if (!f) return;
    if (!confirm('Importing replaces ALL progress, edits and added questions on this device. Continue?')) return;
    try { await importBackup(JSON.parse(await f.text())); setMsg('Backup restored.'); } catch (e) { setMsg('Import failed: ' + (e as Error).message); }
  };
  return (
    <div>
      <h1>Backup & restore</h1>
      <p>Your progress, edits and added questions live in this browser only. Browsers can clear that data, so export a backup now and then. A backup also moves your data between phone and computer.</p>
      <div className="toolbar">
        <button className="primary" onClick={doExport}>Export backup</button>
        <label className="btn">Import backup<input type="file" accept="application/json" hidden onChange={e => doImport(e.target.files?.[0])} /></label>
      </div>
      {msg && <div className="notice">{msg}</div>}
    </div>
  );
}
