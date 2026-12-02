import { pause, resume, seek, setAutoNext, setRate, setVoice, stop, useSpeech, useVoices, speechSupported } from '../lib/speech';

export function Player() {
  const s = useSpeech();
  const voices = useVoices();
  if (!speechSupported || !s.qid) return null;
  return (
    <div className="player" role="region" aria-label="Audio player">
      <div className="player-text">
        <strong>{s.title}</strong>
        <span className="caption">{s.sentence}</span>
        <progress value={s.idx + 1} max={Math.max(s.total, 1)} />
      </div>
      <div className="player-controls">
        <button onClick={() => seek(-1)} aria-label="Previous sentence">⏮</button>
        <button className="primary" onClick={() => (s.playing ? pause() : resume())} aria-label={s.playing ? 'Pause' : 'Play'}>
          {s.playing ? '⏸' : '▶'}
        </button>
        <button onClick={() => seek(1)} aria-label="Next sentence">⏭</button>
        <select value={s.rate} onChange={e => setRate(Number(e.target.value))} aria-label="Speed">
          {[0.75, 0.9, 1, 1.15, 1.3, 1.5, 1.75, 2].map(r => <option key={r} value={r}>{r}×</option>)}
        </select>
        <select value={s.voiceURI ?? ''} onChange={e => setVoice(e.target.value)} aria-label="Voice" className="voice">
          <option value="">Default voice</option>
          {voices.map(v => <option key={v.voiceURI} value={v.voiceURI}>{v.name}</option>)}
        </select>
        <label className="auto"><input type="checkbox" checked={s.autoNext} onChange={e => setAutoNext(e.target.checked)} /> auto-next</label>
        <button onClick={stop} aria-label="Close player">✕</button>
      </div>
    </div>
  );
}
