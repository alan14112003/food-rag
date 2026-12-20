'use client';

import { useRef, useEffect } from 'react';
import { ChatMessage } from '@/types';
import { ChatMessageItem } from '../ChatMessage';
import { Skeleton } from '@/components/ui/skeleton';

interface ChatBoxProps {
  messages: ChatMessage[];
  isLoading?: boolean;
}

function LoadingIndicator() {
  return (
    <div className="flex justify-start">
      <div className="max-w-[85%] space-y-2">
        <div className="rounded-2xl rounded-bl-sm px-4 py-3 bg-card border border-border">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-xl">🤖</span>
            <span className="font-semibold text-sm text-muted-foreground">AI Assistant</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex gap-1">
              <div className="w-2 h-2 rounded-full bg-orange-500 animate-bounce" style={{ animationDelay: '0ms' }} />
              <div className="w-2 h-2 rounded-full bg-orange-500 animate-bounce" style={{ animationDelay: '150ms' }} />
              <div className="w-2 h-2 rounded-full bg-orange-500 animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
            <span className="text-sm text-muted-foreground">Thinking...</span>
          </div>
        </div>
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center px-4">
      <div className="text-8xl mb-6">👨‍🍳</div>
      <h3 className="text-2xl font-semibold mb-3">Hello! I'm your AI Cooking Assistant</h3>
      <p className="text-muted-foreground max-w-md mb-6">
        Tell me what ingredients you have, and I'll suggest delicious recipes for you!
      </p>
      <div className="flex flex-wrap justify-center gap-2 max-w-lg">
        {['Beef, potatoes', 'Chicken, mushrooms', 'Eggs, vegetables', 'Seafood'].map((suggestion) => (
          <span
            key={suggestion}
            className="px-3 py-1.5 text-sm bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-300 rounded-full"
          >
            {suggestion}
          </span>
        ))}
      </div>
    </div>
  );
}

export function ChatBox({ messages, isLoading }: ChatBoxProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isLoading]);

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="flex-1 overflow-hidden">
        <EmptyState />
      </div>
    );
  }

  return (
    <div 
      ref={scrollRef}
      className="flex-1 overflow-y-auto px-4 py-6 space-y-6 scroll-smooth"
    >
      {messages.map((message) => (
        <ChatMessageItem key={message.id} message={message} />
      ))}
      {isLoading && <LoadingIndicator />}
    </div>
  );
}

export default ChatBox;
