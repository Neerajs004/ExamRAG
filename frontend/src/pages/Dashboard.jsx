import React from 'react';
import { BookOpen, Layers, MessageSquare, ShieldCheck, Upload, Sparkles, CheckCircle2 } from 'lucide-react';
import StatCard from '../components/Common/StatCard';
import PipelineVisualizer from '../components/Dashboard/PipelineVisualizer';
import RecentDocuments from '../components/Dashboard/RecentDocuments';
import RecentQuestions from '../components/Dashboard/RecentQuestions';

export default function Dashboard({ documents, systemStatus, onNavigateToDocs, onNavigateToChat }) {
  const totalDocs = documents.length;
  const totalChunks = documents.reduce((sum, d) => sum + (d.chunk_count || 0), 0);
  const totalPages = documents.reduce((sum, d) => sum + (d.page_count || 0), 0);

  return (
    <div className="space-y-6">
      {/* Top Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Indexed Notifications"
          value={totalDocs}
          subtitle={`${totalPages} PDF pages parsed`}
          icon={BookOpen}
        />
        <StatCard
          title="Vector Chunks"
          value={totalChunks}
          subtitle="384d MiniLM embeddings"
          icon={Layers}
        />
        <StatCard
          title="Hybrid Retrieval"
          value="BM25 + Qdrant"
          subtitle="Reciprocal Rank Fusion"
          icon={Sparkles}
        />
        <StatCard
          title="Reranker Engine"
          value="Cross-Encoder"
          subtitle="ms-marco-MiniLM-L-6-v2"
          icon={ShieldCheck}
        />
      </div>

      {/* RAG Pipeline Visualizer */}
      <PipelineVisualizer />

      {/* Grid: Recent Documents & Recommended Queries */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <RecentDocuments documents={documents} onNavigateToDocs={onNavigateToDocs} />
        <RecentQuestions onSelectQuestion={onNavigateToChat} />
      </div>

      {/* Call to Action Banner */}
      <div className="glass-card p-6 rounded-2xl border border-emerald-100/90 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">Ready to query your competitive exam documents?</h4>
          <p className="text-xs text-slate-500 mt-1">Upload an RRB, SSC, UPSC, Banking or PSU notification PDF to get instant citation-grounded answers.</p>
        </div>
        <div className="flex gap-3 shrink-0">
          <button
            onClick={onNavigateToDocs}
            className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-semibold flex items-center gap-2 transition shadow-md shadow-emerald-600/20"
          >
            <Upload className="w-4 h-4" /> Upload Notification
          </button>
          <button
            onClick={() => onNavigateToChat("What is the maximum age limit?")}
            className="px-4 py-2 bg-white hover:bg-emerald-50/50 text-slate-800 rounded-xl text-xs font-semibold flex items-center gap-2 border border-emerald-200/80 transition"
          >
            <MessageSquare className="w-4 h-4" /> Start Assistant Chat
          </button>
        </div>
      </div>
    </div>
  );
}
