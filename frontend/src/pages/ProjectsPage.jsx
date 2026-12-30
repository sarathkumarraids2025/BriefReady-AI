import React, { useState } from 'react';
import { Search, PlusCircle, Trash2, FolderOpen, AlertTriangle, ArrowRight } from 'lucide-react';

export function ProjectsPage({ projects, onOpenProject, onDeleteProject, onNavigate, labels }) {
  const [query, setQuery] = useState('');

  const filtered = projects.filter(
    (p) =>
      p.name.toLowerCase().includes(query.toLowerCase()) ||
      p.original_brief.toLowerCase().includes(query.toLowerCase()) ||
      p.domain.toLowerCase().includes(query.toLowerCase()) ||
      p.id.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="space-y-6 pb-10">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">My Projects</h1>
          <p className="text-sm text-slate-600 dark:text-slate-300 mt-0.5">
            Every project has strictly isolated memory, history, requirements, and versions.
          </p>
        </div>
        <button onClick={() => onNavigate('new')} className="btn-primary">
          <PlusCircle className="w-4 h-4" />
          New Project
        </button>
      </div>

      <div className="relative max-w-md">
        <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
        <input
          className="input-field pl-10"
          placeholder="Search projects by name, ID, domain, or brief…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </div>

      {filtered.length === 0 ? (
        <div className="card p-10 text-center border-dashed">
          <FolderOpen className="w-10 h-10 text-slate-400 mx-auto mb-2" />
          <p className="text-sm text-slate-600 dark:text-slate-300">
            {projects.length === 0 ? labels.emptyProjects : 'No projects match your search.'}
          </p>
          {projects.length === 0 && (
            <button onClick={() => onNavigate('new')} className="btn-primary mt-4">
              Start First Project
            </button>
          )}
        </div>
      ) : (
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
          {filtered.map((p, idx) => {
            const strips = ['from-blue-600 to-cyan-500', 'from-violet-600 to-fuchsia-500', 'from-teal-500 to-emerald-500', 'from-orange-500 to-amber-500'];
            const total = Math.max(1, p.cleared_count + p.unclear_count + p.missing_count);
            const pct = Math.round((p.cleared_count / total) * 100);
            return (
            <div key={p.id} className="card-interactive overflow-hidden flex flex-col justify-between animate-in-soft">
              <div className={`h-1.5 bg-gradient-to-r ${strips[idx % strips.length]}`} />
              <div className="p-5 flex-1 flex flex-col justify-between gap-4">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-mono text-slate-400">{p.id} · v{p.current_version}</span>
                  <span className="text-[11px] px-2.5 py-0.5 rounded-full font-bold uppercase bg-gradient-to-r from-blue-500/15 to-violet-500/15 text-blue-700 dark:text-cyan-300">
                    {p.detected_language}
                  </span>
                </div>
                <h3 className="font-bold text-slate-900 dark:text-white text-lg mt-2.5">{p.name}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-300 mt-1.5 line-clamp-3 leading-relaxed">{p.original_brief}</p>

                <div className="mt-4 space-y-1.5">
                  <div className="flex justify-between text-xs font-semibold">
                    <span className="text-slate-500 dark:text-slate-400">Confirmed progress</span>
                    <span className="text-emerald-600 dark:text-emerald-400">{pct}%</span>
                  </div>
                  <div className="h-2 rounded-full bg-slate-100 dark:bg-navy-800 overflow-hidden flex">
                    <div className="bg-emerald-500 h-full" style={{ width: `${(p.cleared_count / total) * 100}%` }} />
                    <div className="bg-amber-400 h-full" style={{ width: `${(p.unclear_count / total) * 100}%` }} />
                    <div className="bg-rose-500 h-full" style={{ width: `${(p.missing_count / total) * 100}%` }} />
                  </div>
                </div>

                <div className="mt-3 flex flex-wrap gap-2 text-xs font-bold">
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300">
                    {p.cleared_count} Confirmed
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300">
                    {p.unclear_count} Unclear
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full bg-rose-50 text-rose-700 dark:bg-rose-950/50 dark:text-rose-300">
                    {p.missing_count} Missing
                  </span>
                  {p.open_conflicts_count > 0 && (
                    <span className="px-2.5 py-0.5 rounded-full bg-orange-100 text-orange-800 dark:bg-orange-950/60 dark:text-orange-300 flex items-center gap-1">
                      <AlertTriangle className="w-3.5 h-3.5" /> {p.open_conflicts_count} Conflict
                    </span>
                  )}
                </div>
              </div>

              <div className="flex items-center justify-between pt-3 border-t border-slate-100 dark:border-navy-800">
                <button
                  onClick={() => onDeleteProject(p.id, p.name)}
                  className="p-2 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition"
                  title="Delete project"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
                <button onClick={() => onOpenProject(p.id)} className="btn-primary py-2 px-4 text-xs">
                  Open Workspace <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
              </div>
            </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
