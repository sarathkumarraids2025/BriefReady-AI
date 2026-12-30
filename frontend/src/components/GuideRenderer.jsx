import React, { useState } from 'react';
import {
  ChevronDown,
  ChevronUp,
  Copy,
  CheckCircle2,
  Database,
  FolderCode,
  Layers,
  Shield,
  Sparkles,
  Search,
  AlertTriangle,
  ChevronsDownUp,
} from 'lucide-react';
import { HttpMethodBadge, PriorityBadge, StatusBadge } from './Badges';

const SECTION_META = {
  '1_project_overview': { cat: 'overview', grad: 'from-blue-600 to-cyan-500', tint: 'border-l-blue-500' },
  '2_problem_statement': { cat: 'overview', grad: 'from-blue-600 to-indigo-500', tint: 'border-l-indigo-500' },
  '3_project_objectives': { cat: 'overview', grad: 'from-indigo-600 to-violet-500', tint: 'border-l-violet-500' },
  '4_target_users': { cat: 'overview', grad: 'from-cyan-500 to-teal-500', tint: 'border-l-cyan-500' },
  '5_functional_requirements': { cat: 'requirements', grad: 'from-emerald-500 to-teal-500', tint: 'border-l-emerald-500' },
  '6_non_functional_requirements': { cat: 'requirements', grad: 'from-teal-500 to-cyan-500', tint: 'border-l-teal-500' },
  '7_confirmed_requirements': { cat: 'requirements', grad: 'from-emerald-600 to-green-500', tint: 'border-l-emerald-500' },
  '8_unresolved_requirements': { cat: 'requirements', grad: 'from-amber-500 to-orange-500', tint: 'border-l-amber-500' },
  '9_recommended_tech_stack': { cat: 'architecture', grad: 'from-violet-600 to-fuchsia-500', tint: 'border-l-violet-500' },
  '10_system_architecture': { cat: 'architecture', grad: 'from-indigo-600 to-blue-500', tint: 'border-l-indigo-500' },
  '11_frontend_design': { cat: 'architecture', grad: 'from-cyan-500 to-blue-500', tint: 'border-l-cyan-500' },
  '12_backend_design': { cat: 'architecture', grad: 'from-violet-600 to-indigo-500', tint: 'border-l-violet-500' },
  '13_database_design': { cat: 'architecture', grad: 'from-blue-600 to-violet-600', tint: 'border-l-blue-500' },
  '14_folder_and_file_structure': { cat: 'architecture', grad: 'from-slate-600 to-blue-600', tint: 'border-l-slate-500' },
  '15_api_design': { cat: 'architecture', grad: 'from-cyan-600 to-emerald-500', tint: 'border-l-cyan-500' },
  '16_ai_ml_model_recommendations': { cat: 'research', grad: 'from-fuchsia-600 to-violet-500', tint: 'border-l-fuchsia-500' },
  '17_dataset_recommendations': { cat: 'research', grad: 'from-teal-600 to-emerald-500', tint: 'border-l-teal-500' },
  '18_research_paper_recommendations': { cat: 'research', grad: 'from-blue-600 to-cyan-500', tint: 'border-l-blue-500' },
  '19_workflow_diagrams': { cat: 'architecture', grad: 'from-indigo-500 to-cyan-500', tint: 'border-l-indigo-500' },
  '20_implementation_roadmap': { cat: 'delivery', grad: 'from-orange-500 to-amber-500', tint: 'border-l-orange-500' },
  '21_development_steps': { cat: 'delivery', grad: 'from-blue-500 to-indigo-500', tint: 'border-l-blue-500' },
  '22_testing_strategy': { cat: 'delivery', grad: 'from-emerald-500 to-teal-500', tint: 'border-l-emerald-500' },
  '23_deployment_guide': { cat: 'delivery', grad: 'from-violet-500 to-blue-500', tint: 'border-l-violet-500' },
  '24_security_considerations': { cat: 'risk', grad: 'from-rose-600 to-orange-500', tint: 'border-l-rose-500' },
  '25_risks_and_limitations': { cat: 'risk', grad: 'from-amber-600 to-rose-500', tint: 'border-l-amber-500' },
};

const CATEGORIES = [
  { id: 'all', label: 'All (25)', cls: 'from-blue-600 to-violet-600' },
  { id: 'overview', label: 'Overview', cls: 'from-blue-500 to-cyan-500' },
  { id: 'requirements', label: 'Requirements', cls: 'from-emerald-500 to-teal-500' },
  { id: 'architecture', label: 'Tech & API', cls: 'from-violet-500 to-indigo-500' },
  { id: 'research', label: 'AI & Research', cls: 'from-fuchsia-500 to-cyan-500' },
  { id: 'delivery', label: 'Roadmap & QA', cls: 'from-orange-500 to-amber-500' },
  { id: 'risk', label: 'Security & Risks', cls: 'from-rose-500 to-orange-500' },
];

export function GuideRenderer({ sections = {}, sectionLabels = {}, onCopy }) {
  const [cat, setCat] = useState('all');
  const [query, setQuery] = useState('');
  const [openMap, setOpenMap] = useState(() => {
    const init = {};
    // Keep top key sections expanded cleanly so page isn't overwhelming or crowded
    ['1_project_overview', '2_problem_statement', '7_confirmed_requirements', '8_unresolved_requirements', '9_recommended_tech_stack', '13_database_design', '15_api_design', '20_implementation_roadmap'].forEach((k) => {
      init[k] = true;
    });
    return init;
  });

  const entries = Object.entries(sections).filter(([key, val]) => {
    const meta = SECTION_META[key] || { cat: 'overview' };
    if (cat !== 'all' && meta.cat !== cat) return false;
    if (query.trim()) {
      const q = query.toLowerCase();
      const label = (sectionLabels[key] || key).toLowerCase();
      return label.includes(q) || JSON.stringify(val).toLowerCase().includes(q);
    }
    return true;
  });

  const allExpanded = entries.every(([k]) => openMap[k]);
  const toggleAll = () => {
    const next = { ...openMap };
    entries.forEach(([k]) => {
      next[k] = !allExpanded;
    });
    setOpenMap(next);
  };

  return (
    <div className="space-y-4">
      {/* Interactive Filter & Search Bar */}
      <div className="card p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex flex-wrap gap-1.5">
            {CATEGORIES.map((c) => (
              <button
                key={c.id}
                onClick={() => setCat(c.id)}
                className={`px-3 py-1.5 rounded-full text-xs font-bold transition ${
                  cat === c.id
                    ? `bg-gradient-to-r ${c.cls} text-white shadow-sm`
                    : 'bg-slate-100 dark:bg-navy-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-navy-700'
                }`}
              >
                {c.label}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-2">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                className="input-field pl-8 py-1.5 text-xs w-48"
                placeholder="Search sections…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
            </div>
            <button onClick={toggleAll} className="btn-secondary py-1.5 px-3 text-xs">
              <ChevronsDownUp className="w-3.5 h-3.5" />
              {allExpanded ? 'Collapse All' : 'Expand All'}
            </button>
          </div>
        </div>
      </div>

      {/* Accordion Section Cards */}
      <div className="grid gap-3.5">
        {entries.map(([key, val]) => {
          const meta = SECTION_META[key] || { grad: 'from-blue-600 to-cyan-500', tint: 'border-l-blue-500', cat: 'overview' };
          const isOpen = !!openMap[key];
          const title = sectionLabels[key] || key.replace(/^\d+_/, (m) => `${m.replace('_', '')}. `).replace(/_/g, ' ');

          return (
            <div
              key={key}
              className={`card overflow-hidden border-l-4 ${meta.tint} hover:shadow-lg transition-all animate-in-soft`}
            >
              <button
                type="button"
                onClick={() => setOpenMap((m) => ({ ...m, [key]: !m[key] }))}
                className="w-full px-5 py-4 flex items-center justify-between gap-3 text-left hover:bg-slate-50/80 dark:hover:bg-navy-800/40 transition"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span className={`w-8 h-8 rounded-xl bg-gradient-to-br ${meta.grad} text-white text-xs font-extrabold flex items-center justify-center shrink-0 shadow-sm`}>
                    {key.split('_')[0]}
                  </span>
                  <h4 className="font-bold text-base text-slate-900 dark:text-white truncate">
                    {title.replace(/^\d+\.\s*/, '')}
                  </h4>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span
                    role="button"
                    tabIndex={0}
                    onClick={(e) => {
                      e.stopPropagation();
                      onCopy(typeof val === 'string' ? val : JSON.stringify(val, null, 2), 'Section copied!');
                    }}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-navy-800 transition"
                    title="Copy section"
                  >
                    <Copy className="w-4 h-4" />
                  </span>
                  {isOpen ? <ChevronUp className="w-4 h-4 text-slate-400" /> : <ChevronDown className="w-4 h-4 text-slate-400" />}
                </div>
              </button>

              {isOpen && (
                <div className="px-5 pb-5 pt-2 border-t border-slate-100 dark:border-navy-800/80 animate-in-soft">
                  {renderSmartSection(key, val)}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function renderSmartSection(key, val) {
  // 15. API Design — colourful REST table with method badges
  if (key === '15_api_design' && Array.isArray(val)) {
    return (
      <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-navy-700">
        <table className="br-table">
          <thead>
            <tr>
              <th>Method</th>
              <th>Endpoint</th>
              <th>Purpose</th>
            </tr>
          </thead>
          <tbody>
            {val.map((api, i) => (
              <tr key={i}>
                <td className="w-24"><HttpMethodBadge method={api.method} /></td>
                <td className="font-mono text-xs sm:text-sm font-semibold text-blue-700 dark:text-cyan-300">{api.path}</td>
                <td className="text-slate-700 dark:text-slate-200">{api.purpose}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // 13. Database Design — colourful schema table cards
  if (key === '13_database_design' && Array.isArray(val)) {
    return (
      <div className="grid md:grid-cols-2 gap-3.5">
        {val.map((t, i) => (
          <div key={i} className="rounded-xl border border-slate-200 dark:border-navy-700 overflow-hidden bg-slate-50/70 dark:bg-navy-950/60 hover:border-blue-400 transition">
            <div className="px-4 py-2.5 bg-gradient-to-r from-blue-600/15 to-violet-600/15 border-b border-slate-200 dark:border-navy-700 flex items-center gap-2 font-mono font-bold text-sm text-blue-800 dark:text-cyan-300">
              <Database className="w-4 h-4" /> {t.table}
            </div>
            <div className="p-3.5 space-y-2">
              <div className="flex flex-wrap gap-1.5">
                {(t.columns || []).map((col) => {
                  const isPk = col.includes('PK');
                  const isFk = col.includes('FK');
                  return (
                    <span
                      key={col}
                      className={`text-xs font-mono px-2 py-0.5 rounded-md border ${
                        isPk
                          ? 'bg-amber-50 border-amber-300 text-amber-800 dark:bg-amber-950/50 dark:border-amber-700 dark:text-amber-300 font-bold'
                          : isFk
                          ? 'bg-violet-50 border-violet-300 text-violet-800 dark:bg-violet-950/50 dark:border-violet-700 dark:text-violet-300'
                          : 'bg-white border-slate-200 text-slate-700 dark:bg-navy-900 dark:border-navy-700 dark:text-slate-300'
                      }`}
                    >
                      {col}
                    </span>
                  );
                })}
              </div>
              {t.note && <div className="text-xs text-slate-500 dark:text-slate-400">{t.note}</div>}
            </div>
          </div>
        ))}
      </div>
    );
  }

  // 14. Folder Structure — interactive clean table
  if (key === '14_folder_and_file_structure' && Array.isArray(val)) {
    return (
      <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-navy-700">
        <table className="br-table">
          <thead>
            <tr>
              <th>Path</th>
              <th>Purpose</th>
            </tr>
          </thead>
          <tbody>
            {val.map((f, i) => (
              <tr key={i}>
                <td className="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300 flex items-center gap-2">
                  <FolderCode className="w-4 h-4 shrink-0 text-blue-500" /> {f.path}
                </td>
                <td className="text-slate-700 dark:text-slate-200">{f.purpose}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // 20. Implementation Roadmap — colourful phase cards
  if (key === '20_implementation_roadmap' && Array.isArray(val)) {
    const grads = ['from-blue-500 to-cyan-500', 'from-violet-500 to-indigo-500', 'from-teal-500 to-emerald-500', 'from-orange-500 to-amber-500', 'from-rose-500 to-pink-500'];
    return (
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {val.map((ph, i) => (
          <div key={i} className="p-4 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200 dark:border-navy-800 hover:-translate-y-0.5 hover:border-blue-400 transition space-y-2">
            <span className={`inline-flex px-2.5 py-0.5 rounded-full text-[11px] font-extrabold text-white bg-gradient-to-r ${grads[i % grads.length]}`}>
              Step {i + 1}
            </span>
            <div className="font-bold text-sm text-slate-900 dark:text-white">{ph.phase}</div>
            <div className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">{ph.goal}</div>
          </div>
        ))}
      </div>
    );
  }

  // 8. Unresolved Requirements — amber/rose status table
  if (key === '8_unresolved_requirements' && Array.isArray(val)) {
    if (val.length === 0) return <div className="p-4 rounded-xl bg-emerald-50 dark:bg-emerald-950/30 text-sm font-semibold text-emerald-700 dark:text-emerald-300 flex items-center gap-2"><CheckCircle2 className="w-4 h-4" /> No unresolved requirements!</div>;
    return (
      <div className="overflow-x-auto rounded-xl border border-amber-200 dark:border-amber-800/60">
        <table className="br-table">
          <thead>
            <tr>
              <th>Status</th>
              <th>Item</th>
              <th>Action Needed</th>
            </tr>
          </thead>
          <tbody>
            {val.map((item, i) => (
              <tr key={i}>
                <td className="w-32"><StatusBadge status={item.status} /></td>
                <td className="font-semibold text-slate-900 dark:text-white">{item.title}</td>
                <td className="text-slate-600 dark:text-slate-300">{item.needed}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // 5. Functional Requirements — colourful table with Priority badges
  if (key === '5_functional_requirements' && Array.isArray(val)) {
    if (val.length === 0) return <p className="text-sm text-slate-400 italic">No confirmed functional items yet.</p>;
    return (
      <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-navy-700">
        <table className="br-table">
          <thead>
            <tr>
              <th>Priority</th>
              <th>Requirement</th>
              <th>Description</th>
            </tr>
          </thead>
          <tbody>
            {val.map((item, i) => (
              <tr key={i}>
                <td className="w-24"><PriorityBadge priority={item.priority || 'medium'} /></td>
                <td className="font-bold text-slate-900 dark:text-white">{item.title}</td>
                <td className="text-slate-600 dark:text-slate-300">{item.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // 16 & 17. Conditional ML / Dataset cards
  if ((key === '16_ai_ml_model_recommendations' || key === '17_dataset_recommendations') && val && typeof val === 'object') {
    if (val.applicable === false) {
      return (
        <div className="p-4 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-800/60 text-sm text-emerald-800 dark:text-emerald-200 flex items-start gap-2.5">
          <CheckCircle2 className="w-5 h-5 shrink-0 mt-0.5 text-emerald-500" />
          <span>{val.status}</span>
        </div>
      );
    }
  }

  // 19. Workflow Diagrams — clean tabbed code preview
  if (key === '19_workflow_diagrams' && val && typeof val === 'object') {
    return (
      <div className="grid md:grid-cols-3 gap-3">
        {Object.entries(val).map(([dk, dv]) => (
          <div key={dk} className="rounded-xl bg-navy-950 p-3.5 border border-navy-700 space-y-2">
            <div className="text-xs font-bold uppercase tracking-wider text-cyan-300">{dk.replace(/_/g, ' ')}</div>
            <pre className="text-[11px] text-slate-200 overflow-x-auto leading-relaxed">{dv}</pre>
          </div>
        ))}
      </div>
    );
  }

  // Generic crisp fallbacks (strings, arrays, objects)
  if (typeof val === 'string') return <p className="text-sm text-slate-700 dark:text-slate-200 leading-relaxed whitespace-pre-line">{val}</p>;

  if (Array.isArray(val)) {
    if (val.length === 0) return <p className="text-sm text-slate-400 italic">None specified yet.</p>;
    return (
      <div className="grid sm:grid-cols-2 gap-2.5">
        {val.map((item, i) => (
          <div key={i} className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200/70 dark:border-navy-800 text-sm flex items-start gap-2.5 hover:border-blue-300 dark:hover:border-blue-700 transition">
            {key.includes('security') ? <Shield className="w-4 h-4 text-rose-500 shrink-0 mt-0.5" /> : key.includes('risk') ? <AlertTriangle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" /> : key.includes('design') ? <Layers className="w-4 h-4 text-cyan-500 shrink-0 mt-0.5" /> : <Sparkles className="w-4 h-4 text-blue-500 shrink-0 mt-0.5" />}
            <span className="text-slate-700 dark:text-slate-200 leading-relaxed">
              {typeof item === 'string'
                ? item
                : Object.entries(item)
                    .filter(([, v]) => v !== '' && v !== null && v !== undefined)
                    .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${Array.isArray(v) ? v.join(', ') : v}`)
                    .join(' · ')}
            </span>
          </div>
        ))}
      </div>
    );
  }

  if (typeof val === 'object' && val !== null) {
    return (
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3 text-sm">
        {Object.entries(val).map(([k, v]) => (
          <div key={k} className="p-3.5 rounded-xl bg-gradient-to-br from-slate-50 to-blue-50/40 dark:from-navy-950/70 dark:to-navy-900 border border-slate-200/80 dark:border-navy-800 hover:border-blue-400 transition">
            <div className="text-[11px] font-bold uppercase tracking-wider text-blue-600 dark:text-cyan-400">{k.replace(/_/g, ' ')}</div>
            <div className="text-slate-800 dark:text-slate-100 mt-1 break-words leading-relaxed">
              {typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean' ? String(v) : JSON.stringify(v)}
            </div>
          </div>
        ))}
      </div>
    );
  }
  return null;
}
