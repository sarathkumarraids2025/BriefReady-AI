import React, { useRef, useState } from 'react';
import {
  ArrowRight,
  Upload,
  Sparkles,
  ShieldCheck,
  BrainCircuit,
  MessageSquareText,
  Languages,
  FileSearch,
  GitCompare,
  FolderOpen,
  Loader2,
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
} from 'lucide-react';
import { api } from '../api/client';

const SAMPLES = [
  {
    label: 'Website (EN)',
    text: 'Build a modern website quickly and immediately using login credentials.',
    cls: 'hover:bg-blue-500/40 border-blue-300/30',
  },
  {
    label: 'E-Commerce (EN)',
    text: 'Build a modern e-commerce website with login and online payment. Complete it quickly.',
    cls: 'hover:bg-violet-500/40 border-violet-300/30',
  },
  {
    label: 'Agriculture (தமிழ்)',
    text: 'விவசாயிகள் மற்றும் வியாபாரிகளுக்கான ஒரு ஆன்லைன் சந்தையை உருவாக்க வேண்டும்.',
    cls: 'hover:bg-teal-500/40 border-teal-300/30',
  },
  {
    label: 'Marketplace (Tanglish)',
    text: 'Farmers and retailers use panna oru agriculture marketplace create pannanum.',
    cls: 'hover:bg-orange-500/40 border-orange-300/30',
  },
];

export function HomePage({ labels, language, recentProjects, onProjectCreated, onOpenProject, onNavigate, onNotify }) {
  const [brief, setBrief] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [docId, setDocId] = useState(null);
  const [activeStage, setActiveStage] = useState(0);
  const [parallax, setParallax] = useState({ x: 0, y: 0 });
  const fileRef = useRef(null);

  const handleHeroMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 18;
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * 12;
    setParallax({ x, y });
  };

  const handleAnalyze = async (e) => {
    e?.preventDefault();
    if (!brief.trim() || brief.trim().length < 5) {
      onNotify('Please enter a project description (at least 5 characters).', 'error');
      return;
    }
    setLoading(true);
    try {
      const created = await api.createProject({
        brief: brief.trim(),
        preferred_language: language,
        source_document_id: docId,
      });
      onNotify(`Project "${created.name}" analyzed successfully!`, 'success');
      onProjectCreated(created);
    } catch (err) {
      onNotify(err.message || 'Analysis failed.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleFile = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await api.uploadDocument(file);
      setDocId(res.document_id);
      if (res.extracted_text) {
        setBrief(res.extracted_text);
        onNotify(`Extracted text from ${res.filename} (${res.extraction_method}).`, 'success');
      } else {
        onNotify(res.notes || 'File uploaded, but no text could be extracted.', 'info');
      }
    } catch (err) {
      onNotify(err.message || 'Upload failed.', 'error');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const features = [
    {
      icon: FileSearch,
      grad: 'from-blue-500 to-cyan-500',
      tint: 'bg-blue-50/70 dark:bg-blue-950/25 border-blue-200/80 dark:border-blue-800/60',
      title: 'Evidence-Backed Analysis',
      desc: 'Quotes your exact sentence for every Confirmed, Unclear, or Missing item.',
    },
    {
      icon: ShieldCheck,
      grad: 'from-violet-600 to-fuchsia-500',
      tint: 'bg-violet-50/70 dark:bg-violet-950/25 border-violet-200/80 dark:border-violet-800/60',
      title: 'Assumption Firewall',
      desc: 'Separates facts, approvals, and suggestions — never guesses deadlines or providers.',
    },
    {
      icon: MessageSquareText,
      grad: 'from-orange-500 to-amber-500',
      tint: 'bg-orange-50/70 dark:bg-orange-950/25 border-orange-200/80 dark:border-orange-800/60',
      title: 'Interactive Clarifications',
      desc: 'Multiple-choice options, date pickers, and editable answers synced inside Chat.',
    },
    {
      icon: BrainCircuit,
      grad: 'from-cyan-500 to-teal-500',
      tint: 'bg-cyan-50/70 dark:bg-cyan-950/25 border-cyan-200/80 dark:border-cyan-800/60',
      title: 'Isolated Project Memory',
      desc: 'Each project keeps its own context and decisions with zero cross-project mixing.',
    },
    {
      icon: GitCompare,
      grad: 'from-emerald-500 to-teal-500',
      tint: 'bg-emerald-50/70 dark:bg-emerald-950/25 border-emerald-200/80 dark:border-emerald-800/60',
      title: 'Conflict & Scope Tracker',
      desc: 'Flags contradictions early and tracks every added or changed requirement.',
    },
    {
      icon: Languages,
      grad: 'from-pink-600 to-rose-500',
      tint: 'bg-rose-50/70 dark:bg-rose-950/25 border-rose-200/80 dark:border-rose-800/60',
      title: 'English · தமிழ் · Tanglish',
      desc: 'Understands all three languages across UI labels, questions, chat, and guides.',
    },
  ];

  const steps = [
    { num: '01', title: 'Describe or Upload', desc: 'Paste a brief or upload PDF, DOCX, or image files.', accent: 'from-blue-600 to-cyan-500', detail: 'BriefReady detects English, தமிழ், or Tanglish automatically and preserves technical terms.' },
    { num: '02', title: 'Review Gaps & Quotes', desc: 'See Confirmed, Unclear, and Missing requirements instantly.', accent: 'from-violet-600 to-fuchsia-500', detail: 'Switch cleanly between colourful Cards and a sortable interactive Table.' },
    { num: '03', title: 'Clarify & Remember', desc: 'Answer smart questions using chips, dates, or free text.', accent: 'from-teal-500 to-emerald-500', detail: 'Answers lock into isolated project memory and update requirement status in real time.' },
    { num: '04', title: 'Build With Clarity', desc: 'Generate a 25-section guide, visuals, and PDF spec.', accent: 'from-orange-500 to-amber-500', detail: 'Export interactive checklists, API tables, database schemas, and verified research.' },
  ];

  return (
    <div className="space-y-11 pb-12">
      {/* INTERACTIVE PARALLAX HERO */}
      <section
        onMouseMove={handleHeroMove}
        onMouseLeave={() => setParallax({ x: 0, y: 0 })}
        className="relative overflow-hidden rounded-3xl border border-cyan-500/25 shadow-glow bg-navy-950"
      >
        {/* Brand-new innovative glass-prism neural-blueprint background with subtle mouse parallax */}
        <img
          src="/hero-bg.jpg"
          alt="Luminous crystalline neural-blueprint AI workspace background"
          style={{
            transform: `translate3d(${parallax.x * -0.9}px, ${parallax.y * -0.9}px, 0) scale(1.07)`,
          }}
          className="absolute inset-0 w-full h-full object-cover object-center transition-transform duration-300 ease-out"
        />
        {/* Clean directional overlay keeping the left ultra-readable while letting the luminous sculpture shine */}
        <div className="absolute inset-0 bg-gradient-to-r from-navy-950/94 via-navy-950/72 to-transparent" />
        {/* Floating animated ambient aurora orbs */}
        <div className="absolute -top-20 -left-16 w-72 h-72 rounded-full bg-cyan-500/20 blur-3xl animate-float-slow pointer-events-none" />
        <div
          className="absolute -bottom-24 right-20 w-80 h-80 rounded-full bg-violet-600/25 blur-3xl animate-float-slow pointer-events-none"
          style={{ animationDelay: '3s' }}
        />

        <div className="relative z-10 grid lg:grid-cols-12 gap-8 items-center px-6 py-10 sm:px-10 sm:py-14 lg:px-12 lg:py-16">
          <div className="lg:col-span-7 space-y-5">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-gradient-to-r from-cyan-500/20 via-blue-500/20 to-violet-500/20 border border-cyan-400/40 text-cyan-200 text-xs sm:text-sm font-bold backdrop-blur-md">
              <Sparkles className="w-4 h-4 text-amber-300" />
              <span>BriefReady AI · {labels.tagline}</span>
            </div>

            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-white leading-[1.12]">
              {labels.heroHeadline}
            </h1>
            <p className="text-base sm:text-lg text-slate-200/95 max-w-xl leading-relaxed">
              {labels.heroSub}
            </p>

            <form
              onSubmit={handleAnalyze}
              className="mt-4 bg-white/10 backdrop-blur-lg border border-white/20 rounded-2xl p-4 space-y-3 shadow-2xl"
            >
              <textarea
                value={brief}
                onChange={(e) => setBrief(e.target.value)}
                rows={3}
                placeholder={labels.briefPlaceholder}
                className="w-full rounded-xl bg-navy-950/80 border border-white/20 px-4 py-3 text-base text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-cyan-400/70 resize-none"
              />
              <div className="flex flex-wrap items-center justify-between gap-2.5">
                <div className="flex flex-wrap items-center gap-2">
                  <input
                    ref={fileRef}
                    type="file"
                    accept=".pdf,.docx,.txt,.md,.png,.jpg,.jpeg,.webp"
                    onChange={handleFile}
                    className="hidden"
                  />
                  <button
                    type="button"
                    onClick={() => fileRef.current?.click()}
                    disabled={uploading}
                    className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 text-white text-sm font-medium border border-white/20 transition"
                  >
                    {uploading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
                    {labels.uploadDoc}
                  </button>
                  <button
                    type="button"
                    onClick={() => setBrief(SAMPLES[0].text)}
                    className="inline-flex items-center gap-1.5 px-3.5 py-2.5 rounded-xl bg-cyan-500/20 hover:bg-cyan-500/35 text-cyan-100 text-sm font-semibold border border-cyan-400/35 transition"
                  >
                    {labels.trySample}
                  </button>
                </div>
                <button
                  type="submit"
                  disabled={loading}
                  className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 via-blue-600 to-violet-600 hover:brightness-110 active:scale-[0.98] text-white text-sm font-extrabold shadow-lg shadow-cyan-600/25 transition disabled:opacity-60"
                >
                  {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <ArrowRight className="w-4 h-4" />}
                  {loading ? labels.analyzing : labels.quickAnalyze}
                </button>
              </div>
            </form>

            <div className="flex flex-wrap items-center gap-2 pt-1">
              {SAMPLES.map((s) => (
                <button
                  key={s.label}
                  type="button"
                  onClick={() => setBrief(s.text)}
                  className={`text-xs sm:text-sm px-3.5 py-1.5 rounded-full bg-navy-900/75 text-slate-100 border backdrop-blur-sm transition ${s.cls}`}
                >
                  {s.label}
                </button>
              ))}
            </div>
          </div>

          {/* Floating glass analysis preview card with subtle counter-parallax */}
          <div
            className="hidden lg:block lg:col-span-5"
            style={{
              transform: `translate3d(${parallax.x * 0.45}px, ${parallax.y * 0.45}px, 0)`,
              transition: 'transform 220ms ease-out',
            }}
          >
            <div className="rounded-2xl bg-navy-950/65 backdrop-blur-xl border border-white/20 p-5 space-y-3 text-white shadow-2xl ml-auto max-w-sm">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold uppercase tracking-widest text-cyan-300">Live Spec Preview</span>
                <span className="px-2 py-0.5 rounded-full bg-emerald-500/25 text-emerald-200 font-bold">Verified</span>
              </div>
              <div className="flex items-start gap-2.5 p-3 rounded-xl bg-emerald-500/20 border border-emerald-400/35 text-xs">
                <CheckCircle2 className="w-4 h-4 text-emerald-300 shrink-0 mt-0.5" />
                <div><strong className="text-emerald-200">Confirmed:</strong> Website & login flow</div>
              </div>
              <div className="flex items-start gap-2.5 p-3 rounded-xl bg-amber-500/20 border border-amber-400/35 text-xs">
                <HelpCircle className="w-4 h-4 text-amber-300 shrink-0 mt-0.5" />
                <div><strong className="text-amber-200">Unclear:</strong> “modern”, “immediately”</div>
              </div>
              <div className="flex items-start gap-2.5 p-3 rounded-xl bg-rose-500/20 border border-rose-400/35 text-xs">
                <AlertTriangle className="w-4 h-4 text-rose-300 shrink-0 mt-0.5" />
                <div><strong className="text-rose-200">Missing:</strong> Purpose, roles, deadline, auth</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* INTERACTIVE HOW IT WORKS */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">{labels.howItWorks}</h2>
          <button onClick={() => onNavigate('new')} className="text-sm font-bold text-blue-600 dark:text-cyan-400 hover:underline flex items-center gap-1">
            {labels.startNew} <ArrowRight className="w-4 h-4" />
          </button>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {steps.map((st, idx) => {
            const active = activeStage === idx;
            return (
              <button
                key={st.num}
                type="button"
                onClick={() => setActiveStage(idx)}
                className={`text-left rounded-2xl p-5 border transition-all duration-200 ${
                  active
                    ? `bg-gradient-to-br ${st.accent} text-white border-transparent shadow-lg -translate-y-1`
                    : 'card hover:-translate-y-0.5 hover:border-blue-400'
                }`}
              >
                <div className={`w-10 h-10 rounded-xl font-extrabold text-sm flex items-center justify-center mb-3 ${active ? 'bg-white/20 text-white' : `bg-gradient-to-br ${st.accent} text-white`}`}>
                  {st.num}
                </div>
                <h3 className={`font-bold text-base ${active ? 'text-white' : 'text-slate-900 dark:text-white'}`}>{st.title}</h3>
                <p className={`text-sm mt-1.5 leading-relaxed ${active ? 'text-white/90' : 'text-slate-600 dark:text-slate-300'}`}>{st.desc}</p>
              </button>
            );
          })}
        </div>

        <div className={`p-4 rounded-2xl text-sm font-medium text-white bg-gradient-to-r ${steps[activeStage].accent} shadow-md animate-in-soft`}>
          <strong>Step {steps[activeStage].num} — {steps[activeStage].title}:</strong> {steps[activeStage].detail}
        </div>
      </section>

      {/* COLOURFUL UNIQUE FEATURE CARDS */}
      <section className="space-y-4">
        <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">{labels.featuresTitle}</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {features.map((f) => {
            const Icon = f.icon;
            return (
              <div
                key={f.title}
                className={`rounded-2xl border overflow-hidden transition-all duration-200 hover:-translate-y-1 hover:shadow-lg ${f.tint}`}
              >
                <div className={`h-1.5 bg-gradient-to-r ${f.grad}`} />
                <div className="p-6 space-y-3">
                  <div className={`w-12 h-12 rounded-2xl bg-gradient-to-br ${f.grad} flex items-center justify-center text-white shadow-sm`}>
                    <Icon className="w-6 h-6" />
                  </div>
                  <h3 className="font-bold text-slate-900 dark:text-white text-base">{f.title}</h3>
                  <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">{f.desc}</p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* RECENT PROJECTS */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-extrabold text-slate-900 dark:text-white">{labels.recentProjects}</h2>
          <button onClick={() => onNavigate('projects')} className="text-sm font-bold text-blue-600 dark:text-cyan-400 hover:underline">
            {labels.viewAll}
          </button>
        </div>

        {recentProjects.length === 0 ? (
          <div className="card p-10 text-center border-dashed">
            <FolderOpen className="w-10 h-10 text-slate-400 mx-auto mb-3" />
            <p className="text-base text-slate-600 dark:text-slate-300 max-w-lg mx-auto">{labels.emptyProjects}</p>
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {recentProjects.slice(0, 6).map((p, idx) => {
              const strips = ['from-blue-600 to-cyan-500', 'from-violet-600 to-fuchsia-500', 'from-teal-500 to-emerald-500', 'from-orange-500 to-amber-500'];
              const total = Math.max(1, p.cleared_count + p.unclear_count + p.missing_count);
              return (
                <button
                  key={p.id}
                  onClick={() => onOpenProject(p.id)}
                  className="card-interactive overflow-hidden text-left group"
                >
                  <div className={`h-1.5 bg-gradient-to-r ${strips[idx % strips.length]}`} />
                  <div className="p-5 space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-mono text-slate-400">{p.id}</span>
                      <span className="text-xs px-2.5 py-0.5 rounded-full bg-gradient-to-r from-blue-500/15 to-violet-500/15 text-blue-700 dark:text-cyan-300 font-bold uppercase">
                        {p.detected_language}
                      </span>
                    </div>
                    <h3 className="font-bold text-base text-slate-900 dark:text-white group-hover:text-blue-600 dark:group-hover:text-cyan-400 transition truncate">
                      {p.name}
                    </h3>
                    <p className="text-sm text-slate-600 dark:text-slate-300 line-clamp-2">{p.original_brief}</p>
                    <div className="h-2 rounded-full bg-slate-100 dark:bg-navy-800 overflow-hidden flex">
                      <div className="bg-emerald-500 h-full" style={{ width: `${(p.cleared_count / total) * 100}%` }} />
                      <div className="bg-amber-400 h-full" style={{ width: `${(p.unclear_count / total) * 100}%` }} />
                      <div className="bg-rose-500 h-full" style={{ width: `${(p.missing_count / total) * 100}%` }} />
                    </div>
                    <div className="flex flex-wrap gap-3 text-xs font-bold">
                      <span className="text-emerald-600 dark:text-emerald-400">{p.cleared_count} {labels.status.cleared}</span>
                      <span className="text-amber-600 dark:text-amber-400">{p.unclear_count} {labels.status.unclear}</span>
                      <span className="text-rose-600 dark:text-rose-400">{p.missing_count} {labels.status.missing}</span>
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
