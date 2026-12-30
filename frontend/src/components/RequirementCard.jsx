import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Quote, Check, Pencil, Trash2, Copy, Sparkles } from 'lucide-react';
import { StatusBadge, ApprovalBadge, PriorityBadge } from './Badges';

export function RequirementCard({ req, labels, onUpdate, onDelete, onCopy }) {
  const [expanded, setExpanded] = useState(false);
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState({
    title: req.title,
    description: req.description,
    status: req.status,
    approval_state: req.approval_state,
    priority: req.priority || 'medium',
  });

  const save = async () => {
    await onUpdate(req.id, draft);
    setEditing(false);
  };

  const themes = {
    cleared: {
      strip: 'from-emerald-500 via-teal-500 to-cyan-500',
      tint: 'bg-emerald-50/35 dark:bg-emerald-950/15',
      hover: 'hover:border-emerald-400/70 dark:hover:border-emerald-600/70',
      quoteBg: 'bg-emerald-50/70 dark:bg-emerald-950/30 border-emerald-200/70 dark:border-emerald-800/60',
      quoteIcon: 'text-emerald-600 dark:text-emerald-400',
    },
    unclear: {
      strip: 'from-amber-400 via-orange-400 to-yellow-500',
      tint: 'bg-amber-50/35 dark:bg-amber-950/15',
      hover: 'hover:border-amber-400/80 dark:hover:border-amber-600/70',
      quoteBg: 'bg-amber-50/70 dark:bg-amber-950/30 border-amber-200/70 dark:border-amber-800/60',
      quoteIcon: 'text-amber-600 dark:text-amber-400',
    },
    missing: {
      strip: 'from-rose-500 via-pink-500 to-orange-500',
      tint: 'bg-rose-50/35 dark:bg-rose-950/15',
      hover: 'hover:border-rose-400/80 dark:hover:border-rose-600/70',
      quoteBg: 'bg-rose-50/70 dark:bg-rose-950/30 border-rose-200/70 dark:border-rose-800/60',
      quoteIcon: 'text-rose-600 dark:text-rose-400',
    },
  };
  const th = themes[req.status] || themes.unclear;
  const confPct = req.evidence_quality === 'high' ? 92 : req.evidence_quality === 'medium' ? 65 : req.evidence_quality === 'low' ? 35 : 10;

  return (
    <div className={`card overflow-hidden ${th.tint} ${th.hover} hover:-translate-y-0.5 hover:shadow-lg animate-in-soft`}>
      {/* Vibrant top accent strip */}
      <div className={`h-1.5 w-full bg-gradient-to-r ${th.strip}`} />

      <div className="p-5 space-y-3">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <button
            type="button"
            onClick={() => setExpanded((v) => !v)}
            className="min-w-0 flex-1 text-left group"
          >
            <div className="flex flex-wrap items-center gap-2 mb-2">
              <StatusBadge status={req.status} labels={labels.status} />
              <ApprovalBadge state={req.approval_state} labels={labels.approval} />
              <PriorityBadge priority={req.priority || (req.is_critical ? 'high' : 'medium')} />
              <span className="text-xs px-2 py-0.5 rounded-md bg-slate-100 dark:bg-navy-800 uppercase tracking-wider font-semibold text-slate-500 dark:text-slate-300">
                {req.category}
              </span>
            </div>
            <h4 className="font-bold text-slate-900 dark:text-white text-base group-hover:text-blue-600 dark:group-hover:text-cyan-400 transition">
              {req.title}
            </h4>
            <p className="text-sm text-slate-600 dark:text-slate-300 mt-1.5 leading-relaxed whitespace-pre-line">
              {req.description}
            </p>
          </button>

          <div className="flex items-center gap-1 shrink-0">
            {req.approval_state !== 'user_approved' && req.status === 'cleared' && (
              <button
                onClick={() => onUpdate(req.id, { approval_state: 'user_approved' })}
                className="p-2 rounded-xl text-emerald-600 bg-emerald-50 hover:bg-emerald-100 dark:bg-emerald-950/50 dark:hover:bg-emerald-900/60 transition"
                title="Approve requirement"
              >
                <Check className="w-4 h-4" />
              </button>
            )}
            <button
              onClick={() => onCopy(`${req.title} [${req.status.toUpperCase()}]\n${req.description}\nSource: ${req.source_sentence || 'None (missing)'}`)}
              className="p-2 rounded-xl text-slate-500 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-navy-800 transition"
              title="Copy requirement"
            >
              <Copy className="w-4 h-4" />
            </button>
            <button
              onClick={() => setEditing((v) => !v)}
              className="p-2 rounded-xl text-slate-500 hover:text-violet-600 hover:bg-violet-50 dark:hover:bg-navy-800 transition"
              title="Edit requirement"
            >
              <Pencil className="w-4 h-4" />
            </button>
            <button
              onClick={() => onDelete(req.id)}
              className="p-2 rounded-xl text-slate-500 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-navy-800 transition"
              title="Delete requirement"
            >
              <Trash2 className="w-4 h-4" />
            </button>
            <button
              onClick={() => setExpanded((v) => !v)}
              className="p-2 rounded-xl text-slate-500 hover:bg-slate-100 dark:hover:bg-navy-800 transition"
              aria-label="Toggle evidence details"
            >
              {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </button>
          </div>
        </div>

        {/* Source quote OR missing action callout */}
        {req.source_sentence ? (
          <div className={`flex items-start gap-2.5 text-sm border rounded-xl px-3.5 py-2.5 ${th.quoteBg}`}>
            <Quote className={`w-4 h-4 shrink-0 mt-0.5 ${th.quoteIcon}`} />
            <span className="text-slate-700 dark:text-slate-200 italic">{req.source_sentence}</span>
          </div>
        ) : req.clarification_needed ? (
          <div className="flex items-start gap-2 text-sm text-rose-700 dark:text-rose-200 bg-rose-50/80 dark:bg-rose-950/35 border border-rose-200/80 dark:border-rose-900/60 rounded-xl px-3.5 py-2.5">
            <Sparkles className="w-4 h-4 shrink-0 mt-0.5 text-rose-500" />
            <span><strong>Clarification needed:</strong> {req.clarification_needed}</span>
          </div>
        ) : null}

        {/* Expanded Interactive Details Drawer */}
        {expanded && !editing && (
          <div className="pt-3 border-t border-slate-200/70 dark:border-navy-800 space-y-3 animate-in-soft">
            <div className="grid sm:grid-cols-2 gap-3 text-sm">
              <div className="p-3 rounded-xl bg-white/80 dark:bg-navy-950/60 border border-slate-200/70 dark:border-navy-800">
                <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">
                  Classification Rationale
                </div>
                <div className="text-slate-700 dark:text-slate-200">{req.classification_reason || '—'}</div>
              </div>
              <div className="p-3 rounded-xl bg-white/80 dark:bg-navy-950/60 border border-slate-200/70 dark:border-navy-800 space-y-1.5">
                <div className="flex justify-between text-[11px] font-bold uppercase tracking-wider text-slate-400">
                  <span>Evidence Strength</span>
                  <span className="capitalize text-slate-700 dark:text-slate-200">{req.evidence_quality || 'medium'}</span>
                </div>
                <div className="h-2 rounded-full bg-slate-200 dark:bg-navy-800 overflow-hidden">
                  <div className={`h-full rounded-full bg-gradient-to-r ${th.strip}`} style={{ width: `${confPct}%` }} />
                </div>
              </div>
            </div>

            {/* One-click quick status switcher */}
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="font-semibold text-slate-500 dark:text-slate-400">Quick status:</span>
              {['cleared', 'unclear', 'missing'].map((st) => (
                <button
                  key={st}
                  onClick={() => onUpdate(req.id, { status: st, approval_state: st === 'cleared' ? 'user_approved' : req.approval_state })}
                  className={`px-3 py-1 rounded-full font-bold border transition ${
                    req.status === st
                      ? 'bg-slate-900 text-white border-slate-900 dark:bg-white dark:text-navy-950'
                      : 'bg-white dark:bg-navy-900 text-slate-600 dark:text-slate-300 border-slate-300 dark:border-navy-700 hover:border-blue-500'
                  }`}
                >
                  {labels.status[st]}
                </button>
              ))}
            </div>
          </div>
        )}

        {editing && (
          <div className="pt-3 border-t border-slate-200/70 dark:border-navy-800 space-y-2.5 animate-in-soft">
            <input className="input-field" value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} />
            <textarea className="input-field" rows={2} value={draft.description} onChange={(e) => setDraft({ ...draft, description: e.target.value })} />
            <div className="flex flex-wrap gap-2">
              <select className="input-field w-auto" value={draft.status} onChange={(e) => setDraft({ ...draft, status: e.target.value })}>
                <option value="cleared">{labels.status.cleared}</option>
                <option value="unclear">{labels.status.unclear}</option>
                <option value="missing">{labels.status.missing}</option>
              </select>
              <select className="input-field w-auto" value={draft.priority} onChange={(e) => setDraft({ ...draft, priority: e.target.value })}>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
              <select className="input-field w-auto" value={draft.approval_state} onChange={(e) => setDraft({ ...draft, approval_state: e.target.value })}>
                <option value="user_fact">{labels.approval.user_fact}</option>
                <option value="user_approved">{labels.approval.user_approved}</option>
                <option value="ai_suggestion">{labels.approval.ai_suggestion}</option>
                <option value="unresolved_assumption">{labels.approval.unresolved_assumption}</option>
              </select>
              <button onClick={save} className="btn-primary py-2 text-sm">{labels.actions.save}</button>
              <button onClick={() => setEditing(false)} className="btn-secondary py-2 text-sm">{labels.actions.cancel}</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
