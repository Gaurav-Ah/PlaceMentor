import React from 'react';
import { Link } from 'react-router-dom';

export function PrivacyPage() {
  return (
    <div className="min-h-screen bg-slate-50 py-12 px-4">
      <div className="max-w-3xl mx-auto bg-white border border-slate-200 rounded-2xl p-8 space-y-4">
        <h1 className="font-display text-2xl font-bold text-slate-900">Privacy Policy — PlaceMentor</h1>
        <p className="text-xs text-slate-500">Last updated: December 2026 · Developer: Gaurav Ahire</p>
        <p className="text-sm text-slate-600">
          PlaceMentor stores your account profile, placement applications, interview schedules, and AI scan history in PostgreSQL solely to power your placement preparation dashboard.
        </p>
        <p className="text-sm text-slate-600">
          When you run ATS or Sentiment checks, text is processed securely on our backend via Google Gemini 2.5 Flash (when configured). API keys are never exposed to the browser.
        </p>
        <p className="text-sm text-slate-600">
          For data deletion or privacy questions, contact <a href="mailto:gauravahire098@gmail.com" className="text-indigo-600 underline">gauravahire098@gmail.com</a>.
        </p>
        <Link to="/dashboard" className="inline-block text-sm font-semibold text-indigo-600 hover:underline">← Back to App</Link>
      </div>
    </div>
  );
}

export function TermsPage() {
  return (
    <div className="min-h-screen bg-slate-50 py-12 px-4">
      <div className="max-w-3xl mx-auto bg-white border border-slate-200 rounded-2xl p-8 space-y-4">
        <h1 className="font-display text-2xl font-bold text-slate-900">Terms of Service — PlaceMentor</h1>
        <p className="text-xs text-slate-500">Last updated: December 2026 · Developer: Gaurav Ahire</p>
        <p className="text-sm text-slate-600">
          PlaceMentor provides AI-assisted ATS scoring, interview communication coaching, and placement tracking for educational and career preparation purposes.
        </p>
        <p className="text-sm text-slate-600">
          AI suggestions are advisory only and do not guarantee shortlisting or job offers. Always verify official campus placement deadlines with your Training &amp; Placement cell.
        </p>
        <p className="text-sm text-slate-600">
          Support: <a href="mailto:gauravahire098@gmail.com" className="text-indigo-600 underline">gauravahire098@gmail.com</a>.
        </p>
        <Link to="/dashboard" className="inline-block text-sm font-semibold text-indigo-600 hover:underline">← Back to App</Link>
      </div>
    </div>
  );
}
