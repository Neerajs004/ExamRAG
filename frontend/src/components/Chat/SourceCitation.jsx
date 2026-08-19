import React, { useState } from 'react';
import { BookOpen, ChevronDown, ChevronUp, FileText, Layers, Hash } from 'lucide-react';

export default function SourceCitation({ sources }) {
  const [expanded, setExpanded] = useState(false);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-3 pt-3 border-t border-slate-100 text-xs">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center justify-between w-full text-slate-500 hover:text-teal-700 transition py-1 text-left font-medium"
      >
        <span className="flex items-center gap-1.5 font-semibold text-slate-700">
          <BookOpen className="w-3.5 h-3.5 text-teal-600" />
          Sources & Citations ({sources.length})
        </span>
        <span className="flex items-center gap-1 text-[11px]">
          {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </span>
      </button>

      {expanded && (
        <div className="mt-2.5 space-y-2">
          {sources.map((src, idx) => (
            <div
              key={idx}
              className="p-3 rounded-xl bg-slate-50/90 border border-slate-200/90 text-xs space-y-1.5 hover:border-slate-300 transition"
            >
              <div className="flex items-center justify-between">
                <span className="font-semibold text-teal-700 flex items-center gap-1.5">
                  <FileText className="w-3.5 h-3.5 text-teal-600" />
                  {src.document_name}
                </span>
                <span className="px-2 py-0.5 bg-white border border-slate-200 text-slate-700 rounded-md font-mono text-[10px]">
                  Page {src.page_number}
                </span>
              </div>

              {src.text_snippet && (
                <p className="text-slate-700 font-serif italic text-[11px] leading-relaxed border-l-2 border-teal-500/60 pl-2 py-0.5 bg-white/60 rounded-r-md">
                  "{src.text_snippet}"
                </p>
              )}

              <div className="flex items-center gap-3 text-[10px] text-slate-500 font-mono pt-1">
                {src.chunk_id && (
                  <span className="flex items-center gap-1">
                    <Hash className="w-3 h-3 text-slate-400" /> {src.chunk_id}
                  </span>
                )}
                {src.rerank_score !== undefined && (
                  <span className="text-amber-700 font-sans font-medium">
                    Rerank Score: {src.rerank_score > 0 ? `+${src.rerank_score.toFixed(2)}` : src.rerank_score.toFixed(2)}
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
