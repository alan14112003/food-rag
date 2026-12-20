'use client';

import { ChatMessage } from '@/types';
import { MarkdownWithRecipes } from '../MarkdownWithRecipes';
import { cn } from '@/lib/utils';

interface ChatMessageItemProps {
  message: ChatMessage;
}

export function ChatMessageItem({ message }: ChatMessageItemProps) {
  const isUser = message.role === 'user';

  // Format timestamp
  const formatTime = (dateStr: string) => {
    try {
      return new Date(dateStr).toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return '';
    }
  };

  return (
    <div className={cn('flex w-full', isUser ? 'justify-end' : 'justify-start')}>
      <div className={cn('max-w-[85%] space-y-3', isUser ? 'items-end' : 'items-start')}>
        {/* Message bubble */}
        <div
          className={cn(
            'rounded-2xl px-4 py-3 shadow-sm',
            isUser
              ? 'bg-gradient-to-r from-orange-500 to-red-500 text-white rounded-br-sm'
              : 'bg-card border border-border rounded-bl-sm'
          )}
        >
          {!isUser && (
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xl">🤖</span>
              <span className="font-semibold text-sm text-muted-foreground">AI Assistant</span>
            </div>
          )}
          {isUser ? (
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
          ) : (
            <MarkdownWithRecipes content={message.content} recipes={message.recipes} />
          )}
        </div>

        {/* Timestamp */}
        <p
          className={cn(
            'text-xs text-muted-foreground px-1',
            isUser ? 'text-right' : 'text-left'
          )}
        >
          {formatTime(message.created_at)}
        </p>
      </div>
    </div>
  );
}

export default ChatMessageItem;

