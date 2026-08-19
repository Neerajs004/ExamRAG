import React from 'react';
import { FileText, Scissors, Cpu, Database, Search, ArrowRight, ShieldCheck, Sparkles } from 'lucide-react';

export default function PipelineVisualizer() {
  const steps = [
    { title: 'PDF Ingestion', desc: 'PyMuPDF page-by-page text extraction', icon: FileText, color: 'text-blue-400' },
    { title: 'Smart Chunking', desc: '250-char chunking with 50-char overlap', icon: Scissors, color: 'text-indigo-400' },
    { title: 'Dense Embedding', desc: 'all-MiniLM-L6-v2 384d vectors', icon: Cpu, color: 'text-purple-400' },
    { title: 'Qdrant + BM25', desc: 'Vector DB & Keyword Indexing', icon: Database, color: 'text-cyan-400' },
    { title: 'RRF & Reranking', desc: 'RRF Rank Fusion + Cross-Encoder', icon: Search, color: 'text-amber-400' },
    { title: 'Grounded LLM', desc: 'Strict anti-hallucination prompt + citations', icon: Sparkles, color: 'text-emerald-400' },
  ];

  return (
    <div className="glass-card p-6 rounded-2xl border border-slate-200/90 space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">ExamRAG Pipeline Architecture</h3>
          <p className="text-xs text-slate-500">Production Hybrid Retrieval & Reranking Pipeline</p>
        </div>
        <span className="px-2.5 py-1 bg-teal-50 text-teal-700 border border-teal-200 rounded-full text-xs font-mono font-medium">
          FINAL_TOP_K = 3
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 pt-2">
        {steps.map((step, idx) => {
          const Icon = step.icon;
          return (
            <div
              key={idx}
              className="relative p-3.5 rounded-xl bg-slate-50/90 border border-slate-200/90 flex flex-col justify-between"
            >
              <div className="flex items-center justify-between mb-2">
                <div className={`p-2 rounded-lg bg-white border border-slate-200 shadow-xs ${step.color}`}>
                  <Icon className="w-4 h-4" />
                </div>
                <span className="text-[10px] font-mono text-slate-400 font-medium">0{idx + 1}</span>
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-800">{step.title}</p>
                <p className="text-[11px] text-slate-500 mt-0.5 leading-snug">{step.desc}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
