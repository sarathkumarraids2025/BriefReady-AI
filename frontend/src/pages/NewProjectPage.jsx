import React, { useRef, useState } from 'react';
import { Upload, Sparkles, Loader2, FileText, Globe } from 'lucide-react';
import { api } from '../api/client';
import { LANGUAGES } from '../i18n/translations';

const SAMPLE_BRIEFS = [
  {
    title: 'E-Commerce (Vague Request)',
    brief: 'Build a modern e-commerce website with login and online payment. Complete it quickly.',
    lang: 'en',
  },
  {
    title: 'Agriculture Marketplace (Tamil)',
    brief: 'விவசாயிகள் மற்றும் வியாபாரிகளுக்கான ஒரு ஆன்லைன் சந்தையை உருவாக்க வேண்டும்.',
    lang: 'ta',
  },
  {
    title: 'Agriculture Marketplace (Tanglish)',
    brief: 'Farmers and retailers use panna oru agriculture marketplace create pannanum.',
    lang: 'tanglish',
  },
  {
    title: 'Conflict Test Brief',
    brief: 'Build a product portal. Only registered users can access the platform. Visitors should browse products without logging in.',
    lang: 'en',
  },
];

export function NewProjectPage({ language, labels, onProjectCreated, onNotify }) {
  const [name, setName] = useState('');
  const [brief, setBrief] = useState('');
  const [prefLang, setPrefLang] = useState(language);
  const [docInfo, setDocInfo] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const fileRef = useRef(null);

  const handleFile = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const res = await api.uploadDocument(file);
      setDocInfo(res);
      if (res.extracted_text) {
        setBrief((prev) => (prev ? `${prev}\n\n${res.extracted_text}` : res.extracted_text));
      }
      onNotify(res.notes || `Processed ${res.filename}`, res.extracted_text ? 'success' : 'info');
    } catch (err) {
      onNotify(err.message || 'File upload failed.', 'error');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const submit = async (e) => {
    e.preventDefault();
    if (brief.trim().length < 5) {
      onNotify('Please enter at least 5 characters describing your project.', 'error');
      return;
    }
    setSubmitting(true);
    try {
      const project = await api.createProject({
        name: name.trim() || undefined,
        brief: brief.trim(),
        preferred_language: prefLang,
        source_document_id: docInfo?.document_id || null,
      });
      onNotify(`Created "${project.name}" with ${project.requirements.length} analyzed requirements.`, 'success');
      onProjectCreated(project);
    } catch (err) {
      onNotify(err.message || 'Could not analyze brief.', 'error');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6 pb-10">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">Create New Project</h1>
        <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">
          Each project gets its own unique ID, isolated persistent memory, version snapshots, and clarification log.
        </p>
      </div>

      <form onSubmit={submit} className="card p-6 space-y-5">
        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1.5">
            Project Name (optional — auto-inferred if blank)
          </label>
          <input
            className="input-field"
            placeholder="e.g., AgriConnect Marketplace"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </div>

        <div>
          <label className="block text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1.5">
            Interaction Language
          </label>
          <div className="inline-flex rounded-xl border border-slate-200 dark:border-navy-700 p-1 bg-slate-50 dark:bg-navy-950/60 gap-1">
            {LANGUAGES.map((l) => (
              <button
                key={l.code}
                type="button"
                onClick={() => setPrefLang(l.code)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition ${
                  prefLang === l.code
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-white dark:hover:bg-navy-800'
                }`}
              >
                <Globe className="w-3.5 h-3.5" />
                {l.label}
              </button>
            ))}
          </div>
        </div>

        <div>
          <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
            <label className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Project Request / Brief *
            </label>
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
              className="btn-secondary py-1.5 px-3 text-xs"
            >
              {uploading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Upload className="w-3.5 h-3.5" />}
              Upload PDF / DOCX / Image
            </button>
          </div>
          <textarea
            className="input-field min-h-[160px]"
            placeholder={labels.briefPlaceholder}
            value={brief}
            onChange={(e) => setBrief(e.target.value)}
          />
          {docInfo && (
            <div className="mt-2 flex items-start gap-2 text-xs bg-blue-50 dark:bg-navy-800/80 border border-blue-200 dark:border-blue-800/60 rounded-xl px-3 py-2 text-blue-800 dark:text-cyan-200">
              <FileText className="w-4 h-4 shrink-0 mt-0.5" />
              <div>
                <strong>{docInfo.filename}</strong> ({Math.round(docInfo.size_bytes / 1024)} KB) — {docInfo.notes}
              </div>
            </div>
          )}
        </div>

        <div className="space-y-2">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400">Try a realistic sample brief:</div>
          <div className="grid sm:grid-cols-2 gap-2">
            {SAMPLE_BRIEFS.map((s) => (
              <button
                key={s.title}
                type="button"
                onClick={() => {
                  setBrief(s.brief);
                  setPrefLang(s.lang);
                }}
                className="text-left p-2.5 rounded-xl border border-slate-200 dark:border-navy-700 hover:border-blue-400 dark:hover:border-blue-600 bg-slate-50 dark:bg-navy-950/60 transition"
              >
                <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{s.title}</div>
                <div className="text-[11px] text-slate-500 dark:text-slate-400 line-clamp-1 mt-0.5">{s.brief}</div>
              </button>
            ))}
          </div>
        </div>

        <div className="pt-2 flex justify-end">
          <button type="submit" disabled={submitting} className="btn-primary px-6">
            {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
            {submitting ? 'Analyzing brief…' : 'Create & Analyze Project'}
          </button>
        </div>
      </form>
    </div>
  );
}
