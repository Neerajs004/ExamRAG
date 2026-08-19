import React, { useRef, useState } from 'react';
import { Upload, FileText, CheckCircle2, Loader2, AlertCircle } from 'lucide-react';

export default function UploadZone({ onUpload, uploading, uploadProgress, uploadStage }) {
  const fileInputRef = useRef(null);
  const [isDragOver, setIsDragOver] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      onUpload(file);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    const file = e.dataTransfer.files?.[0];
    if (file) {
      onUpload(file);
    }
  };

  return (
    <div
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => !uploading && fileInputRef.current?.click()}
      className={`glass-card p-8 rounded-2xl border-2 border-dashed transition-all cursor-pointer text-center relative overflow-hidden ${
        isDragOver
          ? 'border-teal-500 bg-teal-50/80 shadow-md shadow-teal-500/10'
          : 'border-slate-300 hover:border-teal-400 bg-white/80'
      }`}
    >
      <input
        ref={fileInputRef}
        type="file"
        accept="application/pdf"
        onChange={handleFileChange}
        className="hidden"
        disabled={uploading}
      />

      {uploading ? (
        <div className="py-4 space-y-4 max-w-sm mx-auto">
          <div className="w-12 h-12 rounded-2xl bg-teal-50 text-teal-600 flex items-center justify-center mx-auto border border-teal-100">
            <Loader2 className="w-6 h-6 animate-spin" />
          </div>
          <div>
            <p className="text-sm font-semibold text-slate-900">{uploadStage || 'Processing PDF...'}</p>
            <p className="text-xs text-slate-500 mt-1">Ingesting pages, extracting text, generating vector embeddings</p>
          </div>

          {/* Progress bar */}
          <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden border border-slate-300/50">
            <div
              className="bg-gradient-to-r from-teal-500 to-emerald-500 h-full transition-all duration-300 rounded-full"
              style={{ width: `${uploadProgress || 10}%` }}
            />
          </div>
        </div>
      ) : (
        <div className="py-4 space-y-3">
          <div className="w-14 h-14 rounded-2xl bg-teal-50 border border-teal-100 text-teal-600 flex items-center justify-center mx-auto shadow-xs">
            <Upload className="w-6 h-6" />
          </div>
          <div>
            <p className="text-sm font-semibold text-slate-800">
              Drag & Drop Exam Notification PDF here, or <span className="text-teal-600 hover:underline">Browse</span>
            </p>
            <p className="text-xs text-slate-500 mt-1">
              Supports recruitment notices, syllabi, previous year papers (PDF only, up to 50 MB)
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
