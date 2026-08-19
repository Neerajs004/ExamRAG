import React from 'react';
import { Settings as SettingsIcon, ShieldCheck, Database, Cpu, Search, Layers, Server } from 'lucide-react';

export default function Settings({ devMode, setDevMode }) {
  const configs = [
    { label: 'Embedding Model Provider', val: 'sentence-transformers (all-MiniLM-L6-v2)', icon: Cpu },
    { label: 'Embedding Dimensions', val: '384 Dimensions', icon: Database },
    { label: 'Vector Database Engine', val: 'Qdrant (In-Memory / Local Port 6333)', icon: Server },
    { label: 'Hybrid Retrieval Fusion', val: 'Reciprocal Rank Fusion (k=60)', icon: Search },
    { label: 'Reranker Engine Model', val: 'Cross-Encoder (ms-marco-MiniLM-L-6-v2)', icon: Layers },
    { label: 'Top-K Candidate Retrieval', val: 'TOP_K = 10 (Dense) + 10 (BM25)', icon: Search },
    { label: 'Final Reranked Cutoff', val: 'FINAL_TOP_K = 3 (Optimal Default)', icon: ShieldCheck },
    { label: 'Text Chunk Size', val: '250 Characters (50 Overlap)', icon: Cpu },
    { label: 'LLM Answer Generator', val: 'Mock Grounded Synthesizer (Gemini Provider Compatible)', icon: Cpu },
  ];

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header Banner */}
      <div>
        <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <SettingsIcon className="w-5 h-5 text-teal-600" />
          System Architecture Configuration
        </h3>
        <p className="text-xs text-slate-500 mt-1">
          Non-secret backend pipeline configurations. Secrets, API keys, and database credentials remain securely on the backend server.
        </p>
      </div>

      {/* Developer Mode Card */}
      <div className="glass-card p-6 rounded-2xl border border-slate-200/90 flex items-center justify-between">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">Developer Mode & Retrieval Diagnostics</h4>
          <p className="text-xs text-slate-500 mt-1">
            Exposes dense scores, BM25 scores, RRF fusion weights, and Cross-Encoder rerank scores below assistant answers in the chat window.
          </p>
        </div>

        <button
          onClick={() => setDevMode(!devMode)}
          className={`px-4 py-2 rounded-xl text-xs font-semibold border transition-all ${
            devMode
              ? 'bg-amber-50 text-amber-800 border-amber-300 shadow-xs'
              : 'bg-slate-100 text-slate-600 border-slate-200 hover:text-slate-900 hover:bg-slate-200/60'
          }`}
        >
          {devMode ? 'Dev Mode Enabled' : 'Dev Mode Disabled'}
        </button>
      </div>

      {/* Configuration Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {configs.map((c, i) => {
          const Icon = c.icon;
          return (
            <div key={i} className="glass-card p-4 rounded-xl border border-slate-200/90 space-y-1">
              <span className="text-[11px] text-slate-500 font-medium flex items-center gap-1.5">
                <Icon className="w-3.5 h-3.5 text-teal-600" />
                {c.label}
              </span>
              <p className="text-xs font-semibold text-slate-900 font-mono">{c.val}</p>
            </div>
          );
        })}
      </div>

      {/* Security Note */}
      <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-600 space-y-1">
        <p className="font-semibold text-slate-800">Backend Configuration Security</p>
        <p className="text-slate-600 leading-relaxed">
          All external LLM API Keys, Qdrant cluster tokens, and PostgreSQL passwords are configured on the backend via <code className="text-teal-700 bg-teal-50 px-1 py-0.5 rounded border border-teal-200 font-mono">backend/.env</code> and never exposed to client browsers.
        </p>
      </div>
    </div>
  );
}
