import React, { useCallback, useEffect, useState } from 'react';
import { Bookmark, Search, CheckCircle2, MapPin, IndianRupee } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { useToast } from '../context/ToastContext';

const STATUS_OPTIONS = ['Applied', 'Shortlisted', 'Interview', 'Offer', 'Rejected'];

export default function JobsPage() {
  const { addToast } = useToast();
  const [jobs, setJobs] = useState([]);
  const [search, setSearch] = useState('');
  const [jobType, setJobType] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchJobs = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (search.trim()) params.set('search', search.trim());
      if (jobType) params.set('job_type', jobType);
      const data = await apiFetch(`/api/jobs?${params.toString()}`);
      setJobs(data.jobs || []);
    } catch (err) {
      addToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  }, [search, jobType, addToast]);

  useEffect(() => {
    const t = setTimeout(fetchJobs, 250);
    return () => clearTimeout(t);
  }, [fetchJobs]);

  const handleBookmark = async (jobId) => {
    try {
      await apiFetch(`/api/jobs/${jobId}/bookmark`, { method: 'POST' });
      fetchJobs();
    } catch (err) {
      addToast(err.message, 'error');
    }
  };

  const handleApply = async (jobId) => {
    try {
      await apiFetch(`/api/jobs/${jobId}/apply`, { method: 'POST' });
      addToast('Application submitted!', 'success');
      fetchJobs();
    } catch (err) {
      addToast(err.message, 'error');
    }
  };

  const handleStatusChange = async (appId, status) => {
    try {
      await apiFetch(`/api/jobs/applications/${appId}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status })
      });
      addToast(`Updated status to ${status}`, 'success');
      fetchJobs();
    } catch (err) {
      addToast(err.message, 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900">Placement Drives &amp; Jobs</h1>
        <p className="text-sm text-slate-500">Filter opportunities, check your skill match, and track application stages.</p>
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by role, company, or skill..."
            className="w-full pl-10 pr-4 py-2.5 bg-white border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <select
          value={jobType}
          onChange={(e) => setJobType(e.target.value)}
          className="px-4 py-2.5 bg-white border border-slate-200 rounded-xl text-sm"
        >
          <option value="">All Types</option>
          <option value="Full-Time">Full-Time</option>
          <option value="Internship">Internship</option>
        </select>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-48 bg-slate-200/60 animate-pulse rounded-2xl" />
          ))}
        </div>
      ) : jobs.length === 0 ? (
        <div className="bg-white border border-dashed border-slate-300 rounded-2xl p-10 text-center text-sm text-slate-500">
          No placement drives matched your filters.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {jobs.map((job) => (
            <article key={job.id} className="bg-white border border-slate-200 rounded-2xl p-5 flex flex-col justify-between gap-4">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 mb-2">
                      {job.match_percent}% Skill Match
                    </span>
                    <h2 className="font-display font-bold text-lg text-slate-900">{job.title}</h2>
                    <div className="text-sm font-medium text-slate-600">{job.company}</div>
                  </div>
                  <button
                    onClick={() => handleBookmark(job.id)}
                    aria-label="Bookmark job"
                    className={`p-2 rounded-xl border ${
                      job.bookmarked ? 'bg-amber-50 border-amber-200 text-amber-600' : 'border-slate-200 text-slate-400 hover:text-slate-600'
                    }`}
                  >
                    <Bookmark className="w-4 h-4" fill={job.bookmarked ? 'currentColor' : 'none'} />
                  </button>
                </div>

                <p className="text-sm text-slate-500 mt-2 line-clamp-2">{job.description}</p>

                <div className="flex flex-wrap gap-3 text-xs text-slate-500 mt-3">
                  <span className="inline-flex items-center gap-1"><MapPin className="w-3.5 h-3.5" />{job.location}</span>
                  <span className="inline-flex items-center gap-1"><IndianRupee className="w-3.5 h-3.5" />{job.ctc_lpa} LPA</span>
                  <span>Min CGPA: {job.min_cgpa}</span>
                </div>

                <div className="flex flex-wrap gap-1.5 mt-3">
                  {job.required_skills.map((skill) => (
                    <span key={skill} className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded-md text-xs">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <div className="flex items-center justify-between pt-3 border-t border-slate-100">
                {job.application_status ? (
                  <div className="flex items-center gap-2 w-full justify-between">
                    <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700">
                      <CheckCircle2 className="w-4 h-4" />
                      {job.application_status}
                    </span>
                    <select
                      value={job.application_status}
                      onChange={(e) => handleStatusChange(job.application_id, e.target.value)}
                      className="text-xs border border-slate-200 rounded-lg px-2.5 py-1.5 bg-white"
                    >
                      {STATUS_OPTIONS.map((s) => (
                        <option key={s} value={s}>{s}</option>
                      ))}
                    </select>
                  </div>
                ) : (
                  <button
                    onClick={() => handleApply(job.id)}
                    className="w-full py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold transition-colors"
                  >
                    Apply Now
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
