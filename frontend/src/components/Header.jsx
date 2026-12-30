import React from 'react';
import { Menu, Sun, Moon, Globe, Folder } from 'lucide-react';
import { LANGUAGES } from '../i18n/translations';

export function Header({
  onOpenMobile,
  theme,
  onToggleTheme,
  language,
  onChangeLanguage,
  activeProject,
  llmMode,
  onOpenProject,
}) {
  return (
    <header className="sticky top-0 z-30 h-16 bg-white/85 dark:bg-navy-950/85 backdrop-blur-md border-b border-slate-200/80 dark:border-navy-800 px-4 lg:px-6 flex items-center justify-between gap-3">
      <div className="flex items-center gap-3 min-w-0">
        <button
          onClick={onOpenMobile}
          className="lg:hidden p-2 rounded-xl text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-800"
          aria-label="Open menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        {activeProject ? (
          <button
            onClick={onOpenProject}
            className="flex items-center gap-2 min-w-0 px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-navy-900 hover:bg-slate-200/70 dark:hover:bg-navy-800 transition text-left"
          >
            <Folder className="w-4 h-4 text-blue-600 dark:text-cyan-400 shrink-0" />
            <span className="text-sm font-semibold truncate max-w-[180px] sm:max-w-xs">{activeProject.name}</span>
            <span className="hidden sm:inline text-[11px] font-mono px-1.5 py-0.5 rounded bg-white dark:bg-navy-800 text-slate-500 dark:text-slate-400">
              v{activeProject.current_version}
            </span>
          </button>
        ) : (
          <div className="text-sm font-medium text-slate-500 dark:text-slate-400 hidden sm:block">
            Understand. Clarify. Remember. Build.
          </div>
        )}
      </div>

      <div className="flex items-center gap-2 shrink-0">
        {/* Transparent AI mode pill */}
        <span
          className={`hidden md:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold border ${
            llmMode === 'llm_api'
              ? 'bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800'
              : 'bg-violet-50 text-violet-700 border-violet-200 dark:bg-violet-950/40 dark:text-violet-300 dark:border-violet-800'
          }`}
          title="Analysis engine transparency badge"
        >
          <span className={`w-1.5 h-1.5 rounded-full ${llmMode === 'llm_api' ? 'bg-emerald-500' : 'bg-violet-500'}`} />
          {llmMode === 'llm_api' ? 'Live LLM Mode' : 'Deterministic NLP'}
        </span>

        {/* Language switcher */}
        <div className="flex items-center bg-slate-100 dark:bg-navy-900 rounded-xl p-0.5 border border-slate-200 dark:border-navy-700">
          <Globe className="w-3.5 h-3.5 text-slate-500 ml-2 mr-1 hidden sm:block" />
          {LANGUAGES.map((l) => (
            <button
              key={l.code}
              onClick={() => onChangeLanguage(l.code)}
              className={`px-2 py-1 rounded-lg text-xs font-semibold transition ${
                language === l.code
                  ? 'bg-white dark:bg-blue-600 text-blue-700 dark:text-white shadow-sm'
                  : 'text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white'
              }`}
            >
              {l.short}
            </button>
          ))}
        </div>

        {/* Theme toggle */}
        <button
          onClick={onToggleTheme}
          className="p-2 rounded-xl border border-slate-200 dark:border-navy-700 bg-white dark:bg-navy-900 hover:bg-slate-100 dark:hover:bg-navy-800 text-slate-700 dark:text-amber-300 transition"
          aria-label="Toggle theme"
          title={theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'}
        >
          {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
      </div>
    </header>
  );
}
