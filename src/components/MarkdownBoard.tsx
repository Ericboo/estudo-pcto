import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MarkdownBoardProps {
  content: string;
}

function getCalloutStyle(text: string): string {
  if (text.includes('⚠️')) {
    return 'border-amber-500/60 bg-amber-500/10 text-amber-100';
  }
  if (text.includes('✏️')) {
    return 'border-rose-500/60 bg-rose-500/10 text-rose-100';
  }
  if (text.includes('🧠')) {
    return 'border-violet-500/60 bg-violet-500/10 text-violet-100';
  }
  if (text.includes('🆕')) {
    return 'border-emerald-500/60 bg-emerald-500/10 text-emerald-100';
  }
  return 'border-sky-500/50 bg-sky-500/10 text-slate-200';
}

function extractText(node: React.ReactNode): string {
  if (typeof node === 'string' || typeof node === 'number') return String(node);
  if (Array.isArray(node)) return node.map(extractText).join('');
  if (React.isValidElement(node)) {
    const props = node.props as { children?: React.ReactNode };
    return extractText(props.children);
  }
  return '';
}

export const MarkdownBoard: React.FC<MarkdownBoardProps> = ({ content }) => {
  // Clean Claude embedded-content placeholders into clean visual badges
  const cleaned = content.replace(
    /&#91;embedded content:\s*([^\]]+)\\?\]/g,
    '> 🧠 **Esquema visual:** $1'
  );

  return (
    <div className="space-y-3 text-sm leading-relaxed text-slate-200">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h3: ({ children }) => (
            <h3 className="mt-5 mb-2 flex items-center gap-2 text-base font-semibold text-amber-300">
              {children}
            </h3>
          ),
          h4: ({ children }) => (
            <h4 className="mt-4 mb-1.5 text-sm font-semibold text-sky-300">{children}</h4>
          ),
          p: ({ children }) => <p className="text-slate-200">{children}</p>,
          strong: ({ children }) => (
            <strong className="font-semibold text-white">{children}</strong>
          ),
          ul: ({ children }) => (
            <ul className="list-disc space-y-1 pl-5 text-slate-200">{children}</ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal space-y-1 pl-5 text-slate-200">{children}</ol>
          ),
          blockquote: ({ children }) => {
            const raw = extractText(children);
            const style = getCalloutStyle(raw);
            return (
              <blockquote
                className={`my-3 rounded-xl border-l-4 px-3.5 py-2.5 text-sm leading-relaxed ${style}`}
              >
                {children}
              </blockquote>
            );
          },
          table: ({ children }) => (
            <div className="my-3 overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/70">
              <table className="w-full min-w-[440px] border-collapse text-left text-xs sm:text-sm">
                {children}
              </table>
            </div>
          ),
          thead: ({ children }) => (
            <thead className="bg-slate-800/80 text-xs uppercase tracking-wide text-slate-300">
              {children}
            </thead>
          ),
          th: ({ children }) => (
            <th className="border-b border-slate-700/80 px-3 py-2 font-semibold">{children}</th>
          ),
          td: ({ children }) => (
            <td className="border-b border-slate-800/70 px-3 py-2 align-top text-slate-200">
              {children}
            </td>
          ),
          a: ({ href, children }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sky-400 underline decoration-sky-400/40 underline-offset-2 hover:text-sky-300"
            >
              {children}
            </a>
          ),
          code: ({ children }) => (
            <code className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-xs text-amber-200">
              {children}
            </code>
          ),
        }}
      >
        {cleaned}
      </ReactMarkdown>
    </div>
  );
};
