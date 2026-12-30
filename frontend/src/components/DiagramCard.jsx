import React, { useState } from 'react';
import { Copy, Code2, Eye, ArrowRight, Database, Layers, Server, Users } from 'lucide-react';

export function ArchitectureVisual({ project, tables = [], mermaidText = '', onCopy }) {
  const [showCode, setShowCode] = useState(false);

  return (
    <div className="card p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="font-bold text-slate-900 dark:text-white">System Architecture Diagram</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Generated dynamically from {project.name} ({project.domain})
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={() => setShowCode((v) => !v)} className="btn-secondary py-1.5 px-3 text-xs">
            {showCode ? <Eye className="w-3.5 h-3.5" /> : <Code2 className="w-3.5 h-3.5" />}
            {showCode ? 'Visual View' : 'Mermaid Code'}
          </button>
          <button onClick={() => onCopy(mermaidText)} className="btn-secondary py-1.5 px-3 text-xs">
            <Copy className="w-3.5 h-3.5" /> Copy
          </button>
        </div>
      </div>

      {showCode ? (
        <pre className="p-4 rounded-xl bg-navy-950 text-cyan-200 text-xs overflow-x-auto leading-relaxed">
          {mermaidText}
        </pre>
      ) : (
        <div className="p-5 rounded-xl bg-slate-50 dark:bg-navy-950/70 border border-slate-200/80 dark:border-navy-800">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <NodeBox icon={Users} title="Users" sub={project.target_users?.slice(0, 2).join(', ') || 'End Users'} color="blue" />
            <ArrowRight className="w-5 h-5 text-slate-400 rotate-90 md:rotate-0 shrink-0" />
            <NodeBox icon={Layers} title="Frontend UI" sub="React + Vite + Tailwind" color="violet" />
            <ArrowRight className="w-5 h-5 text-slate-400 rotate-90 md:rotate-0 shrink-0" />
            <NodeBox icon={Server} title="Backend API" sub={project.needs_ml ? 'FastAPI + ML Service' : 'FastAPI REST Services'} color="cyan" />
            <ArrowRight className="w-5 h-5 text-slate-400 rotate-90 md:rotate-0 shrink-0" />
            <NodeBox icon={Database} title="Database" sub={`${tables.length || 3} relational tables`} color="emerald" />
          </div>
        </div>
      )}
    </div>
  );
}

function NodeBox({ icon: Icon, title, sub, color }) {
  const palette = {
    blue: 'bg-blue-50 border-blue-200 text-blue-700 dark:bg-blue-950/40 dark:border-blue-800 dark:text-blue-300',
    violet: 'bg-violet-50 border-violet-200 text-violet-700 dark:bg-violet-950/40 dark:border-violet-800 dark:text-violet-300',
    cyan: 'bg-cyan-50 border-cyan-200 text-cyan-700 dark:bg-cyan-950/40 dark:border-cyan-800 dark:text-cyan-300',
    emerald: 'bg-emerald-50 border-emerald-200 text-emerald-700 dark:bg-emerald-950/40 dark:border-emerald-800 dark:text-emerald-300',
  };
  return (
    <div className={`w-full md:flex-1 rounded-xl border p-3.5 text-center ${palette[color]}`}>
      <Icon className="w-5 h-5 mx-auto mb-1.5" />
      <div className="font-bold text-sm text-slate-900 dark:text-white">{title}</div>
      <div className="text-[11px] opacity-80 mt-0.5">{sub}</div>
    </div>
  );
}
