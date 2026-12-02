/** Converts a markdown answer into sentences that sound natural when read by a speech engine. */
export function toSpokenSentences(title: string, md: string): string[] {
  let t = md.replace(/\r\n/g, '\n');
  t = t.replace(/```[\s\S]*?```/g, '\nA code example is shown on screen.\n');
  // tables: drop separator rows, speak cells as a list
  t = t
    .split('\n')
    .filter(l => !/^\s*\|?[\s:-]+\|[\s|:-]*$/.test(l))
    .map(l => (/^\s*\|.*\|\s*$/.test(l) ? l.replace(/^\s*\||\|\s*$/g, '').split('|').map(c => c.trim()).join(', ') + '.' : l))
    .join('\n');
  t = t
    .replace(/^#{1,6}\s*(.+)$/gm, '$1.')
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/(\*\*|__|\*|_)(.+?)\1/g, '$2')
    .replace(/^\s*[-*+]\s+/gm, '')
    .replace(/^\s*\d+\.\s+/gm, '')
    .replace(/^>\s?/gm, '')
    .replace(/=>/g, ' returns ')
    .replace(/->/g, ' to ')
    .replace(/!=/g, ' not equals ')
    .replace(/==/g, ' equals ')
    .replace(/&&/g, ' and ')
    .replace(/\|\|/g, ' or ')
    .replace(/<([A-Za-z,\s]+)>/g, ' of $1 ')
    .replace(/C#/g, 'C sharp')
    .replace(/\.NET/g, 'dot net')
    .replace(/[ \t]+/g, ' ');
  const paragraphs = `${title}\n${t}`.split(/\n+/).map(s => s.trim()).filter(Boolean);
  const out: string[] = [];
  for (const p of paragraphs) {
    for (let s of p.split(/(?<=[.!?:])\s+/)) {
      s = s.trim();
      if (!s || /^[.\s]+$/.test(s)) continue;
      while (s.length > 220) { // keep chunks short; some engines cut long utterances
        const comma = s.lastIndexOf(',', 200);
        const cut = comma > 80 ? comma + 1 : s.lastIndexOf(' ', 200);
        out.push(s.slice(0, cut).trim());
        s = s.slice(cut).trim();
      }
      out.push(s);
    }
  }
  return out;
}
