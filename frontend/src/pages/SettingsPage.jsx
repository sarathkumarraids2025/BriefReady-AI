import React, { useEffect, useState } from 'react';
import { Sun, Moon, Globe, Database, Cpu, Trash2, RefreshCw } from 'lucide-react';
import { api } from '../api/client';
import { LANGUAGES } from '../i18n/translations';

export function SettingsPage({ theme, onToggleTheme, language, onChangeLanguage, projects, onClearProjectMemory, onNotify }) {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      setStatus(await api.settingsStatus());
    } catch (err) {
      onNotify(err.message || 'Could not load backend status.', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="max-w-3xl mx-auto space-y-6 pb-10">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">Settings</h1>
        <p className="text-sm text-slate-600 dark:text-slate-300 mt-0.5">
          Appearance, language preferences, backend engine diagnostics, and per-project data controls.
        </p>
      </div>

      <div className="card p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            {theme === 'dark' ? <Moon className="w-5 h-5 text-cyan-400" /> : <Sun className="w-5 h-5 text-orange-500" />}
            <div>
              <div className="font-bold text-sm text-slate-900 dark:text-white">Theme Mode</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">Persisted automatically in your browser.</div>
            </div>
          </div>
          <button onClick={onToggleTheme} className="btn-secondary text-xs">
            Switch to {theme === 'dark' ? 'Light' : 'Dark'} Mode
          </button>
        </div>

        <div className="pt-4 border-t border-slate-100 dark:border-navy-800 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Globe className="w-5 h-5 text-blue-600" />
            <div>
              <div className="font-bold text-sm text-slate-900 dark:text-white">Interface & Clarification Language</div>
              <div className="text-xs text-slate-500 dark:text-slate-400">Applies across navigation, labels, and generated questions.</div>
            </div>
          </div>
          <div className="flex gap-1.5">
            {LANGUAGES.map((l) => (
              <button
                key={l.code}
                onClick={() => onChangeLanguage(l.code)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
                  language === l.code
                    ? 'bg-blue-600 text-white border-blue-600'
                    : 'border-slate-200 dark:border-navy-700 text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-navy-800'
                }`}
              >
                {l.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Live Backend Diagnostics */}
      <div className="card p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="font-bold text-sm text-slate-900 dark:text-white">Backend Engine Status</h2>
          <button onClick={load} className="btn-secondary py-1.5 px-3 text-xs">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
          </button>
        </div>

        {status && (
          <div className="grid sm:grid-cols-2 gap-3 text-xs">
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-950/70 border border-slate-200/70 dark:border-navy-800 space-y-1">
              <div className="flex items-center gap-1.5 font-bold text-slate-800 dark:text-slate-100">
                <Cpu className="w-4 h-4 text-violet-500" /> AI / NLP Mode
              </div>
              <div className="font-mono text-blue-600 dark:text-cyan-400">
                {status.llm.mode} ({status.llm.provider})
              </div>
              <p className="text-slate-500 dark:text-slate-400 leading-relaxed">{status.llm.note}</p>
            </div>
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-navy-950/70 border border-slate-200/70 dark:border-navy-800 space-y-1">
              <div className="flex items-center gap-1.5 font-bold text-slate-800 dark:text-slate-100">
                <Database className="w-4 h-4 text-emerald-500" /> Database Backend
              </div>
              <div className="font-mono text-emerald-600 dark:text-emerald-400">{status.database_backend}</div>
              <p className="text-slate-500 dark:text-slate-400 leading-relaxed">{status.database_note}</p>
            </div>
          </div>
        )}
      </div>

      {/* Per-project data controls */}
      <div className="card p-5 space-y-3">
        <h2 className="font-bold text-sm text-slate-900 dark:text-white">Project-Specific Memory Controls</h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Clear chat history and non-summary memory entries for a single project without affecting any other project.
        </p>
        {projects.length === 0 ? (
          <div className="text-xs text-slate-400 italic">No projects created yet.</div>
        ) : (
          <div className="space-y-2">
            {projects.map((p) => (
              <div
                key={p.id}
                className="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200/70 dark:border-navy-800"
              >
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-slate-800 dark:text-slate-100 truncate">{p.name}</div>
                  <div className="text-[11px] font-mono text-slate-400">{p.id}</div>
                </div>
                <button
                  onClick={() => onClearProjectMemory(p.id, p.name)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 border border-rose-200 dark:border-rose-900/60 transition"
                >
                  <Trash2 className="w-3.5 h-3.5" /> Clear Chat & Memory
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
