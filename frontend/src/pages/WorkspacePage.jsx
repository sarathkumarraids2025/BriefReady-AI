import React, { useEffect, useRef, useState } from 'react';
import {
  LayoutDashboard,
  ListChecks,
  HelpCircle,
  MessageSquare,
  BrainCircuit,
  BookOpen,
  Network,
  Microscope,
  Database,
  BarChart3,
  GitBranch,
  Copy,
  Download,
  AlertTriangle,
  CheckCircle2,
  Plus,
  Send,
  Search,
  Sparkles,
  Loader2,
  ExternalLink,
  RefreshCw,
  ShieldAlert,
  Pencil,
  Save,
  Calendar,
  Clock,
  LayoutGrid,
  Table2,
  ArrowUpDown,
  Gauge,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  CartesianGrid,
} from 'recharts';
import { api } from '../api/client';
import { RequirementCard } from '../components/RequirementCard';
import { ApprovalBadge, PriorityBadge, StatusBadge } from '../components/Badges';
import { ArchitectureVisual } from '../components/DiagramCard';
import { GuideRenderer } from '../components/GuideRenderer';
import { ResearchPanel } from './ResearchPanel';

const TAB_DEFS = [
  { id: 'overview', icon: LayoutDashboard },
  { id: 'requirements', icon: ListChecks },
  { id: 'clarifications', icon: HelpCircle },
  { id: 'chat', icon: MessageSquare },
  { id: 'memory', icon: BrainCircuit },
  { id: 'guide', icon: BookOpen },
  { id: 'architecture', icon: Network },
  { id: 'research', icon: Microscope },
  { id: 'datasets', icon: Database },
  { id: 'visualisations', icon: BarChart3 },
  { id: 'versions', icon: GitBranch },
];

function fmtTime(iso) {
  if (!iso) return '';
  try {
    return new Date(iso).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
  } catch {
    return '';
  }
}

export function WorkspacePage({ project, initialTab = 'overview', labels, language, onProjectUpdated, onTabChange, onNotify }) {
  const [tab, setTab] = useState(initialTab);
  const [reqFilter, setReqFilter] = useState('all');
  const [reqSearch, setReqSearch] = useState('');
  const [reqView, setReqView] = useState('cards'); // cards | table
  const [reqSort, setReqSort] = useState({ field: 'status', dir: 'asc' });
  const [expandedRowId, setExpandedRowId] = useState(null);
  const [checkedDelivs, setCheckedDelivs] = useState({});
  const [showAddReq, setShowAddReq] = useState(false);
  const [newReq, setNewReq] = useState({ title: '', description: '', status: 'cleared', category: 'functional', approval_state: 'user_approved', priority: 'medium' });

  // Clarifications shared state (used in BOTH Clarifications tab & inline Chat!)
  const [draftAnswers, setDraftAnswers] = useState({});
  const [editingQId, setEditingQId] = useState(null);
  const [pendingOverride, setPendingOverride] = useState(null);

  // Chat
  const [messages, setMessages] = useState([]);
  const [threadId, setThreadId] = useState('default');
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const chatEndRef = useRef(null);

  // Memory
  const [memoryQuery, setMemoryQuery] = useState('');
  const [memoryHits, setMemoryHits] = useState([]);

  // Guide
  const [guideLoading, setGuideLoading] = useState(false);
  const [selectedGuideId, setSelectedGuideId] = useState(null);
  const [editingGuide, setEditingGuide] = useState(false);
  const [guideDraft, setGuideDraft] = useState('');

  // Datasets
  const [datasets, setDatasets] = useState(null);

  // Versions / Reanalyze
  const [reBrief, setReBrief] = useState(project.original_brief);
  const [reLabel, setReLabel] = useState('Scope update');
  const [reLoading, setReLoading] = useState(false);

  // Brief edit
  const [editingBrief, setEditingBrief] = useState(false);
  const [briefDraft, setBriefDraft] = useState(project.original_brief);

  useEffect(() => {
    setTab(initialTab);
  }, [initialTab]);

  useEffect(() => {
    setReBrief(project.original_brief);
    setBriefDraft(project.original_brief);
    setSelectedGuideId(project.latest_guide?.id || null);
    loadChat(threadId);
    loadDatasets();
  }, [project.id]);

  useEffect(() => {
    if (project.latest_guide?.id && !selectedGuideId) {
      setSelectedGuideId(project.latest_guide.id);
    }
  }, [project.latest_guide?.id]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length, tab]);

  const switchTab = (next) => {
    setTab(next);
    onTabChange?.(next);
  };

  const loadChat = async (tid = 'default') => {
    try {
      const list = await api.getChat(project.id, tid);
      setMessages(list);
    } catch {
      // ignore initial error
    }
  };

  const loadDatasets = async () => {
    try {
      setDatasets(await api.getDatasets(project.id));
    } catch {
      // ignore
    }
  };

  const copyText = async (text, msg = 'Copied to clipboard!') => {
    try {
      await navigator.clipboard.writeText(text);
      onNotify(msg, 'success');
    } catch {
      onNotify('Copy failed — please select and copy manually.', 'error');
    }
  };

  const buildFullBriefMarkdown = () => {
    const lines = [
      `# ${project.name} (${project.id})`,
      `Domain: ${project.domain} | Version: v${project.current_version} | Language: ${project.detected_language.toUpperCase()}`,
      `Readiness: ${project.readiness.label} (${project.readiness.score}/100)`,
      `Timeline: ${project.timeline} | Budget: ${project.budget}`,
      '',
      '## Original Brief',
      project.original_brief,
      '',
      '## Requirements',
      ...project.requirements.map((r) => `- [${r.status.toUpperCase()}] **${r.title}** (${r.approval_state}): ${r.description}${r.source_sentence ? `\n  > Source: "${r.source_sentence}"` : ''}`),
      '',
      '## Deliverables Checklist',
      ...(project.deliverables || []).map((d) => `- [ ] ${d.title} — ${d.note || ''}`),
      '',
      '## Pending Clarification Questions',
      ...project.questions.filter((q) => q.status === 'pending').map((q) => `- [${q.priority.toUpperCase()}] ${q.question_text}`),
    ];
    return lines.join('\n');
  };

  const handleDownloadChecklist = () => {
    const md = [
      `# ${project.name} — Deliverables & Requirements Checklist`,
      '',
      '## Confirmed Requirements',
      ...project.requirements.filter((r) => r.status === 'cleared').map((r) => `- [ ] ${r.title}`),
      '',
      '## Open Clarifications / Unresolved Items',
      ...project.requirements.filter((r) => r.status !== 'cleared').map((r) => `- [ ] [${r.status.toUpperCase()}] ${r.title}: ${r.clarification_needed || r.description}`),
    ].join('\n');
    const blob = new Blob([md], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${project.name.replace(/\W+/g, '_')}_checklist.md`;
    a.click();
    URL.revokeObjectURL(url);
    onNotify('Checklist exported (.md).', 'success');
  };

  const handleUpdateReq = async (reqId, payload) => {
    try {
      const updated = await api.updateRequirement(project.id, reqId, payload);
      onProjectUpdated(updated);
      onNotify('Requirement updated.', 'success');
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const handleDeleteReq = async (reqId) => {
    try {
      const updated = await api.deleteRequirement(project.id, reqId);
      onProjectUpdated(updated);
      onNotify('Requirement removed.', 'info');
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const handleAddReq = async (e) => {
    e.preventDefault();
    if (!newReq.title.trim()) return;
    try {
      const updated = await api.addRequirement(project.id, newReq);
      onProjectUpdated(updated);
      setNewReq({ title: '', description: '', status: 'cleared', category: 'functional', approval_state: 'user_approved', priority: 'medium' });
      setShowAddReq(false);
      onNotify('Requirement added and saved to project memory.', 'success');
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const handleAnswer = async (qId, opts = {}) => {
    const answerText = (opts.answer ?? (draftAnswers[qId] || '')).trim();
    const isEdit = !!opts.is_edit || editingQId === qId;
    if (!opts.mark_unknown && !opts.skip && !answerText) {
      onNotify('Please select an option, pick a date, or type your answer.', 'error');
      return;
    }
    try {
      const res = await api.answerQuestion(project.id, qId, {
        answer: answerText,
        mark_unknown: !!opts.mark_unknown,
        skip: !!opts.skip,
        confirm_override: !!opts.confirm_override,
        is_edit: isEdit,
        language,
      });
      if (res.outcome.status === 'needs_confirmation') {
        setPendingOverride({ qId, answerText, conflict: res.outcome.conflict });
        return;
      }
      onProjectUpdated(res.project);
      setPendingOverride(null);
      setEditingQId(null);
      setDraftAnswers((d) => ({ ...d, [qId]: '' }));
      await loadChat(threadId);
      onNotify(
        isEdit
          ? 'Answer updated and saved to project memory.'
          : res.outcome.updated_requirement
          ? `Saved! "${res.outcome.updated_requirement}" moved to Confirmed.`
          : 'Answer saved to project memory.',
        'success'
      );
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const handleResolveConflict = async (cid, status, note) => {
    try {
      const updated = await api.resolveConflict(project.id, cid, { status, resolution_note: note });
      onProjectUpdated(updated);
      onNotify(`Conflict marked ${status}.`, 'success');
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const handleSendChat = async (e, presetText = null) => {
    e?.preventDefault();
    const text = (presetText ?? chatInput).trim();
    if (!text) return;
    setChatInput('');
    setChatLoading(true);
    try {
      const res = await api.sendChat(project.id, { message: text, thread_id: threadId, language });
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
      const fresh = await api.getProject(project.id);
      onProjectUpdated(fresh);
      if (res.side_effects?.length) {
        onNotify(res.side_effects[0], 'success');
      }
    } catch (err) {
      onNotify(err.message, 'error');
    } finally {
      setChatLoading(false);
    }
  };

  const handleMemorySearch = async (e) => {
    e.preventDefault();
    try {
      const res = await api.getMemory(project.id, memoryQuery);
      setMemoryHits(res.search_hits || []);
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const handleGenerateGuide = async () => {
    setGuideLoading(true);
    try {
      const newGuide = await api.generateGuide(project.id, { proceed_with_unresolved: true, language });
      const fresh = await api.getProject(project.id);
      onProjectUpdated(fresh);
      setSelectedGuideId(newGuide.id);
      onNotify(`Project Guide v${newGuide.version} generated!`, 'success');
    } catch (err) {
      onNotify(err.message, 'error');
    } finally {
      setGuideLoading(false);
    }
  };

  const allGuides = project.guides || (project.latest_guide ? [project.latest_guide] : []);
  const guide = allGuides.find((g) => g.id === selectedGuideId) || project.latest_guide;

  const handleSaveGuideEdit = async () => {
    if (!guide) return;
    try {
      const parsed = JSON.parse(guideDraft);
      await api.updateGuide(project.id, guide.id, { sections: parsed });
      const fresh = await api.getProject(project.id);
      onProjectUpdated(fresh);
      setEditingGuide(false);
      onNotify('Guide edits saved.', 'success');
    } catch {
      onNotify('Invalid JSON format in guide editor — check syntax before saving.', 'error');
    }
  };

  const handleReanalyze = async (e) => {
    e.preventDefault();
    setReLoading(true);
    try {
      const updated = await api.reanalyzeProject(project.id, { brief: reBrief, label: reLabel, preferred_language: language });
      onProjectUpdated(updated);
      onNotify(`Updated to v${updated.current_version} with scope change diff!`, 'success');
    } catch (err) {
      onNotify(err.message, 'error');
    } finally {
      setReLoading(false);
    }
  };

  const handleSaveBrief = async () => {
    try {
      const updated = await api.updateProject(project.id, { original_brief: briefDraft });
      onProjectUpdated(updated);
      setEditingBrief(false);
      onNotify('Brief saved.', 'success');
    } catch (err) {
      onNotify(err.message, 'error');
    }
  };

  const r = project.readiness;
  const filteredReqs = project.requirements
    .filter((req) => {
      if (reqFilter !== 'all' && req.status !== reqFilter) return false;
      if (reqSearch.trim()) {
        const ql = reqSearch.toLowerCase();
        return req.title.toLowerCase().includes(ql) || req.description.toLowerCase().includes(ql) || (req.source_sentence || '').toLowerCase().includes(ql);
      }
      return true;
    })
    .sort((a, b) => {
      const mul = reqSort.dir === 'asc' ? 1 : -1;
      if (reqSort.field === 'priority') {
        const rank = { high: 0, medium: 1, low: 2 };
        return ((rank[a.priority] ?? 1) - (rank[b.priority] ?? 1)) * mul;
      }
      if (reqSort.field === 'status') {
        const rank = { cleared: 0, unclear: 1, missing: 2 };
        return ((rank[a.status] ?? 1) - (rank[b.status] ?? 1)) * mul;
      }
      return String(a[reqSort.field] || '').localeCompare(String(b[reqSort.field] || '')) * mul;
    });

  const toggleSort = (field) => {
    setReqSort((s) => ({ field, dir: s.field === field && s.dir === 'asc' ? 'desc' : 'asc' }));
  };

  const delivTotal = (project.deliverables || []).length;
  const delivDone = (project.deliverables || []).filter((_, i) => checkedDelivs[`${project.id}_${i}`]).length;

  const qById = Object.fromEntries(project.questions.map((q) => [q.id, q]));
  const pendingQs = project.questions.filter((q) => q.status === 'pending');
  const resolvedQs = project.questions.filter((q) => q.status !== 'pending');
  const clarProgress = project.questions.length > 0 ? Math.round((resolvedQs.length / project.questions.length) * 100) : 100;
  const openConflicts = project.conflicts.filter((c) => c.status === 'open');
  const threads = Array.from(new Set([...(project.threads || ['default']), threadId]));

  // Live Recharts data bound strictly to actual project records
  const statusChartData = [
    { name: labels.status.cleared, value: r.counts.cleared, color: '#10B981' },
    { name: labels.status.unclear, value: r.counts.unclear, color: '#F59E0B' },
    { name: labels.status.missing, value: r.counts.missing, color: '#F43F5E' },
  ];
  const prioChartData = [
    { name: 'High', count: pendingQs.filter((q) => q.priority === 'high').length },
    { name: 'Medium', count: pendingQs.filter((q) => q.priority === 'medium').length },
    { name: 'Low', count: pendingQs.filter((q) => q.priority === 'low').length },
  ];
  const readinessBarData = r.score_breakdown.map((b) => ({
    name: b.criterion.split(' ').slice(0, 2).join(' '),
    earned: b.earned,
    max: b.max,
  }));

  const sectionLabels = guide?.diagrams?.section_labels || {};

  return (
    <div className="space-y-6 pb-12">
      {/* Workspace Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="font-mono px-2.5 py-0.5 rounded-md bg-slate-200/80 dark:bg-navy-800 text-slate-700 dark:text-slate-200">
              {project.id}
            </span>
            <span className="px-2.5 py-0.5 rounded-md bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-cyan-300 font-bold">
              v{project.current_version}
            </span>
            <span className="px-2.5 py-0.5 rounded-md bg-violet-50 dark:bg-violet-950/50 text-violet-700 dark:text-violet-300 font-semibold">
              {project.detected_language_label}
            </span>
            <span className="px-2.5 py-0.5 rounded-md bg-slate-100 dark:bg-navy-800 text-slate-700 dark:text-slate-300 capitalize">
              {project.domain.replace('_', ' ')}
            </span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-white mt-2">{project.name}</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1 max-w-3xl">{project.analysis_notes}</p>
        </div>

        <div className="flex flex-wrap items-center gap-2 no-print">
          <button onClick={() => copyText(buildFullBriefMarkdown(), 'Complete brief copied!')} className="btn-secondary py-2 px-3.5 text-sm">
            <Copy className="w-4 h-4" /> {labels.actions.copyBrief}
          </button>
          <button onClick={handleDownloadChecklist} className="btn-secondary py-2 px-3.5 text-sm">
            <Download className="w-4 h-4" /> {labels.actions.checklist}
          </button>
          <a href={api.exportPdfUrl(project.id)} target="_blank" rel="noreferrer" className="btn-primary py-2 px-4 text-sm">
            <Download className="w-4 h-4" /> {labels.actions.exportPdf}
          </a>
        </div>
      </div>

      {/* Scrollable Workspace Tabs */}
      <div className="flex overflow-x-auto gap-1 pb-1 border-b border-slate-200 dark:border-navy-800 no-print">
        {TAB_DEFS.map((tb) => {
          const Icon = tb.icon;
          const active = tab === tb.id;
          return (
            <button
              key={tb.id}
              onClick={() => switchTab(tb.id)}
              className={`shrink-0 inline-flex items-center gap-2 px-3.5 py-2.5 rounded-t-xl text-sm font-semibold border-b-2 transition ${
                active
                  ? 'border-blue-600 text-blue-700 dark:text-cyan-300 bg-blue-50/70 dark:bg-navy-900'
                  : 'border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100/70 dark:hover:bg-navy-900/50'
              }`}
            >
              <Icon className="w-4 h-4" />
              {labels.tabs?.[tb.id] || tb.id}
              {tb.id === 'clarifications' && pendingQs.length > 0 && (
                <span className="px-1.5 py-0 rounded-full text-xs bg-orange-500 text-white">{pendingQs.length}</span>
              )}
              {tb.id === 'requirements' && openConflicts.length > 0 && (
                <span className="px-1.5 py-0 rounded-full text-xs bg-rose-500 text-white">{openConflicts.length}</span>
              )}
            </button>
          );
        })}
      </div>

      {/* ===================== OVERVIEW TAB ===================== */}
      {tab === 'overview' && (
        <div className="space-y-5">
          {openConflicts.length > 0 && (
            <div className="p-4 rounded-2xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900/70 flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-start gap-2.5 text-sm text-rose-800 dark:text-rose-200">
                <ShieldAlert className="w-5 h-5 shrink-0 mt-0.5" />
                <div>
                  <strong>{openConflicts.length} Potential Conflict(s) Detected!</strong> Resolve contradictory statements before coding.
                </div>
              </div>
              <button onClick={() => switchTab('requirements')} className="btn-secondary py-1.5 px-3 text-xs border-rose-300 dark:border-rose-800">
                Resolve Conflicts
              </button>
            </div>
          )}

          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
            <StatCard label="Readiness Index" value={`${r.score}/100`} sub={r.label} grad="from-blue-600 to-cyan-500" icon={Gauge} onClick={() => switchTab('visualisations')} />
            <StatCard label={labels.status.cleared} value={r.counts.cleared} sub="Click to filter" grad="from-emerald-500 to-teal-500" icon={CheckCircle2} onClick={() => { setReqFilter('cleared'); switchTab('requirements'); }} />
            <StatCard label={labels.status.unclear} value={r.counts.unclear} sub="Click to inspect" grad="from-amber-400 to-orange-500" icon={HelpCircle} onClick={() => { setReqFilter('unclear'); switchTab('requirements'); }} />
            <StatCard label={labels.status.missing} value={r.counts.missing} sub="Click to review" grad="from-rose-500 to-pink-500" icon={AlertTriangle} onClick={() => { setReqFilter('missing'); switchTab('requirements'); }} />
            <StatCard label="Pending Questions" value={r.counts.pending_questions} sub={`${clarProgress}% clarified`} grad="from-violet-600 to-indigo-500" icon={MessageSquare} onClick={() => switchTab('clarifications')} />
          </div>

          <div className="grid lg:grid-cols-3 gap-5">
            <div className="lg:col-span-2 space-y-4">
              <div className="card p-6 space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-base text-slate-900 dark:text-white">Original Project Brief</h3>
                  <button onClick={() => setEditingBrief((v) => !v)} className="text-sm font-semibold text-blue-600 dark:text-cyan-400 flex items-center gap-1">
                    <Pencil className="w-3.5 h-3.5" /> {editingBrief ? labels.actions.cancel : 'Edit'}
                  </button>
                </div>
                {editingBrief ? (
                  <div className="space-y-2.5">
                    <textarea className="input-field text-sm" rows={4} value={briefDraft} onChange={(e) => setBriefDraft(e.target.value)} />
                    <button onClick={handleSaveBrief} className="btn-primary py-2 text-sm"><Save className="w-4 h-4" /> {labels.actions.save}</button>
                  </div>
                ) : (
                  <p className="text-sm sm:text-base text-slate-700 dark:text-slate-200 whitespace-pre-line bg-slate-50 dark:bg-navy-950/60 p-4 rounded-xl border border-slate-200/60 dark:border-navy-800">
                    {project.original_brief}
                  </p>
                )}
                <div className="grid sm:grid-cols-2 gap-3 text-sm pt-2">
                  <InfoCell label="Objective" value={project.objective} />
                  <InfoCell label="Target Users" value={project.target_users?.join(', ') || 'To be confirmed'} />
                  <InfoCell label="Timeline (Assumption Firewall)" value={project.timeline} />
                  <InfoCell label="Budget (Assumption Firewall)" value={project.budget} />
                </div>
              </div>

              <div className="card p-6 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h3 className="font-bold text-base text-slate-900 dark:text-white">Interactive Deliverables Checklist</h3>
                    <div className="text-xs text-slate-500 dark:text-slate-400">{delivDone} of {delivTotal} checked off</div>
                  </div>
                  <button onClick={handleDownloadChecklist} className="text-sm font-semibold text-blue-600 dark:text-cyan-400 hover:underline">
                    Export .md
                  </button>
                </div>
                <div className="h-2 rounded-full bg-slate-100 dark:bg-navy-800 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-blue-600 via-teal-500 to-emerald-500 transition-all duration-300"
                    style={{ width: `${delivTotal ? Math.round((delivDone / delivTotal) * 100) : 0}%` }}
                  />
                </div>
                <div className="grid sm:grid-cols-2 gap-2.5">
                  {(project.deliverables || []).map((d, i) => {
                    const ck = `${project.id}_${i}`;
                    const done = !!checkedDelivs[ck];
                    return (
                      <button
                        key={i}
                        type="button"
                        onClick={() => setCheckedDelivs((prev) => ({ ...prev, [ck]: !prev[ck] }))}
                        className={`text-left flex items-start gap-2.5 p-3.5 rounded-xl border transition-all ${
                          done
                            ? 'bg-emerald-50/80 dark:bg-emerald-950/30 border-emerald-300 dark:border-emerald-700'
                            : 'bg-slate-50 dark:bg-navy-950/60 border-slate-200/70 dark:border-navy-800 hover:border-blue-400'
                        }`}
                      >
                        <CheckCircle2 className={`w-5 h-5 shrink-0 mt-0.5 transition ${done ? 'text-emerald-600 dark:text-emerald-400 scale-110' : 'text-slate-300 dark:text-slate-600'}`} />
                        <div>
                          <div className={`font-semibold text-sm ${done ? 'line-through text-emerald-800 dark:text-emerald-300' : 'text-slate-800 dark:text-slate-100'}`}>{d.title}</div>
                          <div className="text-xs text-slate-500 dark:text-slate-400">{d.note}</div>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            </div>

            <div className="card p-6 space-y-4">
              <div className="flex items-center gap-4">
                <ReadinessRing score={r.score} isReady={r.is_ready} />
                <div>
                  <h3 className="font-bold text-base text-slate-900 dark:text-white">Readiness Score</h3>
                  <div className={`text-xs font-bold mt-0.5 ${r.is_ready ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-400'}`}>
                    {r.label}
                  </div>
                </div>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">{r.disclaimer}</p>
              <div className="space-y-3.5">
                {r.score_breakdown.map((b, idx) => {
                  const barGrads = ['from-emerald-500 to-teal-500', 'from-blue-600 to-cyan-500', 'from-violet-600 to-fuchsia-500', 'from-amber-500 to-orange-500'];
                  return (
                  <div key={b.criterion} className="space-y-1">
                    <div className="flex justify-between text-xs sm:text-sm">
                      <span className="font-medium text-slate-700 dark:text-slate-200">{b.criterion}</span>
                      <span className="font-mono font-bold text-slate-900 dark:text-white">{b.earned}/{b.max}</span>
                    </div>
                    <div className="h-2.5 rounded-full bg-slate-100 dark:bg-navy-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full bg-gradient-to-r ${barGrads[idx % barGrads.length]} transition-all duration-500`}
                        style={{ width: `${Math.round((b.earned / b.max) * 100)}%` }}
                      />
                    </div>
                    <div className="text-xs text-slate-400">{b.detail}</div>
                  </div>
                  );
                })}
              </div>
              {r.blockers.length > 0 && (
                <div className="p-3.5 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/60 text-xs sm:text-sm text-amber-800 dark:text-amber-200 space-y-1">
                  <div className="font-bold">Readiness Blockers:</div>
                  {r.blockers.map((bl, i) => (
                    <div key={i}>• {bl}</div>
                  ))}
                </div>
              )}
              <button onClick={() => switchTab('clarifications')} className="btn-primary w-full text-sm">
                Answer Pending Questions ({pendingQs.length})
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ===================== REQUIREMENTS TAB ===================== */}
      {tab === 'requirements' && (
        <div className="space-y-5">
          {project.conflicts.length > 0 && (
            <div className="space-y-2.5">
              <h3 className="text-base font-bold text-rose-700 dark:text-rose-300 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5" /> Conflict & Contradiction Detector
              </h3>
              {project.conflicts.map((c) => (
                <ConflictCard key={c.id} conflict={c} onResolve={handleResolveConflict} />
              ))}
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-2">
              {['all', 'cleared', 'unclear', 'missing'].map((f) => (
                <button
                  key={f}
                  onClick={() => setReqFilter(f)}
                  className={`px-3.5 py-2 rounded-xl text-sm font-semibold border transition capitalize ${
                    reqFilter === f
                      ? 'bg-blue-600 text-white border-blue-600'
                      : 'bg-white dark:bg-navy-900 border-slate-200 dark:border-navy-700 text-slate-700 dark:text-slate-200'
                  }`}
                >
                  {f === 'all' ? 'All' : labels.status[f]} ({f === 'all' ? project.requirements.length : project.requirements.filter((x) => x.status === f).length})
                </button>
              ))}
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <div className="inline-flex rounded-xl border border-slate-200 dark:border-navy-700 p-0.5 bg-slate-100 dark:bg-navy-900">
                <button
                  onClick={() => setReqView('cards')}
                  className={`inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-bold transition ${reqView === 'cards' ? 'bg-white dark:bg-blue-600 text-blue-700 dark:text-white shadow-sm' : 'text-slate-500 dark:text-slate-300'}`}
                >
                  <LayoutGrid className="w-3.5 h-3.5" /> Cards
                </button>
                <button
                  onClick={() => setReqView('table')}
                  className={`inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-bold transition ${reqView === 'table' ? 'bg-white dark:bg-blue-600 text-blue-700 dark:text-white shadow-sm' : 'text-slate-500 dark:text-slate-300'}`}
                >
                  <Table2 className="w-3.5 h-3.5" /> Table
                </button>
              </div>
              <div className="relative">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  className="input-field pl-9 py-2 text-sm w-48"
                  placeholder="Filter requirements…"
                  value={reqSearch}
                  onChange={(e) => setReqSearch(e.target.value)}
                />
              </div>
              <button onClick={() => setShowAddReq((v) => !v)} className="btn-primary py-2 px-3.5 text-sm">
                <Plus className="w-4 h-4" /> Add
              </button>
            </div>
          </div>

          {showAddReq && (
            <form onSubmit={handleAddReq} className="card p-5 space-y-3 border-blue-300 dark:border-blue-700">
              <div className="text-sm font-bold text-slate-700 dark:text-slate-200">Add Manual Requirement</div>
              <input className="input-field" placeholder="Requirement title" value={newReq.title} onChange={(e) => setNewReq({ ...newReq, title: e.target.value })} required />
              <textarea className="input-field" rows={2} placeholder="Description / measurable details" value={newReq.description} onChange={(e) => setNewReq({ ...newReq, description: e.target.value })} />
              <div className="flex flex-wrap gap-2">
                <select className="input-field w-auto" value={newReq.status} onChange={(e) => setNewReq({ ...newReq, status: e.target.value })}>
                  <option value="cleared">{labels.status.cleared}</option>
                  <option value="unclear">{labels.status.unclear}</option>
                  <option value="missing">{labels.status.missing}</option>
                </select>
                <select className="input-field w-auto" value={newReq.priority} onChange={(e) => setNewReq({ ...newReq, priority: e.target.value })}>
                  <option value="high">High</option>
                  <option value="medium">Medium</option>
                  <option value="low">Low</option>
                </select>
                <select className="input-field w-auto" value={newReq.approval_state} onChange={(e) => setNewReq({ ...newReq, approval_state: e.target.value })}>
                  <option value="user_approved">{labels.approval.user_approved}</option>
                  <option value="user_fact">{labels.approval.user_fact}</option>
                  <option value="ai_suggestion">{labels.approval.ai_suggestion}</option>
                </select>
                <button type="submit" className="btn-primary py-2 text-sm">{labels.actions.save}</button>
              </div>
            </form>
          )}

          {filteredReqs.length === 0 ? (
            <div className="card p-8 text-center text-sm text-slate-500">No requirements match the current filter.</div>
          ) : reqView === 'table' ? (
            <div className="card overflow-hidden animate-in-soft">
              <div className="overflow-x-auto">
                <table className="br-table">
                  <thead>
                    <tr>
                      <th><button onClick={() => toggleSort('status')} className="inline-flex items-center gap-1 uppercase">Status <ArrowUpDown className="w-3 h-3" /></button></th>
                      <th><button onClick={() => toggleSort('priority')} className="inline-flex items-center gap-1 uppercase">Priority <ArrowUpDown className="w-3 h-3" /></button></th>
                      <th><button onClick={() => toggleSort('title')} className="inline-flex items-center gap-1 uppercase">Requirement <ArrowUpDown className="w-3 h-3" /></button></th>
                      <th>Category</th>
                      <th>Approval</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredReqs.map((req) => {
                      const isExp = expandedRowId === req.id;
                      return (
                        <React.Fragment key={req.id}>
                          <tr
                            onClick={() => setExpandedRowId(isExp ? null : req.id)}
                            className="cursor-pointer"
                          >
                            <td className="w-32"><StatusBadge status={req.status} labels={labels.status} /></td>
                            <td className="w-24"><PriorityBadge priority={req.priority || 'medium'} /></td>
                            <td>
                              <div className="font-bold text-slate-900 dark:text-white">{req.title}</div>
                              <div className="text-xs text-slate-500 dark:text-slate-400 line-clamp-1 mt-0.5">{req.description}</div>
                            </td>
                            <td className="text-xs uppercase font-semibold text-slate-500 dark:text-slate-300">{req.category}</td>
                            <td><ApprovalBadge state={req.approval_state} labels={labels.approval} /></td>
                          </tr>
                          {isExp && (
                            <tr className="bg-blue-50/40 dark:bg-navy-950/60">
                              <td colSpan={5} className="p-4 space-y-2 text-sm">
                                <div><strong>Description:</strong> {req.description}</div>
                                {req.source_sentence && <div className="italic text-slate-600 dark:text-slate-300"><strong>Source Quote:</strong> “{req.source_sentence}”</div>}
                                <div className="text-xs text-slate-500 dark:text-slate-400"><strong>Reason:</strong> {req.classification_reason}</div>
                                <div className="flex flex-wrap gap-2 pt-1" onClick={(e) => e.stopPropagation()}>
                                  {['cleared', 'unclear', 'missing'].map((st) => (
                                    <button
                                      key={st}
                                      onClick={() => handleUpdateReq(req.id, { status: st, approval_state: st === 'cleared' ? 'user_approved' : req.approval_state })}
                                      className={`px-3 py-1 rounded-full text-xs font-bold border transition ${req.status === st ? 'bg-blue-600 text-white border-blue-600' : 'bg-white dark:bg-navy-900 border-slate-300 dark:border-navy-700'}`}
                                    >
                                      Set {labels.status[st]}
                                    </button>
                                  ))}
                                </div>
                              </td>
                            </tr>
                          )}
                        </React.Fragment>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="grid gap-4">
              {filteredReqs.map((req) => (
                <RequirementCard
                  key={req.id}
                  req={req}
                  labels={labels}
                  onUpdate={handleUpdateReq}
                  onDelete={handleDeleteReq}
                  onCopy={(txt) => copyText(txt, 'Requirement copied!')}
                />
              ))}
            </div>
          )}
        </div>
      )}

      {/* ===================== CLARIFICATIONS TAB ===================== */}
      {tab === 'clarifications' && (
        <div className="space-y-5">
          {/* Clarification Progress Bar */}
          <div className="card p-5 space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
              <span className="font-bold text-slate-900 dark:text-white">{labels.clarifications.progress}</span>
              <span className="font-mono font-bold text-blue-600 dark:text-cyan-400">
                {resolvedQs.length} / {project.questions.length} ({clarProgress}%)
              </span>
            </div>
            <div className="h-3 rounded-full bg-slate-100 dark:bg-navy-800 overflow-hidden">
              <div
                className="h-full rounded-full bg-gradient-to-r from-blue-600 via-violet-500 to-emerald-500 transition-all duration-300"
                style={{ width: `${clarProgress}%` }}
              />
            </div>
          </div>

          {pendingOverride && (
            <div className="card p-5 border-2 border-orange-400 bg-orange-50 dark:bg-orange-950/30 space-y-3">
              <div className="font-bold text-base text-orange-800 dark:text-orange-200 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5" /> Conflict With Earlier Approved Decision
              </div>
              <p className="text-sm text-orange-800/90 dark:text-orange-200/90">{pendingOverride.conflict.message}</p>
              <div className="flex gap-2">
                <button
                  onClick={() => handleAnswer(pendingOverride.qId, { answer: pendingOverride.answerText, confirm_override: true })}
                  className="btn-primary py-2 text-sm"
                >
                  Confirm & Supersede Old Decision
                </button>
                <button onClick={() => setPendingOverride(null)} className="btn-secondary py-2 text-sm">
                  Keep Previous Decision
                </button>
              </div>
            </div>
          )}

          <div className="space-y-3.5">
            <h3 className="font-bold text-lg text-slate-900 dark:text-white">
              {labels.clarifications.pendingTitle} ({pendingQs.length})
            </h3>
            {pendingQs.length === 0 ? (
              <div className="card p-8 text-center text-base font-medium text-emerald-600 dark:text-emerald-400">
                {labels.clarifications.allDone}
              </div>
            ) : (
              pendingQs.map((q) => (
                <QuestionInteractiveCard
                  key={q.id}
                  q={q}
                  labels={labels}
                  draftValue={draftAnswers[q.id] || ''}
                  onDraftChange={(val) => setDraftAnswers((d) => ({ ...d, [q.id]: val }))}
                  onSubmit={(opts) => handleAnswer(q.id, opts)}
                  isEditing={false}
                />
              ))
            )}
          </div>

          {resolvedQs.length > 0 && (
            <div className="space-y-3 pt-4">
              <h3 className="font-bold text-lg text-slate-700 dark:text-slate-200">
                {labels.clarifications.resolvedTitle} ({resolvedQs.length})
              </h3>
              {resolvedQs.map((q) =>
                editingQId === q.id ? (
                  <QuestionInteractiveCard
                    key={q.id}
                    q={q}
                    labels={labels}
                    draftValue={draftAnswers[q.id] ?? q.answer_text}
                    onDraftChange={(val) => setDraftAnswers((d) => ({ ...d, [q.id]: val }))}
                    onSubmit={(opts) => handleAnswer(q.id, { ...opts, is_edit: true })}
                    isEditing
                    onCancelEdit={() => setEditingQId(null)}
                  />
                ) : (
                  <div key={q.id} className="card p-5 bg-slate-50/80 dark:bg-navy-950/50 space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-semibold text-sm sm:text-base text-slate-800 dark:text-slate-100">{q.question_text}</span>
                      <div className="flex items-center gap-2">
                        <span className="px-2.5 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 uppercase text-xs font-bold">
                          {q.status}
                        </span>
                        <button
                          onClick={() => {
                            setDraftAnswers((d) => ({ ...d, [q.id]: q.answer_text }));
                            setEditingQId(q.id);
                          }}
                          className="btn-secondary py-1 px-2.5 text-xs"
                        >
                          <Pencil className="w-3.5 h-3.5" /> {labels.actions.editAnswer}
                        </button>
                      </div>
                    </div>
                    <div className="text-sm text-slate-700 dark:text-slate-200">
                      <strong>Saved Answer:</strong> {q.answer_text || 'Skipped'}
                    </div>
                    {q.answered_at && (
                      <div className="text-xs text-slate-400 flex items-center gap-1">
                        <Clock className="w-3 h-3" /> {fmtTime(q.answered_at)}
                      </div>
                    )}
                  </div>
                )
              )}
            </div>
          )}
        </div>
      )}

      {/* ===================== CHAT TAB (WITH INLINE CLARIFICATION CARDS!) ===================== */}
      {tab === 'chat' && (
        <div className="card flex flex-col h-[640px] overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-200 dark:border-navy-800 flex flex-wrap items-center justify-between gap-2 bg-slate-50/80 dark:bg-navy-950/60">
            <div>
              <div className="text-base font-bold text-slate-900 dark:text-white">
                {labels.tabs.chat} · {project.name}
              </div>
              <div className="text-xs text-slate-500 dark:text-slate-400">
                <span className="font-mono">{project.id}</span> · {pendingQs.length} pending clarification(s) synced with Clarifications tab
              </div>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <select
                className="input-field w-auto py-1.5 text-xs"
                value={threadId}
                onChange={(e) => {
                  const next = e.target.value;
                  setThreadId(next);
                  loadChat(next);
                }}
              >
                {threads.map((tid) => (
                  <option key={tid} value={tid}>Thread: {tid}</option>
                ))}
              </select>
              <button
                onClick={() => {
                  const next = `thread_${Date.now().toString(36).slice(-5)}`;
                  setThreadId(next);
                  setMessages([]);
                  onNotify('New thread started — full project memory stays available!', 'info');
                }}
                className="btn-secondary py-1.5 px-3 text-xs"
              >
                <Plus className="w-3.5 h-3.5" /> {labels.actions.newThread}
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 && (
              <div className="p-6 text-center space-y-3 text-sm text-slate-500 dark:text-slate-400">
                <p>{labels.chat.emptyHint}</p>
                <div className="flex flex-wrap justify-center gap-2">
                  {[
                    'Show pending questions',
                    'Summarize approved decisions',
                    'Add a user profile dashboard feature',
                  ].map((s) => (
                    <button
                      key={s}
                      onClick={() => handleSendChat(null, s)}
                      className="px-3 py-1.5 rounded-full bg-blue-50 dark:bg-navy-800 text-blue-700 dark:text-cyan-300 text-xs font-semibold border border-blue-200 dark:border-navy-700 hover:bg-blue-100 transition"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((m) => {
              const linkedQ = m.meta?.question_id ? qById[m.meta.question_id] : null;
              // Render interactive clarification question directly in Chat when it's a seeded question!
              if (m.meta?.event === 'clarification_question' && linkedQ) {
                if (linkedQ.status === 'pending') {
                  return (
                    <div key={m.id} className="max-w-[92%]">
                      <QuestionInteractiveCard
                        q={linkedQ}
                        labels={labels}
                        draftValue={draftAnswers[linkedQ.id] || ''}
                        onDraftChange={(val) => setDraftAnswers((d) => ({ ...d, [linkedQ.id]: val }))}
                        onSubmit={(opts) => handleAnswer(linkedQ.id, opts)}
                        compact
                      />
                      <div className="text-[11px] text-slate-400 mt-1 ml-1">{fmtTime(m.created_at)}</div>
                    </div>
                  );
                }
                return (
                  <div key={m.id} className="max-w-[88%] rounded-2xl px-4 py-3 text-sm bg-emerald-50/80 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900/60">
                    <div className="flex items-center gap-2 text-xs font-bold text-emerald-700 dark:text-emerald-300 mb-1">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Answered Clarification ({linkedQ.status})
                    </div>
                    <div className="font-medium text-slate-800 dark:text-slate-100">{linkedQ.question_text}</div>
                    <div className="text-slate-600 dark:text-slate-300 mt-1">→ <strong>{linkedQ.answer_text}</strong></div>
                    <div className="text-[11px] text-slate-400 mt-1">{fmtTime(m.created_at)}</div>
                  </div>
                );
              }

              return (
                <div key={m.id} className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div
                    className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-line ${
                      m.role === 'user'
                        ? 'bg-gradient-to-r from-blue-600 to-violet-600 text-white rounded-br-sm'
                        : 'bg-slate-100 dark:bg-navy-800 text-slate-800 dark:text-slate-100 rounded-bl-sm'
                    }`}
                  >
                    {m.content}
                    {m.role === 'assistant' && m.retrieved_context_ids?.length > 0 && (
                      <div className="mt-2 pt-1.5 border-t border-slate-200/70 dark:border-navy-700 text-xs text-slate-500 dark:text-slate-400">
                        Retrieved {m.retrieved_context_ids.length} memory record(s) from this project
                      </div>
                    )}
                  </div>
                  <div className="text-[11px] text-slate-400 mt-1 px-1">{fmtTime(m.created_at)}</div>
                </div>
              );
            })}
            <div ref={chatEndRef} />
          </div>

          <div className="px-3 pt-2 flex flex-wrap gap-1.5 border-t border-slate-100 dark:border-navy-800/80 bg-white dark:bg-navy-900">
            {['Show pending questions', 'Summarize approved decisions'].map((chip) => (
              <button
                key={chip}
                type="button"
                onClick={() => handleSendChat(null, chip)}
                className="text-xs px-2.5 py-1 rounded-full bg-slate-100 dark:bg-navy-800 text-slate-600 dark:text-slate-300 hover:bg-blue-50 hover:text-blue-700 transition"
              >
                {chip}
              </button>
            ))}
          </div>
          <form onSubmit={handleSendChat} className="p-3 flex gap-2 bg-white dark:bg-navy-900">
            <input
              className="input-field flex-1 text-sm"
              placeholder={labels.chat.placeholder}
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
            />
            <button type="submit" disabled={chatLoading} className="btn-primary px-5 text-sm">
              {chatLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              {labels.actions.send}
            </button>
          </form>
        </div>
      )}

      {/* ===================== MEMORY TAB ===================== */}
      {tab === 'memory' && (
        <div className="space-y-5">
          <div className="card p-6 space-y-3">
            <div>
              <h3 className="font-bold text-base text-slate-900 dark:text-white">
                Isolated Project Memory ({project.memory_items.length} records)
              </h3>
              <p className="text-sm text-slate-500 dark:text-slate-400">
                Strictly scoped to <span className="font-mono">{project.id}</span>. Zero information leaks across projects.
              </p>
            </div>
            <form onSubmit={handleMemorySearch} className="flex gap-2">
              <input
                className="input-field flex-1 text-sm"
                placeholder="Search this project's memory using TF-IDF similarity…"
                value={memoryQuery}
                onChange={(e) => setMemoryQuery(e.target.value)}
              />
              <button type="submit" className="btn-primary py-2 text-sm">
                <Search className="w-4 h-4" /> Retrieve
              </button>
            </form>
            {memoryHits.length > 0 && (
              <div className="space-y-2 pt-2">
                <div className="text-xs font-bold text-blue-600 dark:text-cyan-400">Top Retrieved Context Hits:</div>
                {memoryHits.map((h) => (
                  <div key={h.id} className="p-3 rounded-xl bg-blue-50/70 dark:bg-navy-800 text-sm flex justify-between gap-3">
                    <span className="text-slate-800 dark:text-slate-100">{h.text}</span>
                    <span className="font-mono text-xs text-blue-600 dark:text-cyan-300 shrink-0">score {h.score}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="grid md:grid-cols-2 gap-5">
            <div className="space-y-2.5">
              <h4 className="font-bold text-base text-slate-800 dark:text-slate-100">Approved Decisions ({project.decisions.length})</h4>
              {project.decisions.length === 0 ? (
                <div className="card p-5 text-sm text-slate-500">No approved decisions logged yet. Answer clarifications to lock them into memory.</div>
              ) : (
                project.decisions.map((d) => (
                  <div key={d.id} className={`card p-4 text-sm space-y-1 ${d.superseded_by ? 'opacity-50 line-through' : ''}`}>
                    <div className="font-bold text-emerald-700 dark:text-emerald-400">{d.topic}</div>
                    <div className="text-slate-800 dark:text-slate-100 font-medium">{d.decision_value}</div>
                    <div className="text-xs text-slate-400">{d.superseded_by ? 'Superseded by newer decision' : `Source: ${d.source}`}</div>
                  </div>
                ))
              )}
            </div>
            <div className="space-y-2.5">
              <h4 className="font-bold text-base text-slate-800 dark:text-slate-100">Memory Timeline</h4>
              {project.memory_items.map((m) => (
                <div key={m.id} className="card p-4 text-sm space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-slate-800 dark:text-slate-100">{m.title || m.memory_type}</span>
                    <ApprovalBadge state={m.approval_state} labels={labels.approval} />
                  </div>
                  <p className="text-slate-600 dark:text-slate-300">{m.content}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ===================== PROJECT GUIDE TAB ===================== */}
      {tab === 'guide' && (
        <div className="space-y-5">
          {project.guide_outdated && guide && (
            <div className="p-4 rounded-2xl bg-amber-50 dark:bg-amber-950/40 border border-amber-300 dark:border-amber-800 text-sm text-amber-800 dark:text-amber-200 flex flex-wrap items-center justify-between gap-3">
              <span>{labels.guideOutdated}</span>
              <button onClick={handleGenerateGuide} className="btn-primary py-1.5 px-3.5 text-xs">
                {labels.actions.regenerateGuide}
              </button>
            </div>
          )}

          <div className="card p-6 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">Grounded 25-Section Project Guide</h3>
              <p className="text-sm text-slate-500 dark:text-slate-400">
                Built strictly from your confirmed requirements & answers. No unnecessary ML or invented APIs/papers.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              {allGuides.length > 1 && (
                <select
                  className="input-field w-auto py-2 text-xs"
                  value={guide?.id || ''}
                  onChange={(e) => setSelectedGuideId(e.target.value)}
                >
                  {allGuides.map((g) => (
                    <option key={g.id} value={g.id}>Guide v{g.version} ({fmtTime(g.created_at)})</option>
                  ))}
                </select>
              )}
              <button onClick={handleGenerateGuide} disabled={guideLoading} className="btn-primary text-sm">
                {guideLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                {guide ? labels.actions.regenerateGuide : labels.actions.generateGuide}
              </button>
              {guide && (
                <>
                  <button
                    onClick={() => {
                      if (!editingGuide) setGuideDraft(JSON.stringify(guide.sections, null, 2));
                      setEditingGuide((v) => !v);
                    }}
                    className="btn-secondary text-sm"
                  >
                    <Pencil className="w-4 h-4" /> {editingGuide ? labels.actions.cancel : 'Edit'}
                  </button>
                  <button onClick={() => copyText(JSON.stringify(guide.sections, null, 2), 'Full guide copied!')} className="btn-secondary text-sm">
                    <Copy className="w-4 h-4" /> Copy
                  </button>
                </>
              )}
            </div>
          </div>

          {!guide ? (
            <div className="card p-10 text-center space-y-2 border-dashed">
              <BookOpen className="w-10 h-10 text-slate-400 mx-auto" />
              <p className="text-base text-slate-600 dark:text-slate-300">
                Click <strong>{labels.actions.generateGuide}</strong> to create your tailored 25-section guide.
              </p>
            </div>
          ) : editingGuide ? (
            <div className="card p-4 space-y-3">
              <textarea className="input-field font-mono text-xs min-h-[420px]" value={guideDraft} onChange={(e) => setGuideDraft(e.target.value)} />
              <button onClick={handleSaveGuideEdit} className="btn-primary text-sm"><Save className="w-4 h-4" /> Save Edited Guide</button>
            </div>
          ) : (
            <GuideRenderer
              sections={guide.sections}
              sectionLabels={sectionLabels}
              onCopy={copyText}
            />
          )}
        </div>
      )}

      {/* ===================== ARCHITECTURE TAB ===================== */}
      {tab === 'architecture' && (
        <div className="space-y-5">
          <ArchitectureVisual
            project={project}
            tables={guide?.sections?.['13_database_design'] || []}
            mermaidText={
              guide?.diagrams?.architecture_mermaid ||
              `flowchart LR\n    U["Users"] --> FE["React + Vite UI"]\n    FE --> API["FastAPI Backend"]\n    API --> DB[("PostgreSQL Database")]`
            }
            onCopy={(txt) => copyText(txt, 'Mermaid diagram copied!')}
          />

          <div className="grid md:grid-cols-2 gap-4">
            <div className="card p-5 space-y-2">
              <h4 className="font-bold text-base text-slate-900 dark:text-white">Workflow Diagram (Mermaid)</h4>
              <pre className="p-3.5 rounded-xl bg-navy-950 text-cyan-200 text-xs overflow-x-auto">
                {guide?.diagrams?.workflow_mermaid || 'Generate Project Guide to populate the workflow Mermaid diagram.'}
              </pre>
            </div>
            <div className="card p-5 space-y-2">
              <h4 className="font-bold text-base text-slate-900 dark:text-white">Database ER Diagram (Mermaid)</h4>
              <pre className="p-3.5 rounded-xl bg-navy-950 text-violet-200 text-xs overflow-x-auto">
                {guide?.diagrams?.er_mermaid || 'Generate Project Guide to compute relational tables & ER Mermaid diagram.'}
              </pre>
            </div>
          </div>

          <div className="card p-5 space-y-2">
            <h4 className="font-bold text-base text-slate-900 dark:text-white">AI/ML Necessity Check</h4>
            <p className="text-sm text-slate-600 dark:text-slate-300">
              <strong>Needs ML?</strong> {project.needs_ml ? 'Yes (relevant to stated scope)' : 'No (deterministic software recommended)'} — {project.ml_justification}
            </p>
          </div>
        </div>
      )}

      {/* ===================== RESEARCH TAB ===================== */}
      {tab === 'research' && (
        <ResearchPanel key={project.id} initialQuery={project.suggested_research_query || ''} labels={labels} onNotify={onNotify} />
      )}

      {/* ===================== DATASETS TAB ===================== */}
      {tab === 'datasets' && (
        <div className="space-y-5">
          {!datasets?.needs_ml ? (
            <div className="card p-8 text-center space-y-3 border-emerald-200 dark:border-emerald-900/60 bg-emerald-50/40 dark:bg-emerald-950/20">
              <CheckCircle2 className="w-10 h-10 text-emerald-500 mx-auto" />
              <h3 className="text-lg font-bold text-slate-900 dark:text-white">
                {datasets?.status || labels.noDatasetRequired}
              </h3>
              <p className="text-sm text-slate-600 dark:text-slate-300 max-w-2xl mx-auto">
                {datasets?.reason || 'Standard websites, portfolios, e-commerce sites, and CRUD applications do not require ML training datasets.'}
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400">{datasets?.note}</p>
            </div>
          ) : (
            <>
              <div className="card p-6 space-y-2">
                <h3 className="text-lg font-bold text-slate-900 dark:text-white">{datasets.status}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-300">{datasets.reason}</p>
              </div>
              {datasets.task_profile && (
                <div className="card p-6 grid sm:grid-cols-2 gap-4 text-sm">
                  <InfoCell label="Domain" value={datasets.task_profile.domain} />
                  <InfoCell label="Prediction Task" value={datasets.task_profile.prediction_task} />
                  <InfoCell label="Expected Input Features" value={datasets.task_profile.expected_input_features?.join(', ')} />
                  <InfoCell label="Target Variable" value={datasets.task_profile.target_variable} />
                  <InfoCell label="Data Format" value={datasets.task_profile.recommended_format} />
                  <InfoCell label="Important Limitations" value={datasets.task_profile.limitations} />
                </div>
              )}
              <div className="grid sm:grid-cols-2 gap-4">
                {(datasets.portals || []).map((p) => (
                  <div key={p.name} className="card p-5 space-y-2">
                    <h4 className="font-bold text-base text-slate-900 dark:text-white">{p.name}</h4>
                    <p className="text-sm text-slate-600 dark:text-slate-300">{p.licence_note}</p>
                    <a href={p.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 text-sm font-semibold text-blue-600 dark:text-cyan-400 hover:underline">
                      Visit Official Portal <ExternalLink className="w-4 h-4" />
                    </a>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      )}

      {/* ===================== VISUALISATIONS TAB ===================== */}
      {tab === 'visualisations' && (
        <div className="grid lg:grid-cols-2 gap-5">
          <div className="card p-6 space-y-3">
            <h3 className="font-bold text-base text-slate-900 dark:text-white">Requirement Status Distribution</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={statusChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={85} label>
                    {statusChartData.map((entry) => (
                      <Cell key={entry.name} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card p-6 space-y-3">
            <h3 className="font-bold text-base text-slate-900 dark:text-white">Pending Clarification Priorities</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={prioChartData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="name" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2563EB" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card p-6 lg:col-span-2 space-y-3">
            <h3 className="font-bold text-base text-slate-900 dark:text-white">Readiness Breakdown (Earned vs. Max Points)</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={readinessBarData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="earned" fill="#10B981" radius={[6, 6, 0, 0]} />
                  <Bar dataKey="max" fill="#CBD5E1" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-xs text-slate-400">
              Live database state for {project.name}. No synthetic metrics or fake model accuracy charts are displayed.
            </p>
          </div>
        </div>
      )}

      {/* ===================== VERSIONS TAB ===================== */}
      {tab === 'versions' && (
        <div className="space-y-5">
          <form onSubmit={handleReanalyze} className="card p-6 space-y-3">
            <h3 className="font-bold text-base text-slate-900 dark:text-white">Update Scope & Track Version Diff</h3>
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Previously user-approved requirements are preserved automatically and never silently overwritten.
            </p>
            <input className="input-field max-w-sm" value={reLabel} onChange={(e) => setReLabel(e.target.value)} placeholder="Version label (e.g., Added payment gateway)" />
            <textarea className="input-field text-sm" rows={3} value={reBrief} onChange={(e) => setReBrief(e.target.value)} />
            <button type="submit" disabled={reLoading} className="btn-primary text-sm">
              {reLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
              Re-Analyze & Create v{project.current_version + 1}
            </button>
          </form>

          <div className="space-y-3">
            {project.versions.map((v) => (
              <div key={v.id} className="card p-5 space-y-2 text-sm">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-bold text-slate-900 dark:text-white text-base">
                    v{v.version_number} — {v.label}
                  </div>
                  <span className="font-mono text-xs text-slate-400">{v.change_summary}</span>
                </div>
                <p className="text-slate-600 dark:text-slate-300">{v.impact_analysis}</p>
                <div className="flex flex-wrap gap-2 pt-1 text-xs font-semibold">
                  {v.added_items?.length > 0 && (
                    <span className="px-2.5 py-0.5 rounded bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300">
                      +{v.added_items.length} added
                    </span>
                  )}
                  {v.modified_items?.length > 0 && (
                    <span className="px-2.5 py-0.5 rounded bg-amber-50 text-amber-700 dark:bg-amber-950/50 dark:text-amber-300">
                      ~{v.modified_items.length} modified
                    </span>
                  )}
                  {v.removed_items?.length > 0 && (
                    <span className="px-2.5 py-0.5 rounded bg-rose-50 text-rose-700 dark:bg-rose-950/50 dark:text-rose-300">
                      -{v.removed_items.length} removed
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function QuestionInteractiveCard({ q, labels, draftValue, onDraftChange, onSubmit, compact = false, isEditing = false, onCancelEdit }) {
  const isDate = q.input_type === 'date' || (q.question_key || '').includes('deadline');
  return (
    <div className={`card ${compact ? 'p-4 border-l-4 border-l-blue-500' : 'p-5'} space-y-3`}>
      <div className="flex flex-wrap items-center gap-2">
        <PriorityBadge priority={q.priority} />
        <span className="text-xs uppercase tracking-wider text-slate-400 font-semibold">{q.impact_area}</span>
      </div>
      <h4 className={`font-bold text-slate-900 dark:text-white ${compact ? 'text-sm' : 'text-base'}`}>{q.question_text}</h4>
      {!compact && q.priority_reason && (
        <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400">
          <strong>{labels.clarifications.whyPriority}</strong> {q.priority_reason}
        </p>
      )}

      {q.suggested_options?.length > 0 && (
        <div className="space-y-1.5">
          <div className="text-xs font-semibold text-violet-600 dark:text-violet-300">
            {labels.clarifications.aiOptions}
          </div>
          <div className="flex flex-wrap gap-1.5">
            {q.suggested_options.map((opt) => (
              <button
                key={opt}
                type="button"
                onClick={() => onDraftChange(opt)}
                className={`text-xs sm:text-sm px-3 py-1.5 rounded-full border transition ${
                  draftValue === opt
                    ? 'bg-blue-600 text-white border-blue-600 font-semibold'
                    : 'border-violet-200 dark:border-violet-800/70 bg-violet-50/70 dark:bg-violet-950/40 text-violet-700 dark:text-violet-200 hover:bg-violet-100'
                }`}
              >
                {opt}
              </button>
            ))}
          </div>
        </div>
      )}

      {isDate && (
        <div className="flex flex-wrap items-center gap-2 text-xs text-slate-600 dark:text-slate-300">
          <Calendar className="w-4 h-4 text-blue-600" />
          <span>{labels.clarifications.dateLabel}</span>
          <input
            type="date"
            className="input-field w-auto py-1.5 text-sm"
            onChange={(e) => e.target.value && onDraftChange(e.target.value)}
          />
        </div>
      )}

      <div className="flex flex-wrap gap-2 pt-1">
        <input
          className="input-field flex-1 min-w-[200px] text-sm"
          placeholder={labels.clarifications.customPlaceholder}
          value={draftValue}
          onChange={(e) => onDraftChange(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && onSubmit({ answer: draftValue })}
        />
        <button onClick={() => onSubmit({ answer: draftValue })} className="btn-primary py-2 text-sm">
          {isEditing ? labels.actions.updateAnswer : labels.actions.confirmAnswer}
        </button>
        {isEditing ? (
          <button onClick={onCancelEdit} className="btn-secondary py-2 text-sm">{labels.actions.cancel}</button>
        ) : (
          <>
            <button onClick={() => onSubmit({ mark_unknown: true })} className="btn-secondary py-2 text-sm">
              {labels.actions.unknown}
            </button>
            <button onClick={() => onSubmit({ skip: true })} className="btn-secondary py-2 text-sm">
              {labels.actions.skip}
            </button>
          </>
        )}
      </div>
    </div>
  );
}

function StatCard({ label, value, sub, grad = 'from-blue-600 to-cyan-500', icon: Icon, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="card-interactive overflow-hidden text-left group w-full animate-in-soft"
    >
      <div className={`h-1.5 w-full bg-gradient-to-r ${grad}`} />
      <div className="p-4 flex items-start justify-between gap-2">
        <div>
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400">{label}</div>
          <div className="text-3xl font-extrabold mt-1 text-slate-900 dark:text-white group-hover:text-blue-600 dark:group-hover:text-cyan-400 transition">
            {value}
          </div>
          <div className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">{sub}</div>
        </div>
        {Icon && (
          <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${grad} text-white flex items-center justify-center shrink-0 shadow-sm group-hover:scale-105 transition`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
    </button>
  );
}

function ReadinessRing({ score = 0, isReady = false }) {
  const rad = 34;
  const circ = 2 * Math.PI * rad;
  const offset = circ - (Math.max(0, Math.min(100, score)) / 100) * circ;
  const stroke = isReady ? '#10B981' : score >= 55 ? '#3B82F6' : '#F59E0B';
  return (
    <div className="relative w-20 h-20 shrink-0">
      <svg className="w-20 h-20 -rotate-90" viewBox="0 0 80 80">
        <circle cx="40" cy="40" r={rad} strokeWidth="8" fill="none" className="stroke-slate-200 dark:stroke-navy-800" />
        <circle
          cx="40"
          cy="40"
          r={rad}
          strokeWidth="8"
          fill="none"
          stroke={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          className="transition-all duration-700"
        />
      </svg>
      <div className="absolute inset-0 flex items-center justify-center font-extrabold text-lg text-slate-900 dark:text-white">
        {score}
      </div>
    </div>
  );
}

function InfoCell({ label, value }) {
  return (
    <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200/60 dark:border-navy-800">
      <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400">{label}</div>
      <div className="text-sm text-slate-800 dark:text-slate-100 font-medium mt-0.5">{value || 'To be confirmed'}</div>
    </div>
  );
}

function ConflictCard({ conflict, onResolve }) {
  const [note, setNote] = useState(conflict.resolution_note || '');
  return (
    <div className={`card p-5 border-l-4 ${conflict.status === 'open' ? 'border-l-rose-500' : 'border-l-emerald-500'} space-y-2.5 text-sm`}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="font-bold text-base text-slate-900 dark:text-white">{conflict.title}</div>
        <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold uppercase ${conflict.status === 'open' ? 'bg-rose-100 text-rose-700 dark:bg-rose-950/70 dark:text-rose-300' : 'bg-emerald-100 text-emerald-700 dark:bg-emerald-950/70 dark:text-emerald-300'}`}>
          {conflict.status}
        </span>
      </div>
      <p className="text-slate-600 dark:text-slate-300">{conflict.description}</p>
      <div className="grid sm:grid-cols-2 gap-2.5 text-xs sm:text-sm">
        <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200/60 dark:border-navy-800">
          <div className="text-[11px] font-bold text-slate-400">Statement A</div>
          <div className="italic mt-0.5">“{conflict.statement_a}”</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200/60 dark:border-navy-800">
          <div className="text-[11px] font-bold text-slate-400">Statement B</div>
          <div className="italic mt-0.5">“{conflict.statement_b}”</div>
        </div>
      </div>
      {conflict.status === 'open' && (
        <div className="flex flex-wrap gap-2 pt-1">
          <input className="input-field flex-1 min-w-[200px] text-sm" placeholder="Enter resolution decision…" value={note} onChange={(e) => setNote(e.target.value)} />
          <button onClick={() => onResolve(conflict.id, 'resolved', note || 'Resolved by user')} className="btn-primary py-2 text-sm">Resolve</button>
          <button onClick={() => onResolve(conflict.id, 'dismissed', note || 'Dismissed')} className="btn-secondary py-2 text-sm">Dismiss</button>
        </div>
      )}
    </div>
  );
}

function GuideSectionValue({ val }) {
  if (typeof val === 'string') return <p className="text-sm text-slate-700 dark:text-slate-200 leading-relaxed whitespace-pre-line">{val}</p>;
  if (Array.isArray(val)) {
    if (val.length === 0) return <p className="text-sm text-slate-400 italic">None</p>;
    return (
      <ul className="space-y-2 text-sm text-slate-700 dark:text-slate-200">
        {val.map((item, idx) => (
          <li key={idx} className="flex items-start gap-2">
            <span className="text-blue-500 font-bold">•</span>
            <span>
              {typeof item === 'string'
                ? item
                : Object.entries(item)
                    .filter(([, v]) => v !== '' && v !== null && v !== undefined)
                    .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${Array.isArray(v) ? v.join(', ') : v}`)
                    .join(' · ')}
            </span>
          </li>
        ))}
      </ul>
    );
  }
  if (typeof val === 'object' && val !== null) {
    return (
      <div className="grid sm:grid-cols-2 gap-2.5 text-sm">
        {Object.entries(val).map(([k, v]) => (
          <div key={k} className="p-3 rounded-xl bg-slate-50 dark:bg-navy-950/60 border border-slate-200/60 dark:border-navy-800">
            <div className="text-[11px] font-bold uppercase text-slate-400">{k.replace(/_/g, ' ')}</div>
            <div className="text-slate-800 dark:text-slate-100 mt-0.5 break-words">
              {typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean' ? String(v) : JSON.stringify(v)}
            </div>
          </div>
        ))}
      </div>
    );
  }
  return null;
}
