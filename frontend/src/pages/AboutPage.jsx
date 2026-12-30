import React, { useState } from 'react';
import {
  Sparkles,
  Target,
  Users,
  BrainCircuit,
  ShieldCheck,
  Search,
  Database,
  ArrowRight,
  CheckCircle2,
  HelpCircle,
  AlertTriangle,
  Layers,
  Code2,
  Languages,
} from 'lucide-react';

export function AboutPage() {
  const [activeStep, setActiveStep] = useState(0);

  const workflow = [
    {
      num: '01',
      title: 'Brief Intake',
      sub: 'Text, PDF, DOCX, or image',
      detail: 'Submit a project idea in English, தமிழ், or Tanglish — raw notes or structured documents work seamlessly.',
      grad: 'from-blue-600 to-cyan-500',
      ring: 'ring-blue-400/50',
    },
    {
      num: '02',
      title: 'Requirement Audit',
      sub: 'Confirmed · Unclear · Missing',
      detail: 'Every extracted point is backed by your exact quote. Subjective words and missing details are separated cleanly.',
      grad: 'from-violet-600 to-fuchsia-500',
      ring: 'ring-violet-400/50',
    },
    {
      num: '03',
      title: 'Smart Clarifications',
      sub: 'Inline Chat & Q&A cards',
      detail: 'Resolve gaps using multiple-choice options, date pickers, or custom answers synced live between Chat and Clarifications.',
      grad: 'from-teal-500 to-emerald-500',
      ring: 'ring-teal-400/50',
    },
    {
      num: '04',
      title: 'Isolated Memory',
      sub: 'Project-scoped recall',
      detail: 'Approved decisions stay strictly inside their own project using TF-IDF similarity retrieval across threads.',
      grad: 'from-orange-500 to-amber-500',
      ring: 'ring-orange-400/50',
    },
    {
      num: '05',
      title: 'Execution Blueprint',
      sub: '25-section guide & PDF',
      detail: 'Generate tailored API tables, database schemas, roadmaps, architecture visuals, and export-ready PDFs.',
      grad: 'from-pink-600 to-rose-500',
      ring: 'ring-rose-400/50',
    },
  ];

  const pillars = [
    {
      icon: BrainCircuit,
      title: 'Project Memory',
      desc: 'Remembers every decision inside its own project ID with zero cross-project mixing.',
      grad: 'from-cyan-500 to-blue-600',
      tint: 'bg-cyan-50/70 dark:bg-cyan-950/25 border-cyan-200/80 dark:border-cyan-800/60',
    },
    {
      icon: ShieldCheck,
      title: 'Assumption Firewall',
      desc: 'Separates facts, approved choices, and suggestions so nothing is silently guessed.',
      grad: 'from-violet-500 to-fuchsia-600',
      tint: 'bg-violet-50/70 dark:bg-violet-950/25 border-violet-200/80 dark:border-violet-800/60',
    },
    {
      icon: Search,
      title: 'Relevant Research',
      desc: 'Fetches live arXiv and Semantic Scholar papers filtered strictly by topic match.',
      grad: 'from-emerald-500 to-teal-600',
      tint: 'bg-emerald-50/70 dark:bg-emerald-950/25 border-emerald-200/80 dark:border-emerald-800/60',
    },
    {
      icon: Database,
      title: 'Smart Datasets',
      desc: 'Shows task-specific dataset guidance only when ML is genuinely part of the project.',
      grad: 'from-orange-500 to-amber-500',
      tint: 'bg-orange-50/70 dark:bg-orange-950/25 border-orange-200/80 dark:border-orange-800/60',
    },
  ];

  const stackRows = [
    { layer: 'Frontend', tech: 'React 18 · Vite · Tailwind CSS · Recharts', role: 'Interactive workspace, themes & live charts', badge: 'from-blue-600 to-cyan-500' },
    { layer: 'Backend', tech: 'Python · FastAPI · Pydantic · SQLAlchemy', role: 'Validated APIs, analysis engine & PDF export', badge: 'from-violet-600 to-indigo-500' },
    { layer: 'Memory & NLP', tech: 'TF-IDF Cosine Retrieval · Multilingual Engine', role: 'Project-isolated recall & EN / தமிழ் / Tanglish', badge: 'from-teal-500 to-emerald-500' },
    { layer: 'Documents', tech: 'PyMuPDF · python-docx · ReportLab', role: 'Brief extraction & structured PDF generation', badge: 'from-orange-500 to-amber-500' },
  ];

  const audiences = [
    { label: 'Freelancers & Agencies', cls: 'from-blue-500/15 to-cyan-500/15 text-blue-700 border-blue-200 dark:text-cyan-300 dark:border-blue-800/70' },
    { label: 'Student Builders', cls: 'from-violet-500/15 to-fuchsia-500/15 text-violet-700 border-violet-200 dark:text-violet-300 dark:border-violet-800/70' },
    { label: 'Individual Developers', cls: 'from-emerald-500/15 to-teal-500/15 text-emerald-700 border-emerald-200 dark:text-emerald-300 dark:border-emerald-800/70' },
    { label: 'Product Teams', cls: 'from-orange-500/15 to-amber-500/15 text-orange-700 border-orange-200 dark:text-orange-300 dark:border-orange-800/70' },
  ];

  return (
    <div className="max-w-5xl mx-auto space-y-8 pb-12">
      {/* HERO BANNER */}
      <section className="relative overflow-hidden rounded-3xl border border-indigo-500/30 shadow-glow bg-navy-950 text-white">
        <img
          src="/about-workflow.jpg"
          alt="BriefReady AI transformation workflow"
          className="absolute inset-0 w-full h-full object-cover object-right opacity-60"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-navy-950 via-navy-950/88 to-indigo-950/40" />
        <div className="relative z-10 p-8 sm:p-12 max-w-2xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-gradient-to-r from-cyan-500/20 to-violet-500/20 border border-cyan-400/40 text-cyan-200 text-xs font-bold uppercase tracking-wider">
            <Sparkles className="w-3.5 h-3.5" /> BriefReady AI
          </div>
          <h1 className="text-3xl sm:text-5xl font-extrabold leading-tight bg-gradient-to-r from-white via-cyan-100 to-violet-200 bg-clip-text text-transparent">
            Understand. Clarify. Remember. Build.
          </h1>
          <p className="text-base sm:text-lg text-slate-200 leading-relaxed">
            A structured project workspace that transforms incomplete ideas into evidence-backed, execution-ready specifications before development starts.
          </p>
        </div>
      </section>

      {/* PURPOSE & AUDIENCE (CLEAN, UNIQUE, ZERO DUPLICATION) */}
      <div className="grid md:grid-cols-2 gap-5">
        <div className="card-interactive overflow-hidden bg-gradient-to-br from-blue-50/60 to-white dark:from-navy-900 dark:to-blue-950/30">
          <div className="h-1.5 bg-gradient-to-r from-blue-600 via-cyan-500 to-teal-400" />
          <div className="p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-blue-600 to-cyan-500 text-white flex items-center justify-center shadow-sm">
              <Target className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">Why BriefReady Exists</h2>
            <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed">
              Vague requests hide essential decisions — purpose, users, pages, deadlines, and security details. BriefReady surfaces those gaps early so teams build the right product on the first try.
            </p>
          </div>
        </div>

        <div className="card-interactive overflow-hidden bg-gradient-to-br from-violet-50/60 to-white dark:from-navy-900 dark:to-violet-950/30">
          <div className="h-1.5 bg-gradient-to-r from-violet-600 via-fuchsia-500 to-pink-500" />
          <div className="p-6 space-y-4">
            <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-violet-600 to-fuchsia-500 text-white flex items-center justify-center shadow-sm">
              <Users className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">Designed For</h2>
            <div className="grid grid-cols-2 gap-2.5">
              {audiences.map((a) => (
                <div
                  key={a.label}
                  className={`px-3.5 py-2.5 rounded-xl text-sm font-bold border bg-gradient-to-r text-center transition hover:scale-[1.02] ${a.cls}`}
                >
                  {a.label}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* INTERACTIVE 5-STEP WORKFLOW */}
      <section className="card p-6 sm:p-7 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Layers className="w-5 h-5 text-blue-600 dark:text-cyan-400" /> Intelligent Workflow
          </h2>
          <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">Click any stage to inspect</span>
        </div>

        <div className="flex flex-col md:flex-row items-stretch md:items-center gap-2.5">
          {workflow.map((w, i) => {
            const active = activeStep === i;
            return (
              <React.Fragment key={w.num}>
                <button
                  type="button"
                  onClick={() => setActiveStep(i)}
                  className={`flex-1 p-4 rounded-2xl border text-left transition-all duration-200 ${
                    active
                      ? `bg-gradient-to-br ${w.grad} text-white border-transparent shadow-lg ring-4 ${w.ring} -translate-y-0.5`
                      : 'bg-slate-50 dark:bg-navy-950/70 border-slate-200 dark:border-navy-800 hover:border-blue-400'
                  }`}
                >
                  <div className={`text-xs font-extrabold ${active ? 'text-white/90' : 'text-blue-600 dark:text-cyan-400'}`}>{w.num}</div>
                  <div className="font-bold text-sm mt-1">{w.title}</div>
                  <div className={`text-xs mt-0.5 ${active ? 'text-white/85' : 'text-slate-500 dark:text-slate-400'}`}>{w.sub}</div>
                </button>
                {i < workflow.length - 1 && (
                  <ArrowRight className="w-4 h-4 text-slate-400 rotate-90 md:rotate-0 mx-auto shrink-0" />
                )}
              </React.Fragment>
            );
          })}
        </div>

        <div className={`p-4 rounded-2xl text-sm sm:text-base font-medium text-white bg-gradient-to-r ${workflow[activeStep].grad} shadow-md animate-in-soft`}>
          <strong>{workflow[activeStep].title}:</strong> {workflow[activeStep].detail}
        </div>
      </section>

      {/* COLOURFUL CORE PILLARS */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {pillars.map((p) => {
          const Icon = p.icon;
          return (
            <div key={p.title} className={`rounded-2xl border p-5 space-y-3 transition-all hover:-translate-y-1 hover:shadow-lg ${p.tint}`}>
              <div className={`w-11 h-11 rounded-2xl bg-gradient-to-br ${p.grad} text-white flex items-center justify-center shadow-sm`}>
                <Icon className="w-5 h-5" />
              </div>
              <h3 className="font-bold text-base text-slate-900 dark:text-white">{p.title}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">{p.desc}</p>
            </div>
          );
        })}
      </div>

      {/* COLOURFUL CLASSIFICATION TABLE */}
      <section className="card overflow-hidden">
        <div className="px-6 py-4 bg-gradient-to-r from-emerald-500/10 via-amber-500/10 to-rose-500/10 border-b border-slate-200 dark:border-navy-700 flex items-center justify-between gap-2">
          <h2 className="text-xl font-bold text-slate-900 dark:text-white">Requirement Classification</h2>
          <span className="inline-flex items-center gap-1.5 text-xs font-bold px-3 py-1 rounded-full bg-white dark:bg-navy-900 border border-slate-200 dark:border-navy-700 text-blue-600 dark:text-cyan-300">
            <Languages className="w-3.5 h-3.5" /> EN · தமிழ் · Tanglish
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="br-table">
            <thead>
              <tr>
                <th>Status</th>
                <th>Definition</th>
                <th>Example</th>
              </tr>
            </thead>
            <tbody>
              <tr className="bg-emerald-50/30 dark:bg-emerald-950/10">
                <td>
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-gradient-to-r from-emerald-500 to-teal-500 text-white shadow-sm">
                    <CheckCircle2 className="w-3.5 h-3.5" /> Confirmed
                  </span>
                </td>
                <td className="font-medium text-slate-800 dark:text-slate-100">Explicitly requested or user-approved</td>
                <td className="text-slate-600 dark:text-slate-300">Login credentials & website build</td>
              </tr>
              <tr className="bg-amber-50/30 dark:bg-amber-950/10">
                <td>
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-gradient-to-r from-amber-400 to-orange-500 text-slate-900 shadow-sm">
                    <HelpCircle className="w-3.5 h-3.5" /> Unclear
                  </span>
                </td>
                <td className="font-medium text-slate-800 dark:text-slate-100">Subjective or lacks measurable scope</td>
                <td className="text-slate-600 dark:text-slate-300">“Modern” style, “quickly / immediately”</td>
              </tr>
              <tr className="bg-rose-50/30 dark:bg-rose-950/10">
                <td>
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-gradient-to-r from-rose-500 to-pink-500 text-white shadow-sm">
                    <AlertTriangle className="w-3.5 h-3.5" /> Missing
                  </span>
                </td>
                <td className="font-medium text-slate-800 dark:text-slate-100">Required for execution, not yet provided</td>
                <td className="text-slate-600 dark:text-slate-300">Purpose, audience, deadline, auth method</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      {/* COLOURFUL ARCHITECTURE TABLE */}
      <section className="card overflow-hidden">
        <div className="px-6 py-4 bg-gradient-to-r from-blue-500/10 via-violet-500/10 to-cyan-500/10 border-b border-slate-200 dark:border-navy-700">
          <h2 className="text-xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <Code2 className="w-5 h-5 text-violet-600 dark:text-cyan-400" /> Platform Stack
          </h2>
        </div>
        <div className="overflow-x-auto">
          <table className="br-table">
            <thead>
              <tr>
                <th>Layer</th>
                <th>Technologies</th>
                <th>Purpose</th>
              </tr>
            </thead>
            <tbody>
              {stackRows.map((row) => (
                <tr key={row.layer}>
                  <td>
                    <span className={`inline-flex px-3 py-1 rounded-full text-xs font-extrabold text-white bg-gradient-to-r ${row.badge}`}>
                      {row.layer}
                    </span>
                  </td>
                  <td className="font-mono text-xs sm:text-sm font-semibold text-slate-800 dark:text-slate-100">{row.tech}</td>
                  <td className="text-slate-600 dark:text-slate-300">{row.role}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
