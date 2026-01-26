import { useState, useCallback, useEffect } from 'react';
import { chatApi } from '../api';
import { ChatMessage, ChatResponse } from '@/types';

// Storage key for persisting conversation ID
const CONVERSATION_ID_KEY = 'chat_conversation_id';

export function useChat(userId: string) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<number | undefined>(undefined);
  const [isOpen, setIsOpen] = useState(false);

  // Load conversation ID from local storage on mount
  useEffect(() => {
    const storedId = localStorage.getItem(CONVERSATION_ID_KEY);
    if (storedId) {
      setConversationId(parseInt(storedId, 10));
    }
  }, []);

  // Save conversation ID to local storage when it changes
  useEffect(() => {
    if (conversationId) {
      localStorage.setItem(CONVERSATION_ID_KEY, conversationId.toString());
    }
  }, [conversationId]);

  const toggleChat = useCallback(() => {
    setIsOpen((prev) => !prev);
  }, []);

  const sendMessage = useCallback(async (content: string) => {
    if (!content.trim() || !userId) return;

    // Add user message immediately
    const userMessage: ChatMessage = {
      role: 'user',
      content,
      createdAt: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      const response = await chatApi.sendMessage(userId, {
        message: content,
        conversation_id: conversationId,
      });

      // Update conversation ID if it's new
      if (response.conversation_id && response.conversation_id !== conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant message
      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.response,
        createdAt: new Date(),
        toolCalls: response.tool_calls,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      setError(err.message || 'Failed to send message');
      // Optionally remove the user message or show error state on it
    } finally {
      setIsLoading(false);
    }
  }, [userId, conversationId]);

  const clearHistory = useCallback(() => {
    setMessages([]);
    setConversationId(undefined);
    localStorage.removeItem(CONVERSATION_ID_KEY);
  }, []);

  return {
    messages,
    isLoading,
    error,
    isOpen,
    toggleChat,
    sendMessage,
    clearHistory,
    hasHistory: messages.length > 0
  };
}
