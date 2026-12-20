'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { RequireAuthMessage } from '@/components/common/RequireAuthMessage';
import { useAppSelector } from '@/store/hooks';

export default function ChatPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: authLoading } = useAppSelector((state) => state.auth);

  const { activeSessionId } = useAppSelector((state) => state.chat);

  // Redirect to active session or new-chat page
  useEffect(() => {
    if (!authLoading && isAuthenticated) {
      if (activeSessionId) {
        router.replace(`/chat/${activeSessionId}`);
      } else {
        router.replace('/chat/new-chat');
      }
    }
  }, [authLoading, isAuthenticated, router, activeSessionId]);

  // Show auth required message if not authenticated
  if (!authLoading && !isAuthenticated) {
    return (
      <RequireAuthMessage
        message="You need to sign in to chat with AI and save your conversation history"
      />
    );
  }

  // Loading or redirecting
  return null;
}

