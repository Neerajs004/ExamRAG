import React from 'react';

export default function MetricCard({ title, value, subtitle, category = 'retrieval' }) {
  const categoryStyles = {
    retrieval: 'border-sky-500/30 text-sky-400',
    generation: 'border-indigo-500/30 text-indigo-400',
    citation: 'border-purple-500/30 text-purple-400',
    latency: 'border-amber-500/30 text-amber-400',
  };

  return (
    <div className="glass-card p-5 rounded-2xl border border-slate-200/90 hover:border-slate-300 transition-all shadow-xs">
      <p className="text-xs font-medium text-slate-500">{title}</p>
      <p className="text-2xl font-bold text-slate-900 mt-2 tracking-tight">{value}</p>
      {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
    </div>
  );
}
