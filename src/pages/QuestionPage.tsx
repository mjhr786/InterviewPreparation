import { useEffect, useMemo } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useLiveQuery } from 'dexie-react-hooks';
import { canonical, displayNumber, shippedBody, type Library } from '../lib/content';
import { db, hash, kvGet, kvSet, recordView, setStatus, toggleBookmark, type Status } from '../lib/db';
import { Markdown, splitSections } from '../components/Markdown';
import { toSpokenSentences } from '../lib/spoken';
import { pause, play, resume, speechSupported, useSpeech } from '../lib/speech';

const STATUSES: { v: Status; label: string }[] = [
  { v: 'new', label: 'New' }, { v: 'learning', label: 'Learning' }, { v: 'confident', label: 'Confident' },
];

export function QuestionPage({ lib }: { lib: Library }) {
  const { sectionId = '', qid = '' } = useParams();
  const nav = useNavigate();
  const q = lib.byId.get(qid);
  const c = q ? canonical(lib, q) : undefined;
  const sp = useSpeech();
  const progress = useLiveQuery(() => (c ? db.progress.get(c.id) : undefined), [c?.id]);
  const edit = useLiveQuery(() => (c ? db.edits.get(c.id) : undefined), [c?.id]);

  const list = lib.flat.get(sectionId) ?? [];
  const idx = list.findIndex(x => x.id === qid);
  const prev = idx > 0 ? list[idx - 1] : undefined;
  const next = idx >= 0 && idx < list.length - 1 ? list[idx + 1] : undefined;
  const sentences = useMemo(() => (q && c ? toSpokenSentences(`${displayNumber(q)}. ${q.title}`, c.body) : []), [q, c]);
  const hasAnswer = !!c?.body;

  // resume pointer + view count
  useEffect(() => {
    if (!q || !c) return;
    void kvSet('resume', { sectionId, qid });
    void recordView(c.id);
  }, [q?.id, c?.id, sectionId]);

  // auto-next playlist: start playing when we arrived here from a finished question
  const startListening = (from = 0) => {
    if (!q) return;
    play(q.id, `${displayNumber(q)} ${q.title}`, sentences, from, () => {
      if (localStorage.getItem('tts.autoNext') !== '1') return;
      const n = list.slice(idx + 1).find(x => canonical(lib, x).body);
      if (n) { sessionStorage.setItem('autoplay', n.id); nav(`/s/${sectionId}/q/${n.id}`); }
    });
  };
  useEffect(() => {
    if (q && sessionStorage.getItem('autoplay') === q.id) { sessionStorage.removeItem('autoplay'); startListening(0); }
  }, [q?.id]);

  // keyboard shortcuts
  useEffect(() => {
    if (!q || !c) return;
    const h = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      if (/INPUT|TEXTAREA|SELECT/.test(t.tagName) || e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key === 'j' && next) nav(`/s/${sectionId}/q/${next.id}`);
      else if (e.key === 'k' && prev) nav(`/s/${sectionId}/q/${prev.id}`);
      else if (e.key === 'm') void setStatus(c.id, progress?.status === 'confident' ? 'learning' : 'confident');
      else if (e.key === 'b') void toggleBookmark(c.id);
      else if (e.key === 'e') nav(`/edit/${q.id}`);
    };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  });

  if (!q || !c) return <p>Question not found. <Link to="/">Home</Link></p>;

  const topic = lib.sections.find(s => s.id === q.sectionId)?.topics.find(t => t.id === q.topicId);
  const isMine = c.id.startsWith('u-');
  const outdated = !!edit && !isMine && edit.baseHash !== hash(shippedBody(c.id));
  const isThis = sp.qid === q.id;

  const onListen = async () => {
    if (isThis && sp.playing) return pause();
    if (isThis) return resume();
    const saved = await kvGet<{ qid: string; idx: number }>('audio');
    startListening(saved?.qid === q.id ? saved.idx : 0);
  };

  return (
    <article>
      <div className="crumbs">{topic?.title} · {idx + 1} of {list.length}</div>
      <h1><span className="qnum">{displayNumber(q)}</span> {q.title}</h1>

      <div className="toolbar">
        <div className="seg" role="group" aria-label="Progress">
          {STATUSES.map(s => (
            <button key={s.v} className={(progress?.status ?? 'new') === s.v ? 'on ' + s.v : ''} onClick={() => setStatus(c.id, s.v)}>{s.label}</button>
          ))}
        </div>
        <button className={progress?.bookmarked ? 'on' : ''} onClick={() => toggleBookmark(c.id)}>{progress?.bookmarked ? '★ Bookmarked' : '☆ Bookmark'}</button>
        {speechSupported && hasAnswer && (
          <>
            <button className="primary" onClick={onListen}>{isThis && sp.playing ? '⏸ Pause' : isThis && sp.idx > 0 ? '▶ Resume audio' : '🔊 Listen'}</button>
            {isThis && <button onClick={() => startListening(0)}>↺ Restart</button>}
          </>
        )}
        <Link className="btn" to={`/edit/${q.id}`}>✎ Edit</Link>
      </div>

      {q.aliasOf && (
        <div className="notice">
          This question is answered by <Link to={`/s/${c.sectionId}/q/${c.id}`}>{displayNumber(c)}: {c.title}</Link>. The same answer is shown below.
        </div>
      )}
      {edit && !isMine && !outdated && <div className="notice">You edited this answer locally. <Link to={`/edit/${q.id}`}>Edit / reset to original</Link></div>}
      {outdated && <div className="notice warn">The shipped answer changed after you edited it. Open the editor to keep yours or take the new original.</div>}

      {hasAnswer ? (
        splitSections(c.body).map((s, i) => (
          <details key={i} className={'card' + (s.title === 'Short answer' ? ' short' : '')} open>
            {s.title && <summary>{s.title}</summary>}
            <Markdown>{s.text}</Markdown>
          </details>
        ))
      ) : (
        <div className="notice">The answer for this question hasn't been written yet. You can <Link to={`/edit/${q.id}`}>write your own</Link>.</div>
      )}

      <nav className="pager">
        {prev ? <Link className="btn" to={`/s/${sectionId}/q/${prev.id}`}>← {displayNumber(prev)}</Link> : <span />}
        <Link className="btn" to={`/s/${sectionId}`}>All topics</Link>
        {next ? <Link className="btn primary" to={`/s/${sectionId}/q/${next.id}`}>{displayNumber(next)} →</Link> : <span />}
      </nav>
      <p className="hint">Shortcuts: J next · K previous · M mark confident · B bookmark · E edit</p>
    </article>
  );
}
