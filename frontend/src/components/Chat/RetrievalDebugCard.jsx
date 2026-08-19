import React, { useState } from 'react';
import { Code, ChevronDown, ChevronUp, Layers, Terminal } from 'lucide-react';

export default function RetrievalDebugCard({ debugData }) {
  const [open, setOpen] = useState(false);

  if (!debugData || debugData.length === 0) return null;

  return (
    <div className="mt-3 p-3 rounded-xl bg-amber-50/80 border border-amber-200 text-xs">
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center justify-between w-full text-amber-900 font-mono text-[11px] font-semibold"
      >
        <span className="flex items-center gap-1.5">
          <Terminal className="w-3.5 h-3.5 text-amber-600" />
          [DEV MODE] Retrieval Pipeline Diagnostics ({debugData.length} Chunks Evaluated)
        </span>
        {open ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
      </button>

      {open && (
        <div className="mt-2.5 space-y-2 overflow-x-auto">
          <table className="w-full text-left font-mono text-[11px] border-collapse">
            <thead>
              <tr className="border-b border-amber-200 text-amber-900 font-semibold">
                <th className="py-1 px-1.5">Chunk ID</th>
                <th className="py-1 px-1.5">Page</th>
                <th className="py-1 px-1.5">Dense Score</th>
                <th className="py-1 px-1.5">BM25 Score</th>
                <th className="py-1 px-1.5">RRF Score</th>
                <th className="py-1 px-1.5">Rerank Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-amber-200/60 text-slate-700">
              {debugData.map((item, idx) => (
                <tr key={idx} className="hover:bg-amber-100/50">
                  <td className="py-1 px-1.5 text-amber-900 font-semibold">{item.chunk_id}</td>
                  <td className="py-1 px-1.5">{item.page_number}</td>
                  <td className="py-1 px-1.5 text-teal-700 font-medium">{item.dense_score !== undefined ? item.dense_score.toFixed(4) : '-'}</td>
                  <td className="py-1 px-1.5 text-indigo-700 font-medium">{item.bm25_score !== undefined ? item.bm25_score.toFixed(2) : '-'}</td>
                  <td className="py-1 px-1.5 text-purple-700 font-medium">{item.rrf_score !== undefined ? item.rrf_score.toFixed(4) : '-'}</td>
                  <td className="py-1 px-1.5 text-emerald-700 font-bold">{item.rerank_score !== undefined ? item.rerank_score.toFixed(4) : '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
