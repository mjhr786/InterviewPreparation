import { describe, it, expect } from 'vitest';
import { toSpokenSentences } from './spoken';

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
});
