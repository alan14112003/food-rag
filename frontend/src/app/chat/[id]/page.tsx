'use client';

import { useEffect } from 'react';
import { useParams } from 'next/navigation';
import { ChatSidebar } from '@/features/search/ChatSidebar';
import { ChatSection } from '@/features/search/ChatSection';
import { useAppSelector, useAppDispatch } from '@/store/hooks';
import { setActiveSession } from '@/store/slices/chatSlice';

export default function ChatSessionPage() {
  const params = useParams();
  const dispatch = useAppDispatch();
  const sessionId = params.id as string;
  const { activeSessionId } = useAppSelector((state) => state.chat);

  // Set active session from URL param
  useEffect(() => {
    if (sessionId && sessionId !== activeSessionId) {
      dispatch(setActiveSession(sessionId));
    }
  }, [sessionId, dispatch, activeSessionId]);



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

        {/* Chat Content */}
        <div className="flex-1 overflow-hidden">
          <ChatSection sessionId={sessionId} />
        </div>
      </main>
    </div>
  );
}
