'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { ChatBox } from './components/ChatBox';
import { ChatInput } from './components/ChatInput';
import { chatService } from '@/services';
import { useAppDispatch } from '@/store/hooks';
import { updateSessionTitle, addSession, setActiveSession } from '@/store/slices/chatSlice';
import { ChatMessage, ChatSession } from '@/types';

interface ChatSectionProps {
  sessionId?: string;
}

export function ChatSection({ sessionId }: ChatSectionProps) {
  const router = useRouter();
  const dispatch = useAppDispatch();
  const queryClient = useQueryClient();
  const [isSending, setIsSending] = useState(false);
  const [localMessages, setLocalMessages] = useState<ChatMessage[]>([]);

  const isNewChat = !sessionId;

  // Fetch session messages from React Query cache (only if sessionId exists)
  const { data: session, isLoading: sessionLoading, isError } = useQuery({
    queryKey: ['chatSession', sessionId],
    queryFn: () => chatService.getSession(sessionId!),
    enabled: !!sessionId,
    retry: false, // Don't retry on 404
  });

  // Get messages from query data or local state for new chat
  const messages = isNewChat ? localMessages : (session?.messages || []);

  // Redirect to /chat if session not found
  useEffect(() => {
    if (isError) {
      toast.error('Chat session not found');
      router.replace('/chat/new-chat');
    }
  }, [isError, router]);

  // Reset local messages when navigating to new chat
  useEffect(() => {
    if (isNewChat) {
      setLocalMessages([]);
    }
  }, [isNewChat]);

  // Send message mutation (for existing sessions)
  const sendMutation = useMutation({
    mutationFn: (content: string) => chatService.sendMessage(sessionId!, content),
  });

  // Create session with message mutation (for new chats)
  const createSessionWithMessageMutation = useMutation({
    mutationFn: (content: string) => chatService.createSessionWithMessage(content),
  });

  const handleSendMessage = async (content: string) => {
    if (isNewChat) {
      // New chat mode: create session with first message
      await handleNewChatMessage(content);
    } else {
      // Existing session: send message to session
      await handleExistingChatMessage(content);
    }
  };

  const handleNewChatMessage = async (content: string) => {
    // Optimistic update: show user message immediately
    const tempUserMessage: ChatMessage = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    };
    
    setLocalMessages([tempUserMessage]);
    setIsSending(true);
    
    try {
      const response = await createSessionWithMessageMutation.mutateAsync(content);
      
      // Add new session to Redux
      dispatch(addSession(response.session));
      dispatch(setActiveSession(response.session.id));
      
      // Set query cache with the new session data
      queryClient.setQueryData<ChatSession>(['chatSession', response.session.id], {
        id: response.session.id,
        user_id: '',
        title: response.session.title,
        messages: [response.user_message, response.assistant_message],
        created_at: response.session.created_at,
        updated_at: response.session.updated_at,
      });
      
      // Invalidate sessions list to refresh sidebar
      queryClient.invalidateQueries({ queryKey: ['chatSessions'] });
      
      // Navigate to the new session
      router.replace(`/chat/${response.session.id}`);
    } catch (error) {
      // Remove temp message on error
      setLocalMessages([]);
      toast.error('An error occurred. Please try again.');
      console.error('Create session with message error:', error);
    } finally {
      setIsSending(false);
    }
  };

  const handleExistingChatMessage = async (content: string) => {
    // Optimistic update: show user message immediately in cache
    const tempUserMessage: ChatMessage = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    };
    
    // Add temp message to cache optimistically
    queryClient.setQueryData<ChatSession>(['chatSession', sessionId], (old) => {
      if (!old) return old;
      return {
        ...old,
        messages: [...old.messages, tempUserMessage],
      };
    });
    
    setIsSending(true);
    
    try {
      const response = await sendMutation.mutateAsync(content);
      
      // Update cache with real messages (replace temp with real user message + assistant response)
      queryClient.setQueryData<ChatSession>(['chatSession', sessionId], (old) => {
        if (!old) return old;
        return {
          ...old,
          messages: [
            ...old.messages.filter((m) => m.id !== tempUserMessage.id),
            response.user_message,
            response.assistant_message,
          ],
        };
      });
      
      // Update session title if it was the first message
      if (messages.length === 0 && response.user_message.content) {
        const title = response.user_message.content.slice(0, 50) + 
          (response.user_message.content.length > 50 ? '...' : '');
        dispatch(updateSessionTitle({ id: sessionId!, title }));
      }
      
      // Invalidate sessions list to refresh sidebar titles
      queryClient.invalidateQueries({ queryKey: ['chatSessions'] });
    } catch (error) {
      // Remove temp message on error
      queryClient.setQueryData<ChatSession>(['chatSession', sessionId], (old) => {
        if (!old) return old;
        return {
          ...old,
          messages: old.messages.filter((m) => m.id !== tempUserMessage.id),
        };
      });
      toast.error('An error occurred. Please try again.');
      console.error('Send message error:', error);
    } finally {
      setIsSending(false);
    }
  };

  const displayLoading = sessionLoading || isSending || sendMutation.isPending || createSessionWithMessageMutation.isPending;

  return (
    <div className="flex flex-col h-full bg-gradient-to-b from-background to-muted/20 overflow-hidden">
      <ChatBox messages={messages} isLoading={displayLoading} />
      <ChatInput onSendMessage={handleSendMessage} isLoading={sendMutation.isPending || createSessionWithMessageMutation.isPending} />
    </div>
  );
}

export default ChatSection;
