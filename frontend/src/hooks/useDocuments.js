import { useState, useEffect, useCallback } from 'react';
import { getDocuments, uploadDocument, deleteDocument } from '../services/api';

export function useDocuments() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadStage, setUploadStage] = useState(''); // 'Uploading...', 'Processing...', 'Indexed'
  const [error, setError] = useState(null);

  const fetchDocuments = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getDocuments();
      setDocuments(data?.documents || (Array.isArray(data) ? data : []));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const handleUpload = async (file) => {
    if (!file || !file.name.toLowerCase().endsWith('.pdf')) {
      setError('Invalid file format. Please upload a PDF document.');
      return null;
    }

    setUploading(true);
    setUploadProgress(0);
    setUploadStage('Uploading...');
    setError(null);

    try {
      // Stage 1: Uploading
      const result = await uploadDocument(file, (percent) => {
        setUploadProgress(percent);
        if (percent === 100) {
          setUploadStage('Processing document & generating embeddings...');
        }
      });

      setUploadStage('Indexed successfully!');
      // Refresh documents list
      await fetchDocuments();
      return result;
    } catch (err) {
      setError(err.message);
      setUploadStage('Failed');
      return null;
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (docId) => {
    setError(null);
    try {
      await deleteDocument(docId);
      setDocuments((prev) => prev.filter((d) => (d.document_id || d.id) !== docId));
    } catch (err) {
      setError(err.message);
    }
  };

  return {
    documents,
    loading,
    uploading,
    uploadProgress,
    uploadStage,
    error,
    fetchDocuments,
    handleUpload,
    handleDelete,
    setError,
  };
}
