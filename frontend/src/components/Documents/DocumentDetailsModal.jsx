import React from 'react';
import { X, FileText, CheckCircle2, Layers, HardDrive, Calendar, ShieldCheck } from 'lucide-react';

export default function DocumentDetailsModal({ doc, onClose }) {
  if (!doc) return null;

  const formatFileSize = (bytes) => {
    if (!bytes) return 'Unknown size';
    const kb = bytes / 1024;
    if (kb < 1024) return `${kb.toFixed(1)} KB`;
    return `${(kb / 1024).toFixed(2)} MB`;
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-sm">
      <div className="glass-card w-full max-w-lg p-6 rounded-2xl border border-slate-200 shadow-2xl space-y-6 relative animate-in fade-in zoom-in-95 duration-200">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 p-1.5 rounded-lg text-slate-400 hover:text-slate-800 hover:bg-slate-100"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-3">
          <div className="p-3 rounded-xl bg-teal-50 text-teal-600 border border-teal-100">
            <FileText className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-900">{doc.filename}</h3>
            <p className="text-xs text-slate-500 mt-0.5">Exam Notification Document Metadata</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3 text-xs">
          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <span className="text-slate-500 flex items-center gap-1.5 font-medium">
              <FileText className="w-3.5 h-3.5 text-teal-600" /> Total Pages
            </span>
            <p className="text-base font-bold text-slate-900">{doc.page_count || 1}</p>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <span className="text-slate-500 flex items-center gap-1.5 font-medium">
              <Layers className="w-3.5 h-3.5 text-indigo-600" /> Total Chunks
            </span>
            <p className="text-base font-bold text-slate-900">{doc.chunk_count || 0}</p>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <span className="text-slate-500 flex items-center gap-1.5 font-medium">
              <HardDrive className="w-3.5 h-3.5 text-purple-600" /> File Size
            </span>
            <p className="text-base font-bold text-slate-900">{formatFileSize(doc.file_size_bytes || doc.file_size)}</p>
          </div>

          <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-1">
            <span className="text-slate-500 flex items-center gap-1.5 font-medium">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" /> Status
            </span>
            <p className="text-sm font-semibold text-emerald-700 uppercase">Indexed</p>
          </div>
        </div>

        <div className="p-4 bg-slate-50 rounded-xl border border-slate-200 text-xs space-y-2">
          <div className="flex justify-between text-slate-500">
            <span>Text Extraction:</span>
            <span className="text-slate-800 font-medium">{doc.text_extractable !== false ? 'PyMuPDF Text Extractable' : 'OCR / Image'}</span>
          </div>
          <div className="flex justify-between text-slate-500">
            <span>Vector Store Collection:</span>
            <span className="text-slate-800 font-mono">examrag_documents</span>
          </div>
          <div className="flex justify-between text-slate-500">
            <span>Embedding Dimensions:</span>
            <span className="text-slate-800 font-mono">384d (all-MiniLM-L6-v2)</span>
          </div>
        </div>

        <div className="flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 rounded-xl text-xs font-medium transition"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
