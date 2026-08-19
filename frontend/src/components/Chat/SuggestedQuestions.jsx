import React from 'react';
import { Sparkles } from 'lucide-react';

export default function SuggestedQuestions({ onSelectQuestion }) {
  const suggestions = [
    "What is the maximum age limit and upper age relaxation?",
    "What is the application fee for General vs SC/ST candidates?",
    "What is the required educational qualification and degree percentage?",
    "What are the opening and closing dates for online applications?"
  ];

  return (
    <div className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200/90 space-y-3">
      <div className="flex items-center gap-2 text-xs font-semibold text-slate-800">
        <Sparkles className="w-3.5 h-3.5 text-teal-600" />
        <span>Suggested Questions Based on Exam Notifications</span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
        {suggestions.map((q, idx) => (
          <button
            key={idx}
            onClick={() => onSelectQuestion(q)}
            className="p-2.5 rounded-xl bg-white border border-slate-200/90 hover:border-teal-400 hover:bg-slate-50 text-xs text-slate-700 hover:text-slate-900 transition text-left font-medium line-clamp-2"
          >
            "{q}"
          </button>
        ))}
      </div>
    </div>
  );
}
