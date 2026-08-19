import { useState, useCallback } from 'react';
import { sendMessage, clearConversationHistory } from '../services/api';

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(() => `conv_${Date.now()}`);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const sendQuery = useCallback(async (queryText) => {
    if (!queryText || !queryText.trim()) return;

    const userMessage = {
      id: `msg_user_${Date.now()}`,
      sender: 'user',
      text: queryText.trim(),
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);
    setError(null);

    try {
      const response = await sendMessage(queryText, conversationId);

      const assistantMessage = {
        id: `msg_ast_${Date.now()}`,
        sender: 'assistant',
        text: response.answer,
        sources: response.sources || [],
        grounded: response.grounded !== false,
        latency_ms: response.latency_ms || 0,
        retrieval_debug: response.retrieval_debug || [],
        timestamp: new Date().toISOString(),
      };

      if (response.conversation_id && response.conversation_id !== conversationId) {
        setConversationId(response.conversation_id);
      }

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      setError(err.message);
      // Add error message in chat window for visibility
      const errorMessage = {
        id: `msg_err_${Date.now()}`,
        sender: 'system',
        text: `Error: ${err.message}`,
        isError: true,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  }, [conversationId]);

  const newConversation = useCallback(() => {
    setMessages([]);
    setConversationId(`conv_${Date.now()}`);
    setError(null);
  }, []);

  const clearCurrentConversation = useCallback(async () => {
    if (conversationId) {
      try {
        await clearConversationHistory(conversationId);
      } catch (e) {
        // Silent catch for clearing
      }
    }
    newConversation();
  }, [conversationId, newConversation]);

  return {
    messages,
    conversationId,
    loading,
    error,
    sendQuery,
    newConversation,
    clearCurrentConversation,
    setError,
  };
}
