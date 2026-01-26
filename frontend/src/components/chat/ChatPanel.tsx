import React, { useEffect, useRef } from 'react';
import { useChat } from '@/lib/hooks/useChat';
import { FloatingChatButton } from './FloatingChatButton';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';

interface ChatPanelProps {
  userId: string;
}

export function ChatPanel({ userId }: ChatPanelProps) {
  const {
    messages,
    isLoading,
    isOpen,
    toggleChat,
    sendMessage,
  } = useChat(userId);

  const panelRef = useRef<HTMLDivElement>(null);

  // Close when clicking outside on mobile
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (
        isOpen &&
        window.innerWidth < 640 && // only on mobile
        panelRef.current &&
        !panelRef.current.contains(event.target as Node) &&
        !(event.target as Element).closest('button[aria-label="Close chat"]')
      ) {
        toggleChat();
      }
    }

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isOpen, toggleChat]);

  return (
    <>
      <FloatingChatButton onClick={toggleChat} isOpen={isOpen} />

      <div
        ref={panelRef}
        className={`
          fixed sm:bottom-24 sm:right-6 bottom-0 right-0
          w-full sm:w-[380px] h-[calc(100%-80px)] sm:h-[600px]
          bg-white/90 dark:bg-slate-900/90 backdrop-blur-md
          border border-slate-200 dark:border-slate-700
          shadow-2xl sm:rounded-2xl transition-all duration-300 transform origin-bottom-right z-40
          flex flex-col
          ${isOpen ? 'scale-100 opacity-100 translate-y-0' : 'scale-95 opacity-0 translate-y-10 pointer-events-none'}
        `}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-slate-200 dark:border-slate-700 bg-white/50 dark:bg-slate-900/50 rounded-t-2xl">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></div>
            <h3 className="font-semibold text-slate-800 dark:text-white">AI Assistant</h3>
          </div>
          <button
            onClick={toggleChat}
            className="p-1 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-full transition-colors sm:hidden"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Messages */}
        <MessageList messages={messages} isLoading={isLoading} />

        {/* Input */}
        <MessageInput onSend={sendMessage} isLoading={isLoading} />
      </div>
    </>
  );
}
