import React from 'react';

export default function StatCard({ title, value, subtitle, icon: Icon, trend, color = 'emerald' }) {
  return (
    <div className="glass-card p-5 rounded-2xl border border-emerald-100/90 hover:border-emerald-200 transition-all shadow-xs">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-slate-500">{title}</span>
        {Icon && (
          <div className="p-2 rounded-xl bg-emerald-50 border border-emerald-100 text-emerald-600">
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>
      <p className="text-2xl font-bold text-slate-900 mt-2 tracking-tight">{value}</p>
      {subtitle && (
        <p className="text-xs text-slate-500 mt-1 flex items-center gap-1">
          {subtitle}
        </p>
      )}
    </div>
  );
}
