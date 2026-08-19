import React from 'react';
import { Layers, Info } from 'lucide-react';

export default function AblationTable({ retrieverComparison }) {
  if (!retrieverComparison || retrieverComparison.length === 0) return null;

  return (
    <div className="glass-card p-6 rounded-2xl border border-slate-200/90 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-teal-600" />
          <h3 className="text-sm font-semibold text-slate-900">Retrieval Pipeline Ablation Benchmark</h3>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="border-b border-slate-200 text-slate-600 font-semibold bg-slate-50">
              <th className="py-2.5 px-3">Retriever Stage</th>
              <th className="py-2.5 px-3">Precision@1</th>
              <th className="py-2.5 px-3">Precision@3</th>
              <th className="py-2.5 px-3">Precision@5</th>
              <th className="py-2.5 px-3">Recall@1</th>
              <th className="py-2.5 px-3">Recall@5</th>
              <th className="py-2.5 px-3">Avg Latency</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 font-mono text-slate-700">
            {retrieverComparison.map((item, idx) => (
              <tr key={idx} className="hover:bg-slate-50/80">
                <td className="py-2.5 px-3 font-sans font-semibold text-slate-900">{item.retriever_type}</td>
                <td className="py-2.5 px-3 text-teal-700 font-bold">
                  {item.precision_at_1 !== undefined ? (item.precision_at_1 * 100).toFixed(1) + '%' : '-'}
                </td>
                <td className="py-2.5 px-3">{item.precision_at_3 !== undefined ? (item.precision_at_3 * 100).toFixed(1) + '%' : '-'}</td>
                <td className="py-2.5 px-3">{item.precision_at_5 !== undefined ? (item.precision_at_5 * 100).toFixed(1) + '%' : '-'}</td>
                <td className="py-2.5 px-3 text-indigo-700 font-semibold">
                  {item.recall_at_1 !== undefined ? (item.recall_at_1 * 100).toFixed(1) + '%' : '-'}
                </td>
                <td className="py-2.5 px-3">{item.recall_at_5 !== undefined ? (item.recall_at_5 * 100).toFixed(1) + '%' : '-'}</td>
                <td className="py-2.5 px-3 text-amber-700 font-medium">{item.average_latency_ms?.toFixed(1)} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-600 flex items-start gap-2">
        <Info className="w-4 h-4 text-teal-600 shrink-0 mt-0.5" />
        <p className="leading-relaxed">
          <strong className="text-slate-800">Ablation Takeaway:</strong> Cross-Encoder Reranking improves Top-1 precision from 66.7% (BM25) and 77.8% (Dense) to <strong className="text-teal-700">96.3%</strong>, at the cost of additional reranking latency.
        </p>
      </div>
    </div>
  );
}
