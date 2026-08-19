import React from 'react';
import { User, Bot, ShieldCheck, AlertCircle, Clock } from 'lucide-react';
import SourceCitation from './SourceCitation';
import RetrievalDebugCard from './RetrievalDebugCard';

export default function ChatMessage({ message, devMode }) {
  const isUser = message.sender === 'user';
  const isSystemError = message.isError;

  if (isUser) {
    return (
      <div className="flex justify-end gap-3 my-3">
        <div className="max-w-2xl bg-emerald-600 text-white p-4 rounded-2xl rounded-tr-sm shadow-sm text-sm leading-relaxed font-medium">
          {message.text}
        </div>
        <div className="w-8 h-8 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 flex items-center justify-center shrink-0 mt-0.5 shadow-xs">
          <User className="w-4 h-4" />
        </div>
      </div>
    );
  }

  if (isSystemError) {
    return (
      <div className="flex gap-3 my-3">
        <div className="w-8 h-8 rounded-xl bg-rose-50 border border-rose-200 text-rose-600 flex items-center justify-center shrink-0">
          <AlertCircle className="w-4 h-4" />
        </div>
        <div className="max-w-2xl bg-rose-50/80 border border-rose-200 text-rose-800 p-4 rounded-2xl text-sm">
          {message.text}
        </div>
      </div>
    );
  }

  const isGrounded = message.grounded !== false;

  return (
    <div className="flex gap-3 my-4">
      <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-400 text-white flex items-center justify-center shrink-0 shadow-sm shadow-emerald-600/20">
        <Bot className="w-4 h-4" />
      </div>

      <div className="max-w-3xl glass-card p-5 rounded-2xl rounded-tl-sm border border-emerald-100/90 space-y-3 flex-1">
        {/* Grounded Status Pill & Latency */}
        <div className="flex items-center justify-between border-b border-emerald-50 pb-2.5 text-xs">
          <div className="flex items-center gap-1.5">
            {isGrounded ? (
              <span className="flex items-center gap-1 text-emerald-800 font-medium bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded-full text-[11px]">
                <ShieldCheck className="w-3 h-3 text-emerald-600" /> Grounded in uploaded documents
              </span>
            ) : (
              <span className="flex items-center gap-1 text-amber-900 font-medium bg-amber-50 border border-amber-200 px-2.5 py-0.5 rounded-full text-[11px]">
                <AlertCircle className="w-3 h-3 text-amber-600" /> Information not found in uploaded documents
              </span>
            )}
          </div>

          {message.latency_ms > 0 && (
            <span className="text-slate-500 text-[11px] font-mono flex items-center gap-1">
              <Clock className="w-3 h-3 text-slate-400" /> {message.latency_ms.toFixed(1)}ms
            </span>
          )}
        </div>

        {/* Answer Text */}
        <div className="text-slate-800 text-sm leading-relaxed whitespace-pre-wrap font-sans">
          {message.text}
        </div>

        {/* Sources & Citations */}
        <SourceCitation sources={message.sources} />

        {/* Developer Mode Diagnostics */}
        {devMode && <RetrievalDebugCard debugData={message.retrieval_debug} />}
      </div>
    </div>
  );
}
