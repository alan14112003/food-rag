'use client';

import { ChatSidebar } from '@/features/search/ChatSidebar';
import { ChatSection } from '@/features/search/ChatSection';
import { RequireAuthMessage } from '@/components/common/RequireAuthMessage';
import { useAppSelector, useAppDispatch } from '@/store/hooks';
import { setActiveSession } from '@/store/slices/chatSlice';
import { useEffect } from 'react';

export default function NewChatPage() {
  const { isAuthenticated, isLoading: authLoading } = useAppSelector((state) => state.auth);
  const dispatch = useAppDispatch();

  // Clear active session when entering new chat
  useEffect(() => {
    dispatch(setActiveSession(null));
  }, [dispatch]);

  // Show auth required message if not authenticated
  if (!authLoading && !isAuthenticated) {
    return (
      <RequireAuthMessage
        message="You need to sign in to chat with AI and save your conversation history"
      />
    );
  }

  return (
    <div className="flex h-[calc(100vh-4rem)] overflow-hidden">
      {/* Sidebar */}
      <aside className="w-64 shrink-0 hidden md:block">
        <ChatSidebar />
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col">
        {/* Header */}
        <header className="text-center py-4 border-b bg-background/80 backdrop-blur-sm shrink-0">
          <h1 className="text-xl font-bold">
            <span className="bg-gradient-to-r from-orange-500 to-red-500 bg-clip-text text-transparent">
              AI Cooking Assistant
            </span>
          </h1>
          <p className="text-xs text-muted-foreground">
            Chat with AI to find recipes that match your ingredients
          </p>
        </header>

        {/* Chat Content - New Chat Mode (no sessionId) */}
        <div className="flex-1 overflow-hidden">
          <ChatSection />
        </div>
      </main>
    </div>
  );
}
