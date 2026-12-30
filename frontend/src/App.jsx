import React, { useEffect, useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { Toast } from './components/Toast';
import { HomePage } from './pages/HomePage';
import { NewProjectPage } from './pages/NewProjectPage';
import { ProjectsPage } from './pages/ProjectsPage';
import { WorkspacePage } from './pages/WorkspacePage';
import { ResearchPanel } from './pages/ResearchPanel';
import { AboutPage } from './pages/AboutPage';
import { SettingsPage } from './pages/SettingsPage';
import { api } from './api/client';
import { t } from './i18n/translations';

export default function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem('br_theme') || 'light');
  const [language, setLanguage] = useState(() => localStorage.getItem('br_lang') || 'en');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const [view, setView] = useState('home'); // home | new | projects | ws:<tab> | about | settings
  const [projects, setProjects] = useState([]);
  const [activeProject, setActiveProject] = useState(null);
  const [llmMode, setLlmMode] = useState('deterministic_nlp');
  const [toast, setToast] = useState(null);
  const [backendError, setBackendError] = useState('');

  const labels = t(language);

  const notify = (message, type = 'info') => {
    setToast({ message, type });
    window.clearTimeout(window.__brToastTimer);
    window.__brToastTimer = window.setTimeout(() => setToast(null), 3800);
  };

  // Apply & persist theme
  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') root.classList.add('dark');
    else root.classList.remove('dark');
    localStorage.setItem('br_theme', theme);
  }, [theme]);

  // Persist language
  useEffect(() => {
    localStorage.setItem('br_lang', language);
  }, [language]);

  const handleLanguageChange = async (nextLang) => {
    setLanguage(nextLang);
    if (activeProject) {
      try {
        const updated = await api.updateProject(activeProject.id, { preferred_language: nextLang });
        setActiveProject(updated);
      } catch {
        // local preference still saved
      }
    }
  };

  const refreshProjects = async () => {
    try {
      const list = await api.listProjects();
      setProjects(list);
      setBackendError('');
      return list;
    } catch (err) {
      setBackendError('Cannot connect to BriefReady backend API at http://127.0.0.1:8000. Start FastAPI server to persist data.');
      return [];
    }
  };

  // Initial load + restore last opened project across page refreshes!
  useEffect(() => {
    (async () => {
      try {
        const h = await api.health();
        setLlmMode(h?.llm?.mode || 'deterministic_nlp');
      } catch {
        // handled by refreshProjects
      }
      const list = await refreshProjects();
      const savedId = localStorage.getItem('br_active_project_id');
      if (savedId && list.some((p) => p.id === savedId)) {
        try {
          const detail = await api.getProject(savedId);
          setActiveProject(detail);
        } catch {
          localStorage.removeItem('br_active_project_id');
        }
      }
    })();
  }, []);

  const openProject = async (id, tab = 'overview') => {
    try {
      const detail = await api.getProject(id);
      setActiveProject(detail);
      localStorage.setItem('br_active_project_id', detail.id);
      setView(`ws:${tab}`);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      notify(err.message || 'Could not open project.', 'error');
    }
  };

  const handleProjectCreated = (detail) => {
    setActiveProject(detail);
    localStorage.setItem('br_active_project_id', detail.id);
    refreshProjects();
    setView('ws:overview');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleProjectUpdated = (detail) => {
    setActiveProject(detail);
    refreshProjects();
  };

  const handleDeleteProject = async (id, name) => {
    if (!window.confirm(`Delete project "${name}" and all its isolated memory?`)) return;
    try {
      await api.deleteProject(id);
      if (activeProject?.id === id) {
        setActiveProject(null);
        localStorage.removeItem('br_active_project_id');
        if (view.startsWith('ws:')) setView('projects');
      }
      await refreshProjects();
      notify(`Deleted "${name}".`, 'info');
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const handleClearProjectMemory = async (id, name) => {
    if (!window.confirm(`Clear chat history and memory for "${name}" only?`)) return;
    try {
      await api.clearMemory(id);
      if (activeProject?.id === id) {
        setActiveProject(await api.getProject(id));
      }
      notify(`Cleared memory for "${name}".`, 'success');
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const currentWsTab = view.startsWith('ws:') ? view.slice(3) : 'overview';

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-navy-950 text-slate-900 dark:text-slate-100">
      <Sidebar
        activeView={view}
        onNavigate={(next) => {
          setView(next);
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
        activeProject={activeProject}
        labels={labels}
      />

      <div className="flex-1 flex flex-col min-w-0">
        <Header
          onOpenMobile={() => setMobileOpen(true)}
          theme={theme}
          onToggleTheme={() => setTheme((cur) => (cur === 'dark' ? 'light' : 'dark'))}
          language={language}
          onChangeLanguage={handleLanguageChange}
          activeProject={activeProject}
          llmMode={llmMode}
          onOpenProject={() => activeProject && setView('ws:overview')}
        />

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          {backendError && (
            <div className="mb-5 p-3.5 rounded-2xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-xs text-rose-700 dark:text-rose-200 flex items-center justify-between gap-3">
              <span>{backendError}</span>
              <button onClick={refreshProjects} className="font-bold underline shrink-0">Retry</button>
            </div>
          )}

          {view === 'home' && (
            <HomePage
              labels={labels}
              language={language}
              recentProjects={projects}
              onProjectCreated={handleProjectCreated}
              onOpenProject={(id) => openProject(id, 'overview')}
              onNavigate={setView}
              onNotify={notify}
            />
          )}

          {view === 'new' && (
            <NewProjectPage
              language={language}
              labels={labels}
              onProjectCreated={handleProjectCreated}
              onNotify={notify}
            />
          )}

          {view === 'projects' && (
            <ProjectsPage
              projects={projects}
              onOpenProject={(id) => openProject(id, 'overview')}
              onDeleteProject={handleDeleteProject}
              onNavigate={setView}
              labels={labels}
            />
          )}

          {view === 'ws:research' && !activeProject && (
            <div className="max-w-4xl mx-auto pb-10">
              <ResearchPanel onNotify={notify} />
            </div>
          )}

          {view.startsWith('ws:') && activeProject && (
            <WorkspacePage
              project={activeProject}
              initialTab={currentWsTab}
              labels={labels}
              language={language}
              onProjectUpdated={handleProjectUpdated}
              onTabChange={(nextTab) => setView(`ws:${nextTab}`)}
              onNotify={notify}
            />
          )}

          {view === 'about' && <AboutPage />}

          {view === 'settings' && (
            <SettingsPage
              theme={theme}
              onToggleTheme={() => setTheme((cur) => (cur === 'dark' ? 'light' : 'dark'))}
              language={language}
              onChangeLanguage={handleLanguageChange}
              projects={projects}
              onClearProjectMemory={handleClearProjectMemory}
              onNotify={notify}
            />
          )}
        </main>
      </div>

      <Toast toast={toast} onClose={() => setToast(null)} />
    </div>
  );
}
