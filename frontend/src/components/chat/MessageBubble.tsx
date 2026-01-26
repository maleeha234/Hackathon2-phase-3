'use client';

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { ChatMessage } from '@/types';

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`
          max-w-[85%] py-3 px-4 shadow-sm text-sm
          ${isUser
            ? 'bg-indigo-600 text-white rounded-2xl rounded-tr-none'
            : 'bg-white dark:bg-slate-800 border border-slate-100 dark:border-slate-700 text-slate-800 dark:text-slate-200 rounded-2xl rounded-tl-none'
          }
        `}
      >
        <div className="prose prose-sm dark:prose-invert max-w-none break-words">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
        </div>

        {message.toolCalls && message.toolCalls.length > 0 && (
          <div className="mt-2 text-xs border-t border-slate-200 dark:border-slate-700 pt-2 opacity-70">
            <div className="flex flex-col space-y-1">
              {message.toolCalls.map((tool, idx) => (
                <div key={idx} className="flex items-center space-x-1">
                  <span className="font-mono bg-slate-200 dark:bg-slate-700 px-1 py-0.5 rounded text-[10px]">
                    {tool.name}
                  </span>
                  <span>called</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
