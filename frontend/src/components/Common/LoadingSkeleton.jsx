import React from 'react';

export default function LoadingSkeleton({ count = 3, height = 'h-16' }) {
  return (
    <div className="space-y-3 animate-pulse">
      {Array.from({ length: count }).map((_, i) => (
        <div
          key={i}
          className={`w-full ${height} bg-slate-900/80 rounded-xl border border-slate-800/80`}
        />
      ))}
    </div>
  );
}
