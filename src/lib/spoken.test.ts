import { describe, it, expect } from 'vitest';
import { PAUSE, toSpokenChunks, toSpokenSentences } from './spoken';
import { normalizeMatchText } from './ttsHighlight';

describe('toSpokenSentences', () => {
  it('replaces code blocks and strips markdown', () => {
    const s = toSpokenSentences('What is X?', '## Short answer\nUse **List<T>** in C#.\n```csharp\nvar a = 1;\n```\n- point one\n');
    const joined = s.join(' ');
    expect(joined).not.toContain('var a');
    expect(joined).toContain('A code example is shown on screen');
    expect(joined).toContain('C sharp');
    expect(joined).toContain('List of T');
    expect(joined).not.toContain('**');
  });
  it('keeps every chunk short', () => {
    const long = 'word '.repeat(120).trim() + '.';
    expect(toSpokenSentences('t', long).every(x => x.length <= 230)).toBe(true);
  });
  it('does not speak leftover asterisks from "* **Bold**" list items', () => {
    const s = toSpokenSentences('t', '* **Controllers** group related endpoints.\n');
    const joined = s.join(' ');
    expect(joined).toContain('Controllers');
    expect(joined).toContain('group related endpoints');
    expect(joined).not.toContain('*');
  });
});

describe('human pacing', () => {
  it('pauses after a bold lead-in like Controllers', () => {
    const chunks = toSpokenChunks('t', '* **Controllers** group related endpoints.\n').filter(c => c.kind === 'text');
    expect(chunks[0]?.spoken).toBe('Controllers');
    expect(chunks[0]?.pauseAfter).toBe(PAUSE.leadin);
    expect(chunks[1]?.spoken).toMatch(/^group related endpoints/);
  });
  it('pauses after headings', () => {
    const heading = toSpokenChunks('t', '## Short answer\nBody text is here.\n').find(c => c.kind === 'heading');
    expect(heading?.spoken).toMatch(/^Short answer/);
    expect(heading?.pauseAfter).toBe(PAUSE.heading);
  });
  it('splits comma lists so each clause can pause', () => {
    const chunks = toSpokenChunks('t', 'Use eager, lazy, and explicit loading.');
    const spoken = chunks.filter(c => c.kind === 'text').map(c => c.spoken);
    expect(spoken.some(s => s.includes('eager'))).toBe(true);
    expect(spoken.some(s => s.includes('lazy'))).toBe(true);
    expect(chunks.filter(c => c.kind === 'text' && c.pauseAfter === PAUSE.comma).length).toBeGreaterThan(0);
  });
  it('does not split e.g. as a sentence end', () => {
    const spoken = toSpokenSentences('t', 'Use a list, e.g. List of T, for this.');
    expect(spoken.join(' ')).toMatch(/e\.g/i);
    expect(spoken.some(s => /^e\.g\.?$/i.test(s.trim()))).toBe(false);
  });
  it('reads parenthetical asides without saying parenthesis', () => {
    const spoken = toSpokenSentences('t', 'Controllers (ASP.NET Core MVC) handle HTTP.').join(' ');
    expect(spoken.toLowerCase()).not.toContain('parenthesis');
    expect(spoken).toContain('Controllers');
    expect(spoken.toLowerCase()).toMatch(/asp.*dot net core mvc/);
  });
  it('pauses at arrows instead of saying arrow', () => {
    const md = 'UseRouting → auth middleware → EndpointMiddleware.';
    const spoken = toSpokenSentences('t', md).join(' ').toLowerCase();
    expect(spoken).not.toContain('arrow');
    expect(spoken).toContain('userouting');
    expect(spoken).toContain('endpointmiddleware');
    const text = toSpokenChunks('t', md).filter(c => c.kind === 'text');
    expect(text.length).toBeGreaterThanOrEqual(3);
    expect(text.some(c => c.pauseAfter === PAUSE.comma)).toBe(true);
  });
  it('reads JSON as a word instead of spelling J S O N', () => {
    const spoken = toSpokenSentences('t', 'Return JSON from the API, and use LINQ.').join(' ');
    expect(spoken).toMatch(/\bjson\b/);
    expect(spoken).not.toMatch(/\bJSON\b/);
    expect(spoken).toMatch(/\blink\b/);
  });
});

describe('toSpokenChunks', () => {
  const chunks = toSpokenChunks('What is X?', '## Short answer\nUse **List<T>** in C#.\n```csharp\nvar a = 1;\n```\n- point one\n');

  it('labels title, heading, code, and text', () => {
    expect(chunks[0]).toMatchObject({ kind: 'title', needle: 'What is X?' });
    expect(chunks.some(c => c.kind === 'heading' && c.needle.startsWith('Short answer'))).toBe(true);
    expect(chunks.some(c => c.kind === 'code' && c.spoken.includes('code example'))).toBe(true);
  });

  it('keeps on-screen needles while pronouncing for speech', () => {
    const text = chunks.find(c => c.kind === 'text' && c.needle.includes('List'));
    expect(text?.needle).toContain('List<T>');
    expect(text?.needle).toContain('C#');
    expect(text?.spoken).toContain('List of T');
    expect(text?.spoken).toContain('C sharp');
  });
});

describe('normalizeMatchText', () => {
  it('lets a spoken needle match rendered text with punctuation differences', () => {
    const needle = 'Use List<T> in C#.';
    const rendered = 'Use List<T> in C#';
    expect(normalizeMatchText(rendered).includes(normalizeMatchText(needle))).toBe(true);
  });
  it('matches table cells spoken as a comma list', () => {
    const spoken = 'Name, Type, Notes.';
    const cells = 'Name Type Notes';
    expect(normalizeMatchText(cells)).toBe(normalizeMatchText(spoken));
  });
});
