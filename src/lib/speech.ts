import { useSyncExternalStore, useEffect, useState } from 'react';
import { kvSet } from './db';
import { PAUSE, type SpokenChunk } from './spoken';

export interface SpeechState {
  playing: boolean; qid: string | null; title: string;
  idx: number; total: number; sentence: string;
  rate: number; voiceURI: string | null; autoNext: boolean;
}
let state: SpeechState = {
  playing: false, qid: null, title: '', idx: 0, total: 0, sentence: '',
  rate: Number(localStorage.getItem('tts.rate') ?? 1), voiceURI: localStorage.getItem('tts.voice'),
  autoNext: localStorage.getItem('tts.autoNext') === '1',
};
const listeners = new Set<() => void>();
const set = (p: Partial<SpeechState>) => { state = { ...state, ...p }; listeners.forEach(l => l()); };
export const useSpeech = () => useSyncExternalStore(cb => (listeners.add(cb), () => listeners.delete(cb)), () => state);
export const speechSupported = typeof window !== 'undefined' && 'speechSynthesis' in window;

type Utterance = { text: string; pauseAfter: number };

let sentences: Utterance[] = [];
let token = 0;
let waitTimer = 0;
let onFinish: (() => void) | null = null;

function persist() { if (state.qid) void kvSet('audio', { qid: state.qid, idx: state.idx }); }

function clearWait() {
  if (waitTimer) { window.clearTimeout(waitTimer); waitTimer = 0; }
}

function defaultPause(kind: SpokenChunk['kind']): number {
  if (kind === 'title') return PAUSE.title;
  if (kind === 'heading') return PAUSE.heading;
  if (kind === 'code') return PAUSE.code;
  return PAUSE.sentence;
}

function toUtterance(s: string | SpokenChunk): Utterance {
  if (typeof s === 'string') return { text: s, pauseAfter: PAUSE.sentence };
  return { text: s.spoken, pauseAfter: s.pauseAfter ?? defaultPause(s.kind) };
}

function speakAt(i: number, my: number) {
  if (my !== token) return;
  clearWait();
  if (i >= sentences.length) {
    set({ playing: false, idx: 0 }); persist();
    const f = onFinish; onFinish = null; f?.();
    return;
  }
  set({ idx: i, sentence: sentences[i].text, playing: true }); persist();
  const u = new SpeechSynthesisUtterance(sentences[i].text);
  u.rate = state.rate;
  const v = speechSynthesis.getVoices().find(v => v.voiceURI === state.voiceURI);
  if (v) { u.voice = v; u.lang = v.lang; }
  u.onend = () => {
    if (my !== token) return;
    const wait = Math.round((sentences[i]?.pauseAfter ?? 0) / Math.max(state.rate, 0.5));
    if (wait > 0) waitTimer = window.setTimeout(() => speakAt(i + 1, my), wait);
    else speakAt(i + 1, my);
  };
  u.onerror = e => {
    if (e.error !== 'canceled' && e.error !== 'interrupted') { console.warn('tts', e.error); set({ playing: false }); }
  };
  speechSynthesis.speak(u);
}

export function play(qid: string, title: string, sents: Array<string | SpokenChunk>, start = 0, finish?: () => void) {
  if (!speechSupported || !sents.length) return;
  clearWait();
  speechSynthesis.cancel();
  token++;
  sentences = sents.map(toUtterance); onFinish = finish ?? null;
  set({ qid, title, total: sentences.length, idx: start });
  setupMediaSession();
  speakAt(Math.min(start, sentences.length - 1), token);
}
export function pause() { token++; clearWait(); speechSynthesis.cancel(); set({ playing: false }); persist(); }
export function resume() { if (state.qid && sentences.length) { token++; clearWait(); speechSynthesis.cancel(); speakAt(state.idx, token); } }
export function seek(delta: number) {
  if (!sentences.length) return;
  const i = Math.max(0, Math.min(sentences.length - 1, state.idx + delta));
  token++; clearWait(); speechSynthesis.cancel();
  if (state.playing) speakAt(i, token); else { set({ idx: i, sentence: sentences[i].text }); persist(); }
}
export function stop() { token++; clearWait(); speechSynthesis.cancel(); onFinish = null; set({ playing: false, idx: 0, qid: null, sentence: '' }); }
function restartIfPlaying() { if (state.playing) { token++; clearWait(); speechSynthesis.cancel(); speakAt(state.idx, token); } }
export function setRate(rate: number) { localStorage.setItem('tts.rate', String(rate)); set({ rate }); restartIfPlaying(); }
export function setVoice(voiceURI: string) { localStorage.setItem('tts.voice', voiceURI); set({ voiceURI }); restartIfPlaying(); }
export function setAutoNext(autoNext: boolean) { localStorage.setItem('tts.autoNext', autoNext ? '1' : '0'); set({ autoNext }); }

export function useVoices() {
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  useEffect(() => {
    if (!speechSupported) return;
    const load = () => setVoices(speechSynthesis.getVoices().filter(v => v.lang.startsWith('en')));
    load(); speechSynthesis.addEventListener('voiceschanged', load);
    return () => speechSynthesis.removeEventListener('voiceschanged', load);
  }, []);
  return voices;
}

function setupMediaSession() {
  if (!('mediaSession' in navigator)) return;
  navigator.mediaSession.metadata = new MediaMetadata({ title: state.title, artist: 'Interview Prep' });
  navigator.mediaSession.setActionHandler('play', resume);
  navigator.mediaSession.setActionHandler('pause', pause);
  navigator.mediaSession.setActionHandler('seekbackward', () => seek(-1));
  navigator.mediaSession.setActionHandler('seekforward', () => seek(1));
}
