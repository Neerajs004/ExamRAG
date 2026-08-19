import React from 'react';
import { AlertTriangle, X } from 'lucide-react';

export default function ErrorAlert({ message, onClose }) {
  if (!message) return null;

  return (
    <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm flex items-start gap-3 my-3">
      <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
      <div className="flex-1">
        <p className="font-semibold text-rose-200">Error Encountered</p>
        <p className="mt-0.5 text-rose-300/90 leading-relaxed">{message}</p>
      </div>
      {onClose && (
        <button onClick={onClose} className="p-1 text-rose-400 hover:text-rose-200">
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
