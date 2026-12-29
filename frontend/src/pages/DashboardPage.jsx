import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Calendar, FileSearch, TrendingUp, ArrowRight } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { useAuth } from '../context/AuthContext';

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState({ jobs: [], apps: [], events: [], scans: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      apiFetch('/api/jobs').catch(() => ({ jobs: [] })),
      apiFetch('/api/jobs/applications').catch(() => ({ applications: [] })),
      apiFetch('/api/schedule').catch(() => ({ events: [] })),
      apiFetch('/api/ai/ats/history').catch(() => ({ scans: [] }))
    ]).then(([jobsRes, appsRes, schedRes, scansRes]) => {
      setData({
        jobs: jobsRes.jobs || [],
        apps: appsRes.applications || [],
        events: schedRes.events || [],
        scans: scansRes.scans || []
      });
      setLoading(false);
    });
  }, []);

  const latestAts = data.scans[0]?.ats_score ?? null;
  const upcomingEvents = data.events.filter((e) => e.status === 'Upcoming');

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900">
            Welcome back, {user?.full_name?.split(' ')[0] || 'Student'}
          </h1>
          <p className="text-sm text-slate-500">Track your placement drives, ATS readiness, and upcoming rounds.</p>
        </div>
        <Link
          to="/ats"
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold transition-colors"
        >
          <FileSearch className="w-4 h-4" />
          <span>Run ATS Scan</span>
        </Link>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <KpiCard icon={Briefcase} label="Open Drives" value={loading ? '—' : data.jobs.length} color="indigo" />
        <KpiCard icon={TrendingUp} label="Applications" value={loading ? '—' : data.apps.length} color="emerald" />
        <KpiCard icon={Calendar} label="Upcoming Rounds" value={loading ? '—' : upcomingEvents.length} color="amber" />
        <KpiCard
          icon={FileSearch}
          label="Latest ATS Score"
          value={loading ? '—' : latestAts !== null ? `${latestAts}%` : 'N/A'}
          color="violet"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* ATS Score Trend Visualization */}
        <div className="bg-white border border-slate-200 rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-bold text-slate-900">ATS Score Trend</h2>
            <Link to="/ats" className="text-xs font-semibold text-indigo-600 hover:underline flex items-center gap-1">
              <span>Analyze Resume</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          {data.scans.length === 0 ? (
            <div className="py-10 text-center text-sm text-slate-500 border border-dashed border-slate-200 rounded-xl">
              No ATS scans yet. Run your first resume check to see your score progression.
            </div>
          ) : (
            <div className="flex items-end gap-3 h-40 pt-4">
              {[...data.scans]
                .slice(0, 7)
                .reverse()
                .map((scan) => (
                  <div key={scan.id} className="flex-1 flex flex-col items-center gap-1.5 h-full justify-end">
                    <span className="text-xs font-semibold text-slate-700">{scan.ats_score}%</span>
                    <div
                      className="w-full max-w-[40px] bg-indigo-500 rounded-t-lg transition-all duration-300"
                      style={{ height: `${Math.max(12, scan.ats_score)}%` }}
                      title={`${scan.job_title}: ${scan.ats_score}%`}
                    />
                    <span className="text-[11px] text-slate-400 truncate max-w-full">{scan.job_title.split(' ')[0]}</span>
                  </div>
                ))}
            </div>
          )}
        </div>

        {/* Upcoming Schedule */}
        <div className="bg-white border border-slate-200 rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-bold text-slate-900">Upcoming Schedule</h2>
            <Link to="/schedule" className="text-xs font-semibold text-indigo-600 hover:underline flex items-center gap-1">
              <span>Manage</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          {upcomingEvents.length === 0 ? (
            <div className="py-10 text-center text-sm text-slate-500 border border-dashed border-slate-200 rounded-xl">
              No upcoming interviews or tests scheduled.
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {upcomingEvents.slice(0, 4).map((ev) => (
                <div key={ev.id} className="py-3 flex items-center justify-between gap-3">
                  <div>
                    <div className="text-sm font-semibold text-slate-900">{ev.title}</div>
                    <div className="text-xs text-slate-500">
                      {ev.company || 'Campus'} · {ev.event_date.replace('T', ' ')}
                    </div>
                  </div>
                  <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700">
                    {ev.event_type}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function KpiCard({ icon: Icon, label, value, color }) {
  const palette = {
    indigo: 'bg-indigo-50 text-indigo-600',
    emerald: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    violet: 'bg-violet-50 text-violet-600'
  };
  return (
    <div className="bg-white border border-slate-200 rounded-2xl p-5 flex items-center gap-4">
      <div className={`w-11 h-11 rounded-xl flex items-center justify-center ${palette[color]}`}>
        <Icon className="w-5 h-5" />
      </div>
      <div>
        <div className="text-xs font-medium text-slate-500">{label}</div>
        <div className="text-2xl font-display font-bold text-slate-900">{value}</div>
      </div>
    </div>
  );
}
