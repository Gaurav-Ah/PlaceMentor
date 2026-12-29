import React, { useCallback, useEffect, useState } from 'react';
import { FileSearch, Upload, Sparkles, Check, AlertTriangle } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { useToast } from '../context/ToastContext';

export default function AtsPage() {
  const { addToast } = useToast();
  const [jobTitle, setJobTitle] = useState('Software Development Engineer');
  const [jobDescription, setJobDescription] = useState('');
  const [resumeText, setResumeText] = useState('');
  const [resumeFile, setResumeFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  const loadHistory = useCallback(async () => {
    try {
      const data = await apiFetch('/api/ai/ats/history');
      setHistory(data.scans || []);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append('job_title', jobTitle);
      fd.append('job_description', jobDescription);
      if (resumeFile) {
        fd.append('resume_file', resumeFile);
      } else {
        fd.append('resume_text', resumeText);
      }
      const data = await apiFetch('/api/ai/ats', { method: 'POST', body: fd });
      setResult(data.scan);
      addToast('ATS analysis complete!', 'success');
      loadHistory();
    } catch (err) {
      addToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900">AI ATS Resume Checker</h1>
        <p className="text-sm text-slate-500">Powered by Gemini 2.5 Flash on the backend — upload a PDF or paste your resume.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        <form onSubmit={handleAnalyze} className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Target Role</label>
            <input
              required
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
              className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Job Description</label>
            <textarea
              required
              rows={5}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the job description or required skills..."
              className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Resume PDF (optional)</label>
            <label className="flex items-center gap-2 px-4 py-2.5 border border-dashed border-slate-300 rounded-xl cursor-pointer hover:bg-slate-50 text-sm text-slate-600">
              <Upload className="w-4 h-4 text-indigo-600" />
              <span>{resumeFile ? resumeFile.name : 'Choose PDF resume (max 5 MB)'}</span>
              <input
                type="file"
                accept=".pdf"
                className="hidden"
                onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
              />
            </label>
          </div>

          {!resumeFile && (
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Or Paste Resume Text</label>
              <textarea
                rows={6}
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                placeholder="Paste your resume summary, skills, and projects..."
                className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold flex items-center justify-center gap-2 disabled:opacity-60"
          >
            <FileSearch className="w-4 h-4" />
            <span>{loading ? 'Analyzing with Gemini...' : 'Check ATS Match'}</span>
          </button>
        </form>

        <div className="space-y-4">
          {result ? (
            <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wide text-slate-400">ATS Match Score</span>
                  <div className="text-4xl font-display font-extrabold text-indigo-600">{result.ats_score}%</div>
                </div>
                <span className="px-3 py-1 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 inline-flex items-center gap-1">
                  <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                  {result.provider === 'gemini' ? 'Gemini 2.5 Flash' : 'Demo Mode'}
                </span>
              </div>

              <p className="text-sm text-slate-600">{result.summary}</p>

              <div>
                <h3 className="text-xs font-bold uppercase text-emerald-700 mb-2 flex items-center gap-1">
                  <Check className="w-3.5 h-3.5" /> Matched Keywords
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {(result.matched_keywords || []).map((k) => (
                    <span key={k} className="px-2.5 py-0.5 bg-emerald-50 text-emerald-700 rounded-full text-xs font-medium">{k}</span>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-xs font-bold uppercase text-amber-700 mb-2 flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5" /> Missing Keywords
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {(result.missing_keywords || []).map((k) => (
                    <span key={k} className="px-2.5 py-0.5 bg-amber-50 text-amber-700 rounded-full text-xs font-medium">{k}</span>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-xs font-bold uppercase text-slate-500 mb-2">Actionable Fixes</h3>
                <ul className="list-disc pl-5 space-y-1 text-sm text-slate-700">
                  {(result.suggestions || []).map((s, idx) => (
                    <li key={idx}>{s}</li>
                  ))}
                </ul>
              </div>
            </div>
          ) : (
            <div className="bg-white border border-dashed border-slate-300 rounded-2xl p-10 text-center text-sm text-slate-500">
              Submit a resume and job description to view your ATS match score, missing keywords, and AI suggestions.
            </div>
          )}

          {history.length > 0 && (
            <div className="bg-white border border-slate-200 rounded-2xl p-5">
              <h3 className="font-display font-bold text-sm text-slate-900 mb-3">Recent Scans</h3>
              <div className="divide-y divide-slate-100">
                {history.slice(0, 5).map((h) => (
                  <div key={h.id} className="py-2 flex items-center justify-between text-sm">
                    <span className="font-medium text-slate-700 truncate">{h.job_title}</span>
                    <span className="font-bold text-indigo-600">{h.ats_score}%</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
