import React, { useState } from 'react';
import { BookOpen, FileText, Upload, RefreshCw, Layers } from 'lucide-react';
import UploadZone from '../components/Documents/UploadZone';
import DocumentCard from '../components/Documents/DocumentCard';
import DocumentDetailsModal from '../components/Documents/DocumentDetailsModal';
import ErrorAlert from '../components/Common/ErrorAlert';
import LoadingSkeleton from '../components/Common/LoadingSkeleton';

export default function Documents({
  documents,
  loading,
  uploading,
  uploadProgress,
  uploadStage,
  error,
  handleUpload,
  handleDelete,
  fetchDocuments,
  setError,
}) {
  const [selectedDoc, setSelectedDoc] = useState(null);

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-teal-600" />
            Document Manager
          </h3>
          <p className="text-xs text-slate-500 mt-1">
            Upload government examination PDFs. Texts are chunked, embedded into 384d vectors, and indexed into Qdrant & BM25.
          </p>
        </div>
        <button
          onClick={fetchDocuments}
          disabled={loading}
          className="px-3 py-1.5 rounded-xl bg-white hover:bg-slate-50 border border-slate-200 text-xs text-slate-700 font-medium flex items-center gap-1.5 transition"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </button>
      </div>

      <ErrorAlert message={error} onClose={() => setError(null)} />

      {/* Drag & Drop Upload Zone */}
      <UploadZone
        onUpload={handleUpload}
        uploading={uploading}
        uploadProgress={uploadProgress}
        uploadStage={uploadStage}
      />

      {/* Document List Header */}
      <div className="flex items-center justify-between pt-2">
        <h4 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
          <span>Uploaded Documents</span>
          <span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded-full text-xs font-mono">
            {documents.length}
          </span>
        </h4>
      </div>

      {/* Documents Grid / Skeleton */}
      {loading && documents.length === 0 ? (
        <LoadingSkeleton count={3} height="h-28" />
      ) : documents.length === 0 ? (
        <div className="glass-card p-12 rounded-2xl border border-slate-200/90 text-center space-y-3">
          <FileText className="w-10 h-10 text-slate-400 mx-auto" />
          <p className="text-sm font-semibold text-slate-700">No examination documents uploaded</p>
          <p className="text-xs text-slate-500 max-w-md mx-auto leading-relaxed">
            Drag and drop a PDF file above to index its contents into Qdrant for semantic search and grounded answering.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {documents.map((doc) => (
            <DocumentCard
              key={doc.document_id || doc.id}
              doc={doc}
              onViewDetails={setSelectedDoc}
              onDelete={handleDelete}
            />
          ))}
        </div>
      )}

      {/* Document Details Modal */}
      <DocumentDetailsModal doc={selectedDoc} onClose={() => setSelectedDoc(null)} />
    </div>
  );
}
