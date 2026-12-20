'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { toast } from 'sonner';
import { Plus, MessageSquare, Trash2, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';
import { chatService } from '@/services';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import {
  setSessions,
  removeSession,
  setSessionsLoading,
} from '@/store/slices/chatSlice';
import { ChatSessionListItem } from '@/types';

export function ChatSidebar() {
  const router = useRouter();
  const dispatch = useAppDispatch();
  const queryClient = useQueryClient();
  const { sessions, activeSessionId, sessionsLoading } = useAppSelector((state) => state.chat);
  const { user } = useAppSelector((state) => state.auth);

  // Fetch sessions
  const { data: sessionsData, isLoading } = useQuery({
    queryKey: ['chatSessions'],
    queryFn: chatService.getSessions,
    enabled: !!user,
  });

  // Update Redux when sessions data changes
  useEffect(() => {
    if (sessionsData) {
      dispatch(setSessions(sessionsData));
    }
  }, [sessionsData, dispatch]);

  useEffect(() => {
    dispatch(setSessionsLoading(isLoading));
  }, [isLoading, dispatch]);

  // Delete session mutation
  const deleteMutation = useMutation({
    mutationFn: (sessionId: string) => chatService.deleteSession(sessionId),
    onSuccess: (_, sessionId) => {
      dispatch(removeSession(sessionId));
      queryClient.invalidateQueries({ queryKey: ['chatSessions'] });
      toast.success('Chat deleted');
      // Redirect to /search if deleted session was active
      if (sessionId === activeSessionId) {
        router.push('/chat');
      }
    },
    onError: () => {
      toast.error('Failed to delete chat');
    },
  });

  const handleSelectSession = (session: ChatSessionListItem) => {
    if (session.id === activeSessionId) return;
    router.push(`/chat/${session.id}`);
  };

  const handleDeleteSession = (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation();
    deleteMutation.mutate(sessionId);
  };

  if (!user) {
    return (
      <div className="flex flex-col h-full bg-muted/30 border-r p-4">
        <p className="text-sm text-muted-foreground text-center">
          Please login to save chat history
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full bg-muted/30 border-r">
      {/* Header */}
      <div className="p-3 border-b">
        <Button
          onClick={() => router.push('/chat/new-chat')}
          className="w-full gap-2 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 text-white"
        >
          <Plus className="h-4 w-4" />
          New Chat
        </Button>
      </div>

      {/* Sessions List */}
      <ScrollArea className="flex-1 h-[calc(100vh-16rem)]">
        <div className="p-2 space-y-1">
          {sessionsLoading || isLoading ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : sessions.length === 0 ? (
            <p className="text-sm text-muted-foreground text-center py-8">
              No chat history yet
            </p>
          ) : (
            sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => handleSelectSession(session)}
                className={cn(
                  'group flex items-center gap-2 p-2 rounded-md cursor-pointer transition-colors max-w-64',
                  'hover:bg-accent',
                  activeSessionId === session.id && 'bg-accent'
                )}
              >
                <MessageSquare className="h-4 w-4 shrink-0 text-muted-foreground" />
                <span
                  className="flex-1 text-sm truncate max-w-full min-w-0 overflow-hidden whitespace-nowrap text-ellipsis"
                  title={session.title}
                >
                  {session.title}
                </span>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-6 w-6 opacity-0 group-hover:opacity-100 transition-opacity shrink-0"
                  onClick={(e) => handleDeleteSession(e, session.id)}
                  disabled={deleteMutation.isPending}
                >
                  <Trash2 className="h-3 w-3 text-destructive" />
                </Button>
              </div>
            ))
          )}
        </div>
      </ScrollArea>
    </div>
  );
}

export default ChatSidebar;
