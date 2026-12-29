import React, { useCallback, useEffect, useState } from 'react';
import { MessageSquareHeart, Sparkles } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { useToast } from '../context/ToastContext';

export default function SentimentPage() {
  const { addToast } = useToast();
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  const loadHistory = useCallback(async () => {
    try {
      const data = await apiFetch('/api/ai/sentiment/history');
      setHistory(data.analyses || []);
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
      const data = await apiFetch('/api/ai/sentiment', {
        method: 'POST',
        body: JSON.stringify({ text })
      });
      setResult(data.analysis);
      addToast('Tone analysis ready!', 'success');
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
        <h1 className="font-display text-2xl font-bold text-slate-900">English &amp; Hinglish Sentiment Coach</h1>
        <p className="text-sm text-slate-500">Test interview answers or placement reflections in English or Hinglish for tone coaching.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        <form onSubmit={handleAnalyze} className="bg-white border border-slate-200 rounded-2xl p-6 space-y-4">
          <textarea
            required
            rows={6}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="e.g., Interview achha gaya, I explained my FastAPI project confidently..."
            className="w-full px-3.5 py-2.5 border border-slate-200 rounded-xl text-sm"
          />
          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold flex items-center justify-center gap-2 disabled:opacity-60"
          >
            <MessageSquareHeart className="w-4 h-4" />
            <span>{loading ? 'Analyzing...' : 'Analyze Tone & Sentiment'}</span>
          </button>
        </form>

        <div className="space-y-4">
          {result ? (
            <div className="bg-white border border-slate-200 rounded-2xl p-6 space-y-3">
              <div className="flex items-center justify-between">
                <span className={`px-3 py-1 rounded-full text-sm font-bold ${
                  result.sentiment === 'Positive'
                    ? 'bg-emerald-50 text-emerald-700'
                    : result.sentiment === 'Negative'
                    ? 'bg-rose-50 text-rose-700'
                    : 'bg-amber-50 text-amber-700'
                }`}>
                  {result.sentiment} ({result.confidence}%)
                </span>
                <span className="text-xs font-semibold text-slate-500 inline-flex items-center gap-1">
                  <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                  {result.language} · {result.provider}
                </span>
              </div>
              <p className="text-sm text-slate-700 leading-relaxed">{result.tone_coaching}</p>
            </div>
          ) : (
            <div className="bg-white border border-dashed border-slate-300 rounded-2xl p-10 text-center text-sm text-slate-500">
              Submit an interview answer or feedback snippet to get sentiment and coaching feedback.
            </div>
          )}

          {history.length > 0 && (
            <div className="bg-white border border-slate-200 rounded-2xl p-5">
              <h3 className="font-display font-bold text-sm text-slate-900 mb-3">Recent Analyses</h3>
              <div className="divide-y divide-slate-100">
                {history.slice(0, 5).map((item) => (
                  <div key={item.id} className="py-2 flex items-center justify-between gap-3 text-sm">
                    <span className="text-slate-600 truncate">{item.input_text}</span>
                    <span className="text-xs font-semibold text-indigo-600 shrink-0">{item.sentiment}</span>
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
