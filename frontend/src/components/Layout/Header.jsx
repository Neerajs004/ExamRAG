import React from 'react';
import { Menu, ShieldCheck, Code, Sparkles } from 'lucide-react';

export default function Header({ activeTab, setMobileOpen, devMode, setDevMode }) {
  const titles = {
    dashboard: 'System Overview & RAG Status',
    documents: 'Document Ingestion & Management',
    chat: 'Exam Assistant Chat Interface',
    evaluation: 'Quantitative RAG Evaluation & Benchmarks',
    settings: 'System Configuration & Developer Settings',
  };

  return (
    <header className="h-16 border-b border-emerald-100/90 bg-white/80 px-6 flex items-center justify-between backdrop-blur-md sticky top-0 z-20">
      <div className="flex items-center gap-3">
        <button
          onClick={() => setMobileOpen(true)}
          className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-emerald-50 md:hidden"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div>
          <h2 className="text-base font-semibold text-slate-900 capitalize leading-tight">
            {activeTab}
          </h2>
          <p className="text-xs text-slate-500 hidden sm:block">
            {titles[activeTab] || 'ExamRAG AI Assistant'}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* Developer Mode Toggle */}
        <button
          onClick={() => setDevMode(!devMode)}
          className={`px-3 py-1.5 rounded-xl text-xs font-medium flex items-center gap-2 border transition-all ${
            devMode
              ? 'bg-amber-50 text-amber-900 border-amber-300 font-semibold shadow-xs'
              : 'bg-slate-100 text-slate-600 border-slate-200 hover:text-slate-900 hover:bg-slate-200/60'
          }`}
          title="Toggle Retrieval Debug Scores in Chat"
        >
          <Code className="w-3.5 h-3.5" />
          <span>Dev Mode</span>
          <span className={`w-2 h-2 rounded-full ${devMode ? 'bg-amber-500 animate-pulse' : 'bg-slate-400'}`} />
        </button>

        {/* Grounded Status Pill */}
        <span className="hidden sm:flex items-center gap-1.5 px-3 py-1 bg-emerald-50 text-emerald-800 border border-emerald-200 rounded-full text-xs font-medium">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>Strictly Grounded RAG</span>
        </span>
      </div>
    </header>
  );
}
