import React, { useState } from 'react';
import { Layers, Play, Loader2, CheckCircle2, AlertCircle, BarChart2 } from 'lucide-react';
import { runEvaluation } from '../services/api';
import MetricCard from '../components/Evaluation/MetricCard';
import AblationTable from '../components/Evaluation/AblationTable';
import LatencyBreakdown from '../components/Evaluation/LatencyBreakdown';
import ErrorAlert from '../components/Common/ErrorAlert';

export default function Evaluation() {
  const [report, setReport] = useState(null);
  const [evaluating, setEvaluating] = useState(false);
  const [error, setError] = useState(null);
  const [dataset, setDataset] = useState('multi_doc_eval');

  const handleRunEval = async () => {
    setEvaluating(true);
    setError(null);
    try {
      const data = await runEvaluation(dataset, 5);
      setReport(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setEvaluating(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Layers className="w-5 h-5 text-teal-600" />
            Automated RAG Evaluation Framework
          </h3>
          <p className="text-xs text-slate-500 mt-1">
            Quantitatively measures Precision@K, Recall@K, Groundedness/Faithfulness, Citation Accuracy, and Latency distribution across dataset benchmarks.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={dataset}
            onChange={(e) => setDataset(e.target.value)}
            disabled={evaluating}
            className="px-3 py-1.5 rounded-xl bg-white border border-slate-200 text-xs text-slate-700 font-medium focus:outline-none shadow-xs"
          >
            <option value="multi_doc_eval">Multi-Doc Corpus (30 Questions)</option>
            <option value="sample_eval">Sample RRB JE (20 Questions)</option>
          </select>

          <button
            onClick={handleRunEval}
            disabled={evaluating}
            className="px-4 py-2 bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-white rounded-xl text-xs font-semibold flex items-center gap-2 transition shadow-md shadow-teal-600/20"
          >
            {evaluating ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" /> Evaluating Dataset...
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-white" /> Run Evaluation
              </>
            )}
          </button>
        </div>
      </div>

      <ErrorAlert message={error} onClose={() => setError(null)} />

      {!report ? (
        <div className="glass-card p-12 rounded-2xl border border-slate-200/90 text-center space-y-4">
          <BarChart2 className="w-12 h-12 text-slate-400 mx-auto" />
          <h4 className="text-base font-bold text-slate-800">No Evaluation Results Displayed</h4>
          <p className="text-xs text-slate-500 max-w-md mx-auto leading-relaxed">
            Click <strong className="text-slate-800">"Run Evaluation"</strong> above to trigger the backend benchmark on the 30-question dataset. Results are computed live without hard-coded statistics.
          </p>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Summary Stat Cards Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            <MetricCard
              title="Precision@1"
              value={`${(report.retrieval.precision_at_1 * 100).toFixed(1)}%`}
              subtitle="Top-1 accuracy"
              category="retrieval"
            />
            <MetricCard
              title="Recall@5"
              value={`${(report.retrieval.recall_at_5 * 100).toFixed(1)}%`}
              subtitle="Top-5 chunk recall"
              category="retrieval"
            />
            <MetricCard
              title="PageHit@5"
              value={`${(report.retrieval.page_hit_at_5 * 100).toFixed(1)}%`}
              subtitle="Page citation hit"
              category="retrieval"
            />
            <MetricCard
              title="Faithfulness"
              value={`${(report.generation.faithfulness * 100).toFixed(1)}%`}
              subtitle="Groundedness"
              category="generation"
            />
            <MetricCard
              title="Citation Acc"
              value={`${(report.citations.accuracy * 100).toFixed(1)}%`}
              subtitle="Exact page citation"
              category="citation"
            />
            <MetricCard
              title="Median Latency"
              value={`${report.latency.median_ms}ms`}
              subtitle={`P95: ${report.latency.p95_ms}ms`}
              category="latency"
            />
          </div>

          {/* Ablation Benchmark Table */}
          {report.retriever_comparison && (
            <AblationTable retrieverComparison={report.retriever_comparison} />
          )}

          {/* Latency Stage Breakdown */}
          {report.latency && (
            <LatencyBreakdown latency={report.latency} />
          )}
        </div>
      )}
    </div>
  );
}
