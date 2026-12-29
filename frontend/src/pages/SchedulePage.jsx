import React, { useCallback, useEffect, useState } from 'react';
import { CalendarPlus, Trash2, CheckCircle, MapPin } from 'lucide-react';
import { apiFetch } from '../lib/api';
import { useToast } from '../context/ToastContext';

export default function SchedulePage() {
  const { addToast } = useToast();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    title: '',
    company: '',
    event_type: 'Interview',
    event_date: '',
    location_or_link: '',
    notes: ''
  });

  const loadEvents = useCallback(async () => {
    try {
      const data = await apiFetch('/api/schedule');
      setEvents(data.events || []);
    } catch (err) {
      addToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  }, [addToast]);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await apiFetch('/api/schedule', { method: 'POST', body: JSON.stringify(form) });
      addToast('Event scheduled!', 'success');
      setForm({ title: '', company: '', event_type: 'Interview', event_date: '', location_or_link: '', notes: '' });
      loadEvents();
    } catch (err) {
      addToast(err.message, 'error');
    }
  };

  const handleStatus = async (id, status) => {
    try {
      await apiFetch(`/api/schedule/${id}`, { method: 'PUT', body: JSON.stringify({ status }) });
      addToast(`Marked as ${status}`, 'success');
      loadEvents();
    } catch (err) {
      addToast(err.message, 'error');
    }
  };

  const handleDelete = async (id) => {
    try {
      await apiFetch(`/api/schedule/${id}`, { method: 'DELETE' });
      addToast('Event removed', 'success');
      loadEvents();
    } catch (err) {
      addToast(err.message, 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900">Interview &amp; Test Schedule</h1>
        <p className="text-sm text-slate-500">Keep track of online assessments, technical rounds, and application deadlines.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
        <form onSubmit={handleCreate} className="bg-white border border-slate-200 rounded-2xl p-5 space-y-3.5">
          <h2 className="font-display font-bold text-slate-900 flex items-center gap-2">
            <CalendarPlus className="w-4 h-4 text-indigo-600" />
            <span>Add Event</span>
          </h2>
          <input
            required
            placeholder="Round title (e.g., Technical Interview)"
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
          />
          <input
            placeholder="Company (e.g., Atlassian)"
            value={form.company}
            onChange={(e) => setForm({ ...form, company: e.target.value })}
            className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
          />
          <div className="grid grid-cols-2 gap-2.5">
            <select
              value={form.event_type}
              onChange={(e) => setForm({ ...form, event_type: e.target.value })}
              className="px-3 py-2 border border-slate-200 rounded-xl text-sm"
            >
              <option value="Interview">Interview</option>
              <option value="Test">Test</option>
              <option value="Deadline">Deadline</option>
              <option value="Prep">Prep</option>
            </select>
            <input
              required
              type="datetime-local"
              value={form.event_date}
              onChange={(e) => setForm({ ...form, event_date: e.target.value })}
              className="px-3 py-2 border border-slate-200 rounded-xl text-sm"
            />
          </div>
          <input
            placeholder="Meeting link or venue"
            value={form.location_or_link}
            onChange={(e) => setForm({ ...form, location_or_link: e.target.value })}
            className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
          />
          <textarea
            rows={2}
            placeholder="Prep notes..."
            value={form.notes}
            onChange={(e) => setForm({ ...form, notes: e.target.value })}
            className="w-full px-3.5 py-2 border border-slate-200 rounded-xl text-sm"
          />
          <button type="submit" className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold">
            Save Event
          </button>
        </form>

        <div className="lg:col-span-2 space-y-3">
          {loading ? (
            <div className="h-40 bg-slate-200/60 animate-pulse rounded-2xl" />
          ) : events.length === 0 ? (
            <div className="bg-white border border-dashed border-slate-300 rounded-2xl p-10 text-center text-sm text-slate-500">
              No scheduled events yet.
            </div>
          ) : (
            events.map((ev) => (
              <div key={ev.id} className="bg-white border border-slate-200 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700">
                      {ev.event_type}
                    </span>
                    <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                      ev.status === 'Completed' ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-700'
                    }`}>
                      {ev.status}
                    </span>
                  </div>
                  <h3 className="font-semibold text-slate-900">{ev.title} {ev.company ? `— ${ev.company}` : ''}</h3>
                  <div className="text-xs text-slate-500 flex flex-wrap gap-3 mt-1">
                    <span>{ev.event_date.replace('T', ' ')}</span>
                    {ev.location_or_link && (
                      <span className="inline-flex items-center gap-1"><MapPin className="w-3 h-3" />{ev.location_or_link}</span>
                    )}
                  </div>
                  {ev.notes && <p className="text-xs text-slate-600 mt-1.5">{ev.notes}</p>}
                </div>

                <div className="flex items-center gap-2">
                  {ev.status !== 'Completed' && (
                    <button
                      onClick={() => handleStatus(ev.id, 'Completed')}
                      className="p-2 rounded-xl border border-slate-200 text-emerald-600 hover:bg-emerald-50"
                      title="Mark completed"
                    >
                      <CheckCircle className="w-4 h-4" />
                    </button>
                  )}
                  <button
                    onClick={() => handleDelete(ev.id)}
                    className="p-2 rounded-xl border border-slate-200 text-rose-600 hover:bg-rose-50"
                    title="Delete event"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
