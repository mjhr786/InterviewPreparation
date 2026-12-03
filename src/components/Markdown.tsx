import { memo } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import 'highlight.js/styles/github-dark.css';

export function Markdown({ children }: { children: string }) {
  return (
    <div className="md">
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[[rehypeHighlight, { detect: false }]]}>
        {children}
      </ReactMarkdown>
    </div>
  );
}

/** Answer cards. Memoized so listen-mode highlighting can wrap DOM text without React wiping it. */
export const AnswerSections = memo(function AnswerSections({ body }: { body: string }) {
  return (
    <>
      {splitSections(body).map((s, i) => (
        <details key={i} className={'card' + (s.title === 'Short answer' ? ' short' : '')} open>
          {s.title && <summary>{s.title}</summary>}
          <Markdown>{s.text}</Markdown>
        </details>
      ))}
    </>
  );
});

/** Splits an answer into its "## Heading" sections so they can be shown as cards. */
export function splitSections(body: string): { title: string; text: string }[] {
  const parts = body.split(/^## +/m);
  const out: { title: string; text: string }[] = [];
  if (parts[0].trim()) out.push({ title: '', text: parts[0] });
  for (const p of parts.slice(1)) {
    const nl = p.indexOf('\n');
    out.push({ title: (nl < 0 ? p : p.slice(0, nl)).trim(), text: nl < 0 ? '' : p.slice(nl + 1) });
  }
  return out;
}
