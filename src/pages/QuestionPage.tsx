import { memo, useEffect, useLayoutEffect, useMemo, useRef } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useLiveQuery } from 'dexie-react-hooks';
import { canonical, displayNumber, ensureSectionBodies, type Library } from '../lib/content';
import { db, kvGet, kvSet, recordView, setStatus, toggleBookmark, type Status } from '../lib/db';
import { AnswerSections } from '../components/Markdown';
import { toSpokenChunks } from '../lib/spoken';
import { pause, play, resume, speechSupported, useSpeech } from '../lib/speech';
import { applyTtsHighlight, clearTtsHighlight, followTts, locateChunk } from '../lib/ttsHighlight';
import type { Question } from '../lib/types';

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

  const list = lib.flat.get(sectionId) ?? [];
  const idx = list.findIndex(x => x.id === qid);
  const prev = idx > 0 ? list[idx - 1] : undefined;
  const next = idx >= 0 && idx < list.length - 1 ? list[idx + 1] : undefined;
  const chunks = useMemo(() => (q && c?.body ? toSpokenChunks(`${displayNumber(q)}. ${q.title}`, c.body) : []), [q, c]);
  const hasAnswer = !!(c?.body);
  const answerPending = !!(c && !c.body && c.hasBody);
  const listenRootRef = useRef<HTMLDivElement>(null);
  const isThis = !!(q && sp.qid === q.id);

  useEffect(() => {
    if (q) void ensureSectionBodies(q.sectionId);
    if (c && c.sectionId !== q?.sectionId) void ensureSectionBodies(c.sectionId);
  }, [q?.sectionId, c?.sectionId]);

  // resume pointer + view count
  useEffect(() => {
    if (!q || !c) return;
    void kvSet('resume', { sectionId, qid });
    void recordView(c.id);
  }, [q?.id, c?.id, sectionId]);

  // auto-next playlist: start playing when we arrived here from a finished question
  const startListening = (from = 0) => {
    if (!q) return;
    play(q.id, `${displayNumber(q)} ${q.title}`, chunks, from, () => {
      if (localStorage.getItem('tts.autoNext') !== '1') return;
      const n = list.slice(idx + 1).find(x => {
        const can = canonical(lib, x);
        return can.body || can.hasBody;
      });
      if (n) { sessionStorage.setItem('autoplay', n.id); nav(`/s/${sectionId}/q/${n.id}`); }
    });
  };
  useEffect(() => {
    if (q && c?.body && sessionStorage.getItem('autoplay') === q.id) {
      sessionStorage.removeItem('autoplay');
      startListening(0);
    }
  }, [q?.id, c?.body]);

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
    };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  });

  useLayoutEffect(() => {
    const root = listenRootRef.current;
    if (!root || !isThis || !chunks.length) {
      clearTtsHighlight();
      return;
    }
    const el = applyTtsHighlight(locateChunk(root, chunks, sp.idx));
    followTts(el);
    return () => { clearTtsHighlight(); };
  }, [isThis, sp.idx, chunks, c?.id]);

  if (!q || !c) return <p>Question not found. <Link to="/">Home</Link></p>;

  const topic = lib.sections.find(s => s.id === q.sectionId)?.topics.find(t => t.id === q.topicId);

  const onListen = async () => {
    if (isThis && sp.playing) return pause();
    if (isThis) return resume();
    const saved = await kvGet<{ qid: string; idx: number }>('audio');
    startListening(saved?.qid === q.id ? saved.idx : 0);
  };

  return (
    <article>
      <QuestionPager sectionId={sectionId} prev={prev} next={next} className="top" />
      <div className="crumbs"><span className="crumb-topic">{topic?.title}</span> · {idx + 1} of {list.length}</div>

      <div className="listen-root" ref={listenRootRef}>
        <QuestionHeading num={displayNumber(q)} title={q.title} />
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
        </div>
        {q.aliasOf && (
          <div className="notice">
            This question is answered by <Link to={`/s/${c.sectionId}/q/${c.id}`}>{displayNumber(c)}: {c.title}</Link>. The same answer is shown below.
          </div>
        )}
        {hasAnswer ? (
          <AnswerSections body={c.body} />
        ) : answerPending ? (
          <p className="hint">Loading answer…</p>
        ) : (
          <div className="notice">The answer for this question hasn't been written yet.</div>
        )}
      </div>

      <QuestionPager sectionId={sectionId} prev={prev} next={next} />
      <p className="hint">Shortcuts: J next · K previous · M mark confident · B bookmark</p>
    </article>
  );
}

const QuestionHeading = memo(function QuestionHeading({ num, title }: { num: string; title: string }) {
  return <h1><span className="qnum">{num}</span> {title}</h1>;
});

function QuestionPager({
  sectionId, prev, next, className,
}: {
  sectionId: string;
  prev?: Question;
  next?: Question;
  className?: string;
}) {
  return (
    <nav className={'pager' + (className ? ` ${className}` : '')} aria-label="Question navigation">
      {prev ? <Link className="btn" to={`/s/${sectionId}/q/${prev.id}`}>← {displayNumber(prev)}</Link> : <span />}
      <Link className="btn" to={`/s/${sectionId}`}>All topics</Link>
      {next ? <Link className="btn primary" to={`/s/${sectionId}/q/${next.id}`}>{displayNumber(next)} →</Link> : <span />}
    </nav>
  );
}
