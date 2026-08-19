import React from 'react';
import { BarChart3, BookOpen, MessageSquare, Layers, Settings, ShieldCheck, X } from 'lucide-react';

export default function Sidebar({ activeTab, setActiveTab, systemStatus, mobileOpen, setMobileOpen }) {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
    { id: 'documents', label: 'Documents', icon: BookOpen },
    { id: 'chat', label: 'Assistant Chat', icon: MessageSquare },
    { id: 'evaluation', label: 'Evaluation', icon: Layers },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  const content = (
    <div className="flex flex-col h-full p-4">
      {/* Header / Logo */}
      <div className="flex items-center justify-between px-2 py-4 mb-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-400 flex items-center justify-center font-bold text-white shadow-md shadow-emerald-600/20">
            ER
          </div>
          <div>
            <h1 className="font-bold text-lg leading-none tracking-tight text-slate-900">ExamRAG</h1>
            <p className="text-xs text-slate-500 mt-1">AI Exam Assistant</p>
          </div>
        </div>
        {mobileOpen && (
          <button
            onClick={() => setMobileOpen(false)}
            className="p-1 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 md:hidden"
          >
            <X className="w-5 h-5" />
          </button>
        )}
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => {
                setActiveTab(item.id);
                if (mobileOpen) setMobileOpen(false);
              }}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                isActive
                  ? 'bg-emerald-50 text-emerald-800 border border-emerald-200 font-semibold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-emerald-50/50'
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? 'text-emerald-600' : 'text-slate-500'}`} />
              {item.label}
            </button>
          );
        })}
      </nav>

      {/* System Status Banner at Bottom */}
      <div className="p-3.5 bg-[#eef4f0]/90 rounded-xl border border-emerald-100 text-xs mt-auto">
        <div className="flex items-center justify-between text-slate-600 mb-1.5">
          <span className="font-medium text-slate-800">System Status</span>
          <span className="flex items-center gap-1.5 text-emerald-700 font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            {systemStatus?.status === 'healthy' ? 'Healthy' : 'Online'}
          </span>
        </div>
        <div className="text-slate-500 text-[11px] space-y-0.5 font-mono">
          <p>Qdrant: Connected</p>
          <p>Retriever: Hybrid RRF</p>
          <p>Reranker: MiniLM L6</p>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex w-64 bg-white/90 backdrop-blur-md border-r border-emerald-100/80 flex-col shrink-0">
        {content}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative w-64 bg-white border-r border-slate-200 h-full flex flex-col z-10">
            {content}
          </div>
        </div>
      )}
    </>
  );
}
