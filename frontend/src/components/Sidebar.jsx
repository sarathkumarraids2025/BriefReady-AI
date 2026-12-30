import React from 'react';
import {
  Home,
  Info,
  PlusCircle,
  FolderKanban,
  MessageSquare,
  ListChecks,
  BrainCircuit,
  BookOpen,
  Microscope,
  Settings,
  ChevronLeft,
  ChevronRight,
  X,
  Sparkles,
} from 'lucide-react';

export function Sidebar({
  activeView,
  onNavigate,
  collapsed,
  onToggleCollapse,
  mobileOpen,
  onCloseMobile,
  activeProject,
  labels,
}) {
  // REQUIRED SIDEBAR ORDER: Home -> About (2nd!) -> New Project -> My Projects -> ...
  const items = [
    { id: 'home', label: labels.nav.home, icon: Home },
    { id: 'about', label: labels.nav.about, icon: Info },
    { id: 'new', label: labels.nav.newProject, icon: PlusCircle },
    { id: 'projects', label: labels.nav.myProjects, icon: FolderKanban },
    { id: 'ws:chat', label: labels.nav.chat, icon: MessageSquare, requiresProject: true },
    { id: 'ws:requirements', label: labels.nav.requirements, icon: ListChecks, requiresProject: true },
    { id: 'ws:memory', label: labels.nav.memory, icon: BrainCircuit, requiresProject: true },
    { id: 'ws:guide', label: labels.nav.guide, icon: BookOpen, requiresProject: true },
    { id: 'ws:research', label: labels.nav.research, icon: Microscope, requiresProject: false },
    { id: 'settings', label: labels.nav.settings, icon: Settings },
  ];

  const content = (isMobile = false) => (
    <div className="flex flex-col h-full bg-white dark:bg-navy-900 border-r border-slate-200 dark:border-navy-700/80">
      {/* Brand */}
      <div className="flex items-center justify-between px-4 h-16 border-b border-slate-200/80 dark:border-navy-800 shrink-0">
        <button
          onClick={() => {
            onNavigate('home');
            if (isMobile) onCloseMobile();
          }}
          className="flex items-center gap-2.5 text-left overflow-hidden"
        >
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 via-violet-600 to-cyan-500 flex items-center justify-center text-white shrink-0 shadow-sm">
            <Sparkles className="w-5 h-5" />
          </div>
          {(!collapsed || isMobile) && (
            <div className="truncate">
              <div className="font-extrabold text-base tracking-tight text-slate-900 dark:text-white leading-tight">
                BriefReady <span className="text-blue-600 dark:text-cyan-400">AI</span>
              </div>
              <div className="text-xs text-slate-500 dark:text-slate-400 truncate">
                Project Spec Workspace
              </div>
            </div>
          )}
        </button>

        {isMobile ? (
          <button
            onClick={onCloseMobile}
            className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-navy-800"
            aria-label="Close navigation"
          >
            <X className="w-5 h-5" />
          </button>
        ) : (
          <button
            onClick={onToggleCollapse}
            className="p-1.5 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-navy-800 hidden lg:inline-flex"
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        )}
      </div>

      {/* Active project indicator */}
      {(!collapsed || isMobile) && (
        <div className="px-3 pt-3 pb-1">
          {activeProject ? (
            <button
              onClick={() => {
                onNavigate('ws:overview');
                if (isMobile) onCloseMobile();
              }}
              className="w-full text-left p-3 rounded-xl bg-blue-50/90 dark:bg-navy-800/90 border border-blue-200/80 dark:border-blue-800/50 hover:border-blue-400 transition"
            >
              <div className="text-[11px] font-bold uppercase tracking-wider text-blue-600 dark:text-cyan-400">
                {labels.activeProject}
              </div>
              <div className="text-sm font-semibold text-slate-900 dark:text-white truncate mt-0.5">
                {activeProject.name}
              </div>
              <div className="text-xs text-slate-500 dark:text-slate-400 font-mono truncate">
                {activeProject.id} · v{activeProject.current_version}
              </div>
            </button>
          ) : (
            <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-dashed border-slate-200 dark:border-navy-700 text-xs text-slate-500 dark:text-slate-400">
              {labels.noProject}
            </div>
          )}
        </div>
      )}

      {/* Nav links */}
      <nav className="flex-1 overflow-y-auto px-2.5 py-3 space-y-1">
        {items.map((item) => {
          const Icon = item.icon;
          const isActive = activeView === item.id;
          const disabled = item.requiresProject && !activeProject;
          return (
            <button
              key={item.id}
              onClick={() => {
                if (disabled) {
                  onNavigate('projects');
                } else {
                  onNavigate(item.id);
                }
                if (isMobile) onCloseMobile();
              }}
              title={collapsed && !isMobile ? item.label : disabled ? 'Select a project first' : undefined}
              className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-[15px] font-medium transition-all ${
                isActive
                  ? 'bg-gradient-to-r from-blue-600 to-violet-600 text-white shadow-sm'
                  : disabled
                  ? 'text-slate-400 dark:text-slate-600 hover:bg-slate-50 dark:hover:bg-navy-800/40'
                  : 'text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-navy-800'
              }`}
            >
              <Icon className="w-[18px] h-[18px] shrink-0" />
              {(!collapsed || isMobile) && <span className="truncate">{item.label}</span>}
            </button>
          );
        })}
      </nav>
    </div>
  );

  return (
    <>
      <aside
        className={`hidden lg:block shrink-0 h-screen sticky top-0 transition-all duration-200 ${
          collapsed ? 'w-[76px]' : 'w-64'
        }`}
      >
        {content(false)}
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm" onClick={onCloseMobile} />
          <div className="relative w-72 max-w-[85vw] h-full z-10 shadow-2xl">{content(true)}</div>
        </div>
      )}
    </>
  );
}
