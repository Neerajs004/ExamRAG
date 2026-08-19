import React, { useState, useRef, useEffect } from 'react';
import { MessageSquare, Send, Plus, Trash2, Loader2, Sparkles, AlertCircle } from 'lucide-react';
import ChatMessage from '../components/Chat/ChatMessage';
import SuggestedQuestions from '../components/Chat/SuggestedQuestions';
import ErrorAlert from '../components/Common/ErrorAlert';

export default function Chat({
  messages,
  conversationId,
  loading,
  error,
  sendQuery,
  newConversation,
  clearCurrentConversation,
  setError,
  devMode,
  initialQuery,
  clearInitialQuery,
}) {
  const [inputQuery, setInputQuery] = useState('');
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom of chat
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Handle initial query coming from Dashboard
  useEffect(() => {
    if (initialQuery) {
      sendQuery(initialQuery);
      if (clearInitialQuery) clearInitialQuery();
    }
  }, [initialQuery, sendQuery, clearInitialQuery]);

  const handleSubmit = (e) => {
    e?.preventDefault();
    if (!inputQuery.trim() || loading) return;
    sendQuery(inputQuery);
    setInputQuery('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSelectSuggested = (qText) => {
    sendQuery(qText);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-7rem)] max-w-4xl mx-auto w-full">
      {/* Top Controls Bar */}
      <div className="flex items-center justify-between pb-3 mb-2 border-b border-emerald-100/90 shrink-0">
        <div className="flex items-center gap-2">
          <MessageSquare className="w-4 h-4 text-emerald-600" />
          <h3 className="text-sm font-semibold text-slate-900">Grounded Exam Assistant</h3>
          <span className="px-2 py-0.5 bg-emerald-50 text-emerald-800 rounded-md font-mono text-[11px] border border-emerald-200/60">
            {conversationId}
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={newConversation}
            className="px-3 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 text-xs font-medium flex items-center gap-1.5 transition"
          >
            <Plus className="w-3.5 h-3.5" /> New Chat
          </button>
          <button
            onClick={clearCurrentConversation}
            className="p-1.5 rounded-xl bg-white hover:bg-emerald-50/40 text-slate-500 hover:text-rose-600 border border-emerald-100 text-xs font-medium transition"
            title="Clear Chat History"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      <ErrorAlert message={error} onClose={() => setError(null)} />

      {/* Messages Scroll Container */}
      <div className="flex-1 overflow-y-auto pr-2 space-y-4 min-h-0">
        {messages.length === 0 ? (
          <div className="py-12 space-y-6">
            <div className="glass-card p-8 rounded-2xl border border-emerald-100/90 text-center space-y-3">
              <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-400 text-white flex items-center justify-center mx-auto shadow-md shadow-emerald-600/20">
                <Sparkles className="w-6 h-6" />
              </div>
              <h3 className="text-base font-bold text-slate-900">Ask Questions Grounded in Exam Documents</h3>
              <p className="text-xs text-slate-500 max-w-lg mx-auto leading-relaxed">
                ExamRAG retrieves the exact relevant chunks from your uploaded notifications, reranks them using Cross-Encoder models, and provides answers strictly backed by page citations.
              </p>
            </div>

            <SuggestedQuestions onSelectQuestion={handleSelectSuggested} />
          </div>
        ) : (
          messages.map((msg) => (
            <ChatMessage key={msg.id} message={msg} devMode={devMode} />
          ))
        )}

        {/* Loading Spinner Indicator */}
        {loading && (
          <div className="flex gap-3 my-4">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-400 text-white flex items-center justify-center shrink-0">
              <Loader2 className="w-4 h-4 animate-spin" />
            </div>
            <div className="glass-card p-4 rounded-2xl rounded-tl-sm border border-emerald-100 text-xs text-slate-700 flex items-center gap-2">
              <span className="font-medium">Searching vector index, reranking candidate chunks, synthesizing grounded answer...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <form onSubmit={handleSubmit} className="pt-3 shrink-0">
        <div className="relative glass-card rounded-2xl border border-emerald-200/90 focus-within:border-emerald-500/80 transition-all shadow-md overflow-hidden bg-white/95">
          <textarea
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about uploaded examination notifications (Press Enter to send, Shift+Enter for newline)..."
            rows={2}
            disabled={loading}
            className="w-full bg-transparent px-4 py-3 text-xs sm:text-sm text-slate-800 placeholder-slate-400 focus:outline-none resize-none"
          />

          <div className="flex items-center justify-between px-4 py-2 border-t border-emerald-50 bg-[#f2f6f3]/60">
            <p className="text-[11px] text-slate-500">
              Answers are strictly grounded in uploaded PDFs. Hallucination guardrails active.
            </p>
            <button
              type="submit"
              disabled={!inputQuery.trim() || loading}
              className="px-4 py-1.5 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-40 disabled:hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold flex items-center gap-1.5 transition shadow-xs"
            >
              <span>Send</span>
              <Send className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}
