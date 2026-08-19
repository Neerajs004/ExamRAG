import React from 'react';
import { MessageSquare, ArrowRight } from 'lucide-react';

export default function RecentQuestions({ onSelectQuestion }) {
  const sampleQuestions = [
    "What is the maximum age limit for General candidates?",
    "What is the application fee for SC/ST and female candidates?",
    "What educational qualification is required for Junior Engineer?",
    "What are the opening and closing dates for online application?"
  ];

  return (
    <div className="glass-card p-6 rounded-2xl border border-slate-200/90 space-y-4">
      <div className="flex items-center gap-2">
        <MessageSquare className="w-4 h-4 text-indigo-600" />
        <h3 className="text-sm font-semibold text-slate-900">Recommended Exam Queries</h3>
      </div>

      <div className="space-y-2">
        {sampleQuestions.map((q, idx) => (
          <button
            key={idx}
            onClick={() => onSelectQuestion(q)}
            className="w-full text-left p-3 rounded-xl bg-slate-50/90 border border-slate-200/90 hover:border-teal-400 hover:bg-white text-xs text-slate-700 hover:text-slate-900 transition flex items-center justify-between group font-medium"
          >
            <span>"{q}"</span>
            <ArrowRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-teal-600 group-hover:translate-x-0.5 transition" />
          </button>
        ))}
      </div>
    </div>
  );
}
