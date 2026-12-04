import { Link } from 'react-router-dom';
import { useLiveQuery } from 'dexie-react-hooks';
import { canonical, displayNumber, type Library } from '../lib/content';
import { db, kvGet } from '../lib/db';

export function Home({ lib }: { lib: Library }) {
  const resume = useLiveQuery(() => kvGet<{ sectionId: string; qid: string }>('resume'), []);
  const progress = useLiveQuery(() => db.progress.toArray(), []) ?? [];
  const pmap = new Map(progress.map(p => [p.id, p]));
  const rq = resume ? lib.byId.get(resume.qid) : undefined;
  const learning = progress.filter(p => p.status === 'learning').length;

  return (
    <div>
      <h1>Interview Prep</h1>
      {rq && resume && (
        <Link to={`/s/${resume.sectionId}/q/${rq.id}`} className="continue">
          <small>Continue where you left off</small>
          <strong>{displayNumber(rq)} {rq.title}</strong>
        </Link>
      )}
      <div className="cards">
        {lib.sections.map(s => {
          const qs = (lib.flat.get(s.id) ?? []).filter(q => !q.aliasOf);
          const answered = qs.filter(q => q.hasBody || q.body).length;
          const conf = qs.filter(q => pmap.get(canonical(lib, q).id)?.status === 'confident').length;
          return (
            <Link key={s.id} to={`/s/${s.id}`} className="section-card">
              <h2>{s.title}</h2>
              <p>{s.description}</p>
              <progress value={conf} max={Math.max(qs.length, 1)} />
              <small>{conf} confident · {answered}/{qs.length} answers written · {s.topics.length} topics</small>
            </Link>
          );
        })}
      </div>
      {learning > 0 && <p className="hint">{learning} question(s) marked “Learning”. <Link to="/bookmarks">Review them</Link></p>}
    </div>
  );
}
