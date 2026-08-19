import axios from 'axios';

// Base API instance targeting Vite proxy (/api)
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 180000, // 180s (3 min) timeout for PDF processing & RAG operations
  headers: {
    'Content-Type': 'application/json',
  },
});

// Centralized error handling helper
const handleApiError = (error) => {
  if (error.response) {
    // Backend returned an error response (4xx, 5xx)
    const status = error.response.status;
    const detail = error.response.data?.detail || error.response.data?.message;

    if (status === 400) {
      throw new Error(detail || 'Bad request. Please check your inputs.');
    } else if (status === 404) {
      throw new Error(detail || 'Requested resource not found.');
    } else if (status === 413) {
      throw new Error('File size too large. Maximum allowed PDF size is 50 MB.');
    } else if (status === 422) {
      throw new Error('Validation error. Please select a valid PDF document.');
    } else if (status === 500) {
      throw new Error(detail || 'Internal server error occurred on ExamRAG backend.');
    }
    throw new Error(detail || `Server returned error (${status}).`);
  } else if (error.request) {
    // Network failure or backend down
    throw new Error('Unable to connect to the ExamRAG backend. Please ensure the backend server is running on http://localhost:8000.');
  } else {
    throw new Error(error.message || 'An unexpected error occurred.');
  }
};

/**
 * ExamRAG API Services
 */
export const healthCheck = async () => {
  try {
    const res = await apiClient.get('/health');
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const getDocuments = async () => {
  try {
    const res = await apiClient.get('/documents');
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const getDocument = async (docId) => {
  try {
    const res = await apiClient.get(`/documents/${docId}`);
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const uploadDocument = async (file, onUploadProgress) => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const res = await apiClient.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onUploadProgress && progressEvent.total) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onUploadProgress(percent);
        }
      },
    });
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const deleteDocument = async (docId) => {
  try {
    const res = await apiClient.delete(`/documents/${docId}`);
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const sendMessage = async (query, conversationId = null) => {
  try {
    const payload = {
      question: query,
      query,
      conversation_id: conversationId,
    };
    const res = await apiClient.post('/chat', payload);
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const getConversationHistory = async (conversationId) => {
  try {
    const res = await apiClient.get(`/chat/${conversationId}`);
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const clearConversationHistory = async (conversationId) => {
  try {
    const res = await apiClient.delete(`/chat/${conversationId}`);
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};

export const runEvaluation = async (dataset = 'multi_doc_eval', topK = 5) => {
  try {
    const payload = {
      dataset,
      top_k: topK,
      include_per_question_results: true,
      include_ablation: true,
    };
    const res = await apiClient.post('/evaluation/run', payload);
    return res.data;
  } catch (err) {
    return handleApiError(err);
  }
};
