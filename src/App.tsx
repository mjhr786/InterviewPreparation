import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { Link, NavLink, Route, Routes, useLocation, useMatch, useNavigate } from 'react-router-dom';
import { useLiveQuery } from 'dexie-react-hooks';
import { canonical, displayNumber, ensureSectionBodies, useLibrary, useSearch, type Library } from './lib/content';
import { db, type Status } from './lib/db';
import { Player } from './components/Player';
import { Home } from './pages/Home';
import { Bookmarks, BackupPage, SectionPage } from './pages/Misc';

const QuestionPage = lazy(() => import('./pages/QuestionPage').then(m => ({ default: m.QuestionPage })));

export default function App() {
  const lib = useLibrary();
  const [navOpen, setNavOpen] = useState(false);
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') ?? 'auto');
  const loc = useLocation();
  useEffect(() => setNavOpen(false), [loc.pathname]);
  useEffect(() => {
    if (theme === 'auto') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
  }, [theme]);

  if (!lib) {
    return (
      <div className="app">
        <header className="topbar">
          <span className="brand">Interview Prep</span>
        </header>
        <p className="boot">Loading questions…</p>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="topbar">
        <button className="menu" onClick={() => setNavOpen(o => !o)} aria-label="Toggle navigation">☰</button>
        <Link to="/" className="brand">Interview Prep</Link>
        <SearchBox lib={lib} />
        <NavLink to="/bookmarks" className="toplink" title="Bookmarks">★</NavLink>
        <NavLink to="/backup" className="toplink" title="Backup / restore">⇅</NavLink>
        <button onClick={() => setTheme(t => (t === 'dark' ? 'light' : t === 'light' ? 'auto' : 'dark'))} title={`Theme: ${theme}`}>
          {theme === 'dark' ? '🌙' : theme === 'light' ? '☀' : '◐'}
        </button>
      </header>
      <div className="body">
        <aside className={'sidebar' + (navOpen ? ' open' : '')}><Sidebar lib={lib} /></aside>
        {navOpen && <div className="scrim" onClick={() => setNavOpen(false)} />}
        <main className="main">
          <Suspense fallback={<p className="boot">Loading…</p>}>
            <Routes>
              <Route path="/" element={<Home lib={lib} />} />
              <Route path="/s/:sectionId" element={<SectionPage lib={lib} />} />
              <Route path="/s/:sectionId/q/:qid" element={<QuestionPage lib={lib} />} />
              <Route path="/bookmarks" element={<Bookmarks lib={lib} />} />
              <Route path="/backup" element={<BackupPage />} />
              <Route path="*" element={<p>Not found. <Link to="/">Home</Link></p>} />
            </Routes>
          </Suspense>
        </main>
      </div>
      <Player />
    </div>
  );
}

const DOT: Record<Status, string> = { new: '', learning: 'dot-learning', confident: 'dot-confident' };

function Sidebar({ lib }: { lib: Library }) {
  const progress = useLiveQuery(() => db.progress.toArray(), []) ?? [];
  const pmap = useMemo(() => new Map(progress.map(p => [p.id, p])), [progress]);
  const loc = useLocation();
  const qMatch = useMatch('/s/:sectionId/q/:qid');
  const currentId = qMatch?.params.qid ? decodeURIComponent(qMatch.params.qid) : '';
  const routeSectionId = qMatch?.params.sectionId ?? loc.pathname.match(/^\/s\/([^/]+)/)?.[1];
  const [open, setOpen] = useState<Record<string, boolean>>({});
  useEffect(() => {
    setOpen(o => {
      const next = { ...o };
      if (routeSectionId) next[routeSectionId] = true;
      if (!currentId) return next;
      for (const s of lib.sections) {
        for (const t of s.topics) {
          if (t.questions.some(q => q.id === currentId)) {
            next[s.id] = true;
            next[`${s.id}/${t.id}`] = true;
          }
        }
      }
      return next;
    });
  }, [currentId, routeSectionId, lib]);
  useEffect(() => {
    if (routeSectionId) void ensureSectionBodies(routeSectionId);
  }, [routeSectionId]);
  useEffect(() => {
    void import('./pages/QuestionPage');
  }, []);
  useEffect(() => {
    document.querySelector('.nav-questions a.active')?.scrollIntoView({ block: 'nearest' });
  }, [currentId]);

  return (
    <nav>
      {lib.sections.map(s => {
        const qs = s.topics.flatMap(t => t.questions);
        const done = qs.filter(q => pmap.get(canonical(lib, q).id)?.status === 'confident').length;
        const sectionOpen = !!open[s.id];
        const sectionActive = routeSectionId === s.id;
        return (
          <div key={s.id} className="nav-section">
            <button
              className={'nav-section-title' + (sectionActive ? ' active' : '')}
              onClick={() => {
                if (!sectionOpen) void ensureSectionBodies(s.id);
                setOpen(o => ({ ...o, [s.id]: !o[s.id] }));
              }}
              aria-expanded={sectionOpen}
              aria-current={sectionActive ? 'true' : undefined}
            >
              <span>{sectionOpen ? '▾' : '▸'} {s.title}</span>
              <small>{done}/{qs.length}</small>
            </button>
            {sectionOpen && s.topics.map(t => {
              const key = `${s.id}/${t.id}`;
              const topicDone = t.questions.filter(q => pmap.get(canonical(lib, q).id)?.status === 'confident').length;
              const topicActive = t.questions.some(q => q.id === currentId);
              return (
                <div key={key} className={'nav-topic-group' + (topicActive ? ' current' : '')}>
                  <button
                    className={'nav-topic' + (topicActive ? ' active' : '')}
                    onClick={() => setOpen(o => ({ ...o, [key]: !o[key] }))}
                    aria-expanded={!!open[key]}
                    aria-current={topicActive ? 'true' : undefined}
                  >
                    <span>{open[key] ? '▾' : '▸'} {t.title.replace(/ in C#$/, '')}</span>
                    <small>{topicDone}/{t.questions.length}</small>
                  </button>
                  {open[key] && (
                    <ul className="nav-questions">
                      {t.questions.map(q => {
                        const c = canonical(lib, q);
                        const st = pmap.get(c.id)?.status ?? 'new';
                        return (
                          <li key={q.id}>
                            <NavLink to={`/s/${s.id}/q/${q.id}`} title={q.title}>
                              <i className={'dot ' + DOT[st]} />
                              <b>{displayNumber(q)}</b> <span>{q.title}</span>
                              {q.aliasOf && <em title="Same answer as another question">↪</em>}
                              {!c.hasBody && !c.body && !q.aliasOf && <em title="Answer not written yet">…</em>}
                            </NavLink>
                          </li>
                        );
                      })}
                    </ul>
                  )}
                </div>
              );
            })}
          </div>
        );
      })}
    </nav>
  );
}

function SearchBox({ lib }: { lib: Library }) {
  const [term, setTerm] = useState('');
  const [focus, setFocus] = useState(false);
  const search = useSearch(lib);
  const nav = useNavigate();
  const results = term.trim().length > 1 ? search(term) : [];
  useEffect(() => {
    const h = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); document.getElementById('q-search')?.focus(); }
    };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  }, []);
  return (
    <div className="search">
      <input id="q-search" placeholder="Search questions & answers (Ctrl+K)" value={term}
        onChange={e => setTerm(e.target.value)} onFocus={() => setFocus(true)} onBlur={() => setTimeout(() => setFocus(false), 150)} />
      {focus && results.length > 0 && (
        <ul className="search-results">
          {results.map(q => (
            <li key={q.id}><button onMouseDown={() => { nav(`/s/${q.sectionId}/q/${q.id}`); setTerm(''); }}>
              <b>{displayNumber(q)}</b> {q.title}
            </button></li>
          ))}
        </ul>
      )}
    </div>
  );
}
