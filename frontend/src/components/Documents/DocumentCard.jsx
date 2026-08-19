import React from 'react';
import { FileText, CheckCircle2, Trash2, Eye, Calendar, Layers } from 'lucide-react';

export default function DocumentCard({ doc, onViewDetails, onDelete }) {
  const formattedDate = doc.created_at
    ? new Date(doc.created_at).toLocaleDateString(undefined, {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      })
    : 'Recently';

  const isIndexed = doc.status === 'indexed' || doc.status === 'TEXT_EXTRACTABLE' || !doc.status;

  return (
    <div className="glass-card p-5 rounded-2xl border border-slate-200/90 hover:border-slate-300 transition-all shadow-xs flex flex-col justify-between space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-3 min-w-0">
          <div className="p-2.5 rounded-xl bg-teal-50 text-teal-600 border border-teal-100 shrink-0 mt-0.5">
            <FileText className="w-5 h-5" />
          </div>
          <div className="min-w-0">
            <h4 className="text-sm font-semibold text-slate-900 truncate" title={doc.filename}>
              {doc.filename}
            </h4>
            <div className="flex items-center gap-3 text-xs text-slate-500 mt-1">
              <span>{doc.page_count || 1} pages</span>
              <span>·</span>
              <span>{doc.chunk_count || 0} chunks</span>
            </div>
          </div>
        </div>

        <span className="px-2.5 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-full text-xs font-medium flex items-center gap-1 shrink-0">
          <CheckCircle2 className="w-3 h-3" /> Indexed
        </span>
      </div>

      <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
        <span className="text-[11px] text-slate-500 flex items-center gap-1">
          <Calendar className="w-3 h-3 text-slate-400" /> {formattedDate}
        </span>

        <div className="flex items-center gap-2">
          <button
            onClick={() => onViewDetails(doc)}
            className="px-3 py-1.5 rounded-lg text-xs font-medium text-slate-700 hover:text-slate-900 bg-white hover:bg-slate-50 border border-slate-200 transition flex items-center gap-1.5"
          >
            <Eye className="w-3.5 h-3.5 text-slate-400" /> View
          </button>
          <button
            onClick={() => onDelete(doc.document_id || doc.id)}
            className="p-1.5 rounded-lg text-rose-500 hover:text-rose-700 hover:bg-rose-50 border border-transparent hover:border-rose-200 transition"
            title="Delete Document"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
