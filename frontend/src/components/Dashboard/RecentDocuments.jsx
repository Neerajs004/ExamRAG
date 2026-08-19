import React from 'react';
import { FileText, CheckCircle2, ArrowRight, BookOpen } from 'lucide-react';

export default function RecentDocuments({ documents, onNavigateToDocs }) {
  const recentDocs = documents.slice(0, 4);

  return (
    <div className="glass-card p-6 rounded-2xl border border-slate-200/90 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-teal-600" />
          <h3 className="text-sm font-semibold text-slate-900">Indexed Document Corpus</h3>
        </div>
        <button
          onClick={onNavigateToDocs}
          className="text-xs text-teal-600 hover:text-teal-700 font-semibold flex items-center gap-1"
        >
          View All <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      {recentDocs.length === 0 ? (
        <div className="p-8 text-center bg-slate-50/80 rounded-xl border border-slate-200/90">
          <FileText className="w-8 h-8 text-slate-400 mx-auto mb-2" />
          <p className="text-sm font-medium text-slate-700">No documents uploaded yet</p>
          <p className="text-xs text-slate-500 mt-1">Upload a recruitment notification PDF to begin questioning.</p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {recentDocs.map((doc) => (
            <div
              key={doc.document_id || doc.id}
              className="p-3 rounded-xl bg-slate-50/90 border border-slate-200/90 flex items-center justify-between hover:border-slate-300 transition"
            >
              <div className="flex items-center gap-3 min-w-0">
                <div className="p-2 rounded-lg bg-teal-50 text-teal-600 border border-teal-100 shrink-0">
                  <FileText className="w-4 h-4" />
                </div>
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-slate-800 truncate">{doc.filename}</p>
                  <p className="text-[11px] text-slate-500 mt-0.5">
                    {doc.page_count} pages · {doc.chunk_count} chunks
                  </p>
                </div>
              </div>
              <span className="px-2.5 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-full text-[11px] font-medium flex items-center gap-1 shrink-0">
                <CheckCircle2 className="w-3 h-3" /> Indexed
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
