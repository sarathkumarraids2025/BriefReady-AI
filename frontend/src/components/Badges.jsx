import React from 'react';
import { CheckCircle2, HelpCircle, AlertTriangle, ShieldCheck, UserCheck, Sparkles, Clock } from 'lucide-react';

export function StatusBadge({ status, labels }) {
  const map = {
    cleared: {
      cls: 'bg-gradient-to-r from-emerald-500/15 to-teal-500/15 text-emerald-700 border-emerald-300/80 dark:from-emerald-500/20 dark:to-teal-500/20 dark:text-emerald-300 dark:border-emerald-700/70',
      icon: CheckCircle2,
      text: labels?.cleared || 'Confirmed',
    },
    unclear: {
      cls: 'bg-gradient-to-r from-amber-500/15 to-orange-500/15 text-amber-800 border-amber-300/80 dark:from-amber-500/20 dark:to-orange-500/20 dark:text-amber-300 dark:border-amber-700/70',
      icon: HelpCircle,
      text: labels?.unclear || 'Unclear',
    },
    missing: {
      cls: 'bg-gradient-to-r from-rose-500/15 to-pink-500/15 text-rose-700 border-rose-300/80 dark:from-rose-500/20 dark:to-pink-500/20 dark:text-rose-300 dark:border-rose-700/70',
      icon: AlertTriangle,
      text: labels?.missing || 'Missing',
    },
  };
  const cfg = map[status] || map.unclear;
  const Icon = cfg.icon;
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold border shadow-sm ${cfg.cls}`}>
      <Icon className="w-3.5 h-3.5" />
      {cfg.text}
    </span>
  );
}

export function ApprovalBadge({ state, labels }) {
  const map = {
    user_fact: {
      cls: 'bg-blue-50 text-blue-700 border border-blue-200/80 dark:bg-blue-950/60 dark:text-cyan-300 dark:border-blue-800/60',
      icon: UserCheck,
      text: labels?.user_fact || 'User Fact',
    },
    user_approved: {
      cls: 'bg-emerald-50 text-emerald-700 border border-emerald-200/80 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800/60',
      icon: ShieldCheck,
      text: labels?.user_approved || 'Approved Decision',
    },
    ai_suggestion: {
      cls: 'bg-violet-50 text-violet-700 border border-violet-200/80 dark:bg-violet-950/60 dark:text-violet-300 dark:border-violet-800/60',
      icon: Sparkles,
      text: labels?.ai_suggestion || 'AI Suggestion',
    },
    unresolved_assumption: {
      cls: 'bg-orange-50 text-orange-700 border border-orange-200/80 dark:bg-orange-950/60 dark:text-orange-300 dark:border-orange-800/60',
      icon: Clock,
      text: labels?.unresolved_assumption || 'Unresolved',
    },
  };
  const cfg = map[state] || map.unresolved_assumption;
  const Icon = cfg.icon;
  return (
    <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-semibold ${cfg.cls}`}>
      <Icon className="w-3.5 h-3.5" />
      {cfg.text}
    </span>
  );
}

export function PriorityBadge({ priority }) {
  const cls =
    priority === 'high'
      ? 'bg-gradient-to-r from-rose-600 to-orange-500 text-white shadow-sm'
      : priority === 'medium'
      ? 'bg-gradient-to-r from-amber-500 to-yellow-500 text-slate-900 shadow-sm'
      : 'bg-gradient-to-r from-slate-200 to-slate-100 text-slate-700 dark:from-navy-700 dark:to-navy-800 dark:text-slate-200';
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-extrabold uppercase tracking-wider ${cls}`}>
      {priority}
    </span>
  );
}

export function HttpMethodBadge({ method }) {
  const map = {
    GET: 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950/70 dark:text-emerald-300',
    POST: 'bg-blue-100 text-blue-800 dark:bg-blue-950/70 dark:text-cyan-300',
    PATCH: 'bg-amber-100 text-amber-800 dark:bg-amber-950/70 dark:text-amber-300',
    PUT: 'bg-violet-100 text-violet-800 dark:bg-violet-950/70 dark:text-violet-300',
    DELETE: 'bg-rose-100 text-rose-800 dark:bg-rose-950/70 dark:text-rose-300',
    TBD: 'bg-slate-200 text-slate-700 dark:bg-navy-800 dark:text-slate-300',
  };
  return (
    <span className={`inline-flex px-2.5 py-1 rounded-lg font-mono text-xs font-extrabold ${map[method] || map.TBD}`}>
      {method}
    </span>
  );
}
