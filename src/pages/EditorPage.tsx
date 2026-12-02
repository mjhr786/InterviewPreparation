import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { useLiveQuery } from 'dexie-react-hooks';
import { canonical, displayNumber, shippedBody, shippedTitle, type Library } from '../lib/content';
import { db, hash } from '../lib/db';
import { Markdown } from '../components/Markdown';
import { codeLangFor } from '../lib/codeLang';

export function answerTemplate(sectionId: string): string {
  const lang = codeLangFor(sectionId);
  return `## Short answer

(2-4 sentences: the version you would say in the interview.)

## Detailed explanation

## Example

\`\`\`${lang}

\`\`\`

## Pitfalls and follow-up questions

## Key takeaways

-
`;
}

export const ANSWER_TEMPLATE = answerTemplate('section1');

export function EditorPage({ lib }: { lib: Library }) {
  const { qid } = useParams();
  const nav = useNavigate();
  const q = qid ? lib.byId.get(qid) : undefined;
  const c = q ? canonical(lib, q) : undefined;
  const creating = !qid;
  const isMine = !!c && c.id.startsWith('u-');
  const edit = useLiveQuery(() => (c ? db.edits.get(c.id) : undefined), [c?.id]);

  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [sectionId, setSectionId] = useState(lib.sections[0]?.id ?? '');
  const [topicId, setTopicId] = useState(lib.sections[0]?.topics[0]?.id ?? '');
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (loaded) return;
    if (creating) { setBody(answerTemplate(sectionId)); setLoaded(true); }
    else if (c && q) { setTitle(c.title); setBody(c.body || answerTemplate(q.sectionId)); setLoaded(true); }
  }, [creating, c, q, loaded]);

  if (!creating && !c) return <p>Question not found. <Link to="/">Home</Link></p>;
  const topics = lib.sections.find(s => s.id === sectionId)?.topics ?? [];

  const save = async () => {
    if (creating) {
      if (!title.trim()) return alert('Please enter the question text.');
      const id = `u-${crypto.randomUUID()}`;
      await db.userQuestions.put({ id, sectionId, topicId: topicId || topics[0]?.id, title: title.trim(), body, createdAt: Date.now() });
      nav(`/s/${sectionId}/q/${id}`);
    } else if (isMine) {
      await db.userQuestions.update(c!.id, { title: title.trim(), body });
      nav(`/s/${c!.sectionId}/q/${c!.id}`);
    } else {
      const same = body.trim() === shippedBody(c!.id).trim() && title === shippedTitle(c!.id);
      if (same) await db.edits.delete(c!.id);
      else await db.edits.put({
        id: c!.id, body, title: title !== shippedTitle(c!.id) ? title : undefined,
        baseHash: hash(shippedBody(c!.id)), updatedAt: Date.now(),
      });
      nav(`/s/${q!.sectionId}/q/${q!.id}`);
    }
  };
  const reset = async () => {
    if (!confirm('Discard your edits and restore the original answer?')) return;
    await db.edits.delete(c!.id);
    nav(`/s/${q!.sectionId}/q/${q!.id}`);
  };
  const remove = async () => {
    if (!confirm('Delete this question permanently?')) return;
    await db.userQuestions.delete(c!.id);
    nav('/');
  };

  return (
    <div>
      <h1>{creating ? 'Add a question' : `Edit ${displayNumber(q!)}`}</h1>
      {q?.aliasOf && <div className="notice">This question shares its answer with {displayNumber(c!)}. Editing changes it for both.</div>}
      {creating && (
        <div className="row">
          <label>Section
            <select value={sectionId} onChange={e => {
              const next = e.target.value;
              setSectionId(next);
              setTopicId(lib.sections.find(s => s.id === next)?.topics[0]?.id ?? '');
              setBody(b => (b === answerTemplate(sectionId) ? answerTemplate(next) : b));
            }}>
              {lib.sections.map(s => <option key={s.id} value={s.id}>{s.title}</option>)}
            </select>
          </label>
          <label>Topic
            <select value={topicId} onChange={e => setTopicId(e.target.value)}>
              {topics.map(t => <option key={t.id} value={t.id}>{t.title}</option>)}
            </select>
          </label>
        </div>
      )}
      <label className="block">Question
        <input className="wide" value={title} onChange={e => setTitle(e.target.value)} placeholder="Question text" />
      </label>
      <div className="editor">
        <label>Answer (Markdown)
          <textarea value={body} onChange={e => setBody(e.target.value)} spellCheck />
        </label>
        <div><div className="label">Preview</div><div className="preview"><Markdown>{body}</Markdown></div></div>
      </div>
      <div className="toolbar">
        <button className="primary" onClick={save}>Save</button>
        <button onClick={() => (creating ? nav('/') : nav(-1))}>Cancel</button>
        {edit && !isMine && <button onClick={reset}>Reset to original</button>}
        {isMine && <button className="danger" onClick={remove}>Delete question</button>}
      </div>
      <p className="hint">Saved in this browser only. Use ⇅ Backup to export, or tell me and I'll merge your changes into the shipped content.</p>
    </div>
  );
}
