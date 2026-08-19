import React, { useState, useEffect } from 'react';
import Sidebar from './components/Layout/Sidebar';
import Header from './components/Layout/Header';
import Dashboard from './pages/Dashboard';
import Documents from './pages/Documents';
import Chat from './pages/Chat';
import Evaluation from './pages/Evaluation';
import Settings from './pages/Settings';
import { useDocuments } from './hooks/useDocuments';
import { useChat } from './hooks/useChat';
import { healthCheck } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [devMode, setDevMode] = useState(false);
  const [systemStatus, setSystemStatus] = useState(null);
  const [initialQuery, setInitialQuery] = useState(null);

  // Document Management Hook
  const {
    documents,
    loading: docsLoading,
    uploading,
    uploadProgress,
    uploadStage,
    error: docsError,
    handleUpload,
    handleDelete,
    fetchDocuments,
    setError: setDocsError,
  } = useDocuments();

  // Chat Hook
  const {
    messages,
    conversationId,
    loading: chatLoading,
    error: chatError,
    sendQuery,
    newConversation,
    clearCurrentConversation,
    setError: setChatError,
  } = useChat();

  // Poll backend health on startup
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await healthCheck();
        setSystemStatus(res);
      } catch (err) {
        setSystemStatus({ status: 'offline' });
      }
    };
    checkHealth();
  }, []);

  const handleNavigateToChatWithQuery = (qText) => {
    setInitialQuery(qText);
    setActiveTab('chat');
  };

  return (
    <div className="min-h-screen flex bg-[#f2f6f3] text-slate-800 selection:bg-emerald-500/20 font-sans">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        systemStatus={systemStatus}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
      />

      {/* Main Content Workspace */}
      <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
        <Header
          activeTab={activeTab}
          setMobileOpen={setMobileOpen}
          devMode={devMode}
          setDevMode={setDevMode}
        />

        <main className="p-4 sm:p-6 max-w-7xl w-full mx-auto flex-1">
          {activeTab === 'dashboard' && (
            <Dashboard
              documents={documents}
              systemStatus={systemStatus}
              onNavigateToDocs={() => setActiveTab('documents')}
              onNavigateToChat={handleNavigateToChatWithQuery}
            />
          )}

          {activeTab === 'documents' && (
            <Documents
              documents={documents}
              loading={docsLoading}
              uploading={uploading}
              uploadProgress={uploadProgress}
              uploadStage={uploadStage}
              error={docsError}
              handleUpload={handleUpload}
              handleDelete={handleDelete}
              fetchDocuments={fetchDocuments}
              setError={setDocsError}
            />
          )}

          {activeTab === 'chat' && (
            <Chat
              messages={messages}
              conversationId={conversationId}
              loading={chatLoading}
              error={chatError}
              sendQuery={sendQuery}
              newConversation={newConversation}
              clearCurrentConversation={clearCurrentConversation}
              setError={setChatError}
              devMode={devMode}
              initialQuery={initialQuery}
              clearInitialQuery={() => setInitialQuery(null)}
            />
          )}

          {activeTab === 'evaluation' && <Evaluation />}

          {activeTab === 'settings' && (
            <Settings devMode={devMode} setDevMode={setDevMode} />
          )}
        </main>
      </div>
    </div>
  );
}
