import React, { useState } from 'react';
import { Search, ExternalLink, Loader2, AlertCircle, BookOpen, CheckCircle2 } from 'lucide-react';
import { api } from '../api/client';

export function ResearchPanel({ initialQuery = '', labels, onNotify }) {
  const [query, setQuery] = useState(initialQuery || 'crop recommendation machine learning');
  const [source, setSource] = useState('all');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const runSearch = async (e) => {
    e?.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    try {
      const data = await api.searchResearch({ query: query.trim(), max_results: 8, source });
      setResult(data);
    } catch (err) {
      onNotify(err.message || 'Research search failed.', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="card p-6 space-y-4">
        <div>
          <h2 className="text-xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-blue-600" /> Verified Research Paper Discovery
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">
            Queries live arXiv & Semantic Scholar APIs and filters out unrelated papers by scoring title & abstract overlap against your specific domain keywords.
          </p>
        </div>

        <form onSubmit={runSearch} className="flex flex-wrap gap-2.5">
          <div className="relative flex-1 min-w-[240px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              className="input-field pl-10 text-sm"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Enter domain-specific research keywords…"
            />
          </div>
          <select className="input-field w-auto text-sm" value={source} onChange={(e) => setSource(e.target.value)}>
            <option value="all">arXiv + Semantic Scholar</option>
            <option value="arxiv">arXiv only</option>
            <option value="semantic_scholar">Semantic Scholar only</option>
          </select>
          <button type="submit" disabled={loading} className="btn-primary text-sm">
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
            {labels?.actions?.search || 'Search'}
          </button>
        </form>
      </div>

      {result && (
        <div className="space-y-4">
          {result.errors?.length > 0 && (
            <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-sm text-amber-800 dark:text-amber-200 flex items-start gap-2">
              <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
              <div>{result.errors.join(' · ')}</div>
            </div>
          )}

          {result.filtered_out > 0 && (
            <div className="text-xs text-slate-500 dark:text-slate-400">
              Filtered out <strong>{result.filtered_out}</strong> low-relevance result(s) whose title/abstract did not match your specific topic.
            </div>
          )}

          {result.papers.length === 0 ? (
            <div className="card p-10 text-center space-y-2">
              <div className="text-base font-bold text-slate-800 dark:text-slate-100">
                {result.message || labels?.noRelevantPapers || 'No highly relevant research papers found.'}
              </div>
              <p className="text-sm text-slate-500 dark:text-slate-400 max-w-lg mx-auto">{result.note}</p>
            </div>
          ) : (
            <div className="grid gap-4">
              {result.papers.map((p, idx) => (
                <div key={idx} className="card-interactive overflow-hidden animate-in-soft">
                  <div className="h-1.5 bg-gradient-to-r from-blue-500 via-violet-500 to-cyan-500" />
                  <div className="p-5 space-y-2.5">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-cyan-300 border border-blue-200/70 dark:border-blue-800">
                          {p.source} · {p.year}
                        </span>
                        {typeof p.relevance_score === 'number' && (
                          <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-gradient-to-r from-emerald-500/15 to-teal-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-300/70 flex items-center gap-1">
                            <CheckCircle2 className="w-3.5 h-3.5" /> Relevance {Math.round(p.relevance_score * 100)}%
                          </span>
                        )}
                      </div>
                      {p.doi && <span className="text-xs font-mono text-slate-400">DOI: {p.doi}</span>}
                    </div>
                    {typeof p.relevance_score === 'number' && (
                      <div className="h-1.5 rounded-full bg-slate-100 dark:bg-navy-800 overflow-hidden max-w-xs">
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-cyan-500"
                          style={{ width: `${Math.round(p.relevance_score * 100)}%` }}
                        />
                      </div>
                    )}
                    <h4 className="font-bold text-base text-slate-900 dark:text-white leading-snug">{p.title}</h4>
                    <div className="text-xs text-slate-500 dark:text-slate-400">
                      {p.authors?.join(', ') || 'Authors not listed'}
                    </div>
                    {p.abstract && <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">{p.abstract}</p>}
                    {p.why_useful && (
                      <div className="text-xs bg-gradient-to-r from-blue-50/80 to-violet-50/60 dark:from-navy-950/70 dark:to-navy-800/60 border border-blue-200/60 dark:border-navy-700 rounded-xl px-3.5 py-2.5 text-slate-700 dark:text-slate-200">
                        <strong className="text-blue-700 dark:text-cyan-300">Why it is useful:</strong> {p.why_useful}
                      </div>
                    )}
                    {p.url && (
                      <a
                        href={p.url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 text-sm font-bold text-blue-600 dark:text-cyan-400 hover:underline pt-1"
                      >
                        Open Verified Source <ExternalLink className="w-4 h-4" />
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
