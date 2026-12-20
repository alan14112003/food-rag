import axiosInstance from '@/lib/axios';
import { ChatSession, ChatSessionListItem, SendMessageResponse, CreateSessionWithMessageResponse } from '@/types';

export const chatService = {
  /**
   * Get all chat sessions for the current user
   */
  getSessions: async (): Promise<ChatSessionListItem[]> => {
    const response = await axiosInstance.get<ChatSessionListItem[]>('/chat/sessions');
    return response.data;
  },

  /**
   * Create a new chat session
   */
  createSession: async (title?: string): Promise<ChatSessionListItem> => {
    const response = await axiosInstance.post<ChatSessionListItem>('/chat/sessions', {
      title: title || 'New Chat',
    });
    return response.data;
  },

  /**
   * Get a specific chat session with all messages
   */
  getSession: async (sessionId: string): Promise<ChatSession> => {
    const response = await axiosInstance.get<ChatSession>(`/chat/sessions/${sessionId}`);
    return response.data;
  },

  /**
   * Delete a chat session
   */
  deleteSession: async (sessionId: string): Promise<void> => {
    await axiosInstance.delete(`/chat/sessions/${sessionId}`);
  },

  /**
   * Send a message to a chat session and get AI response
   */
  sendMessage: async (sessionId: string, content: string): Promise<SendMessageResponse> => {
    const response = await axiosInstance.post<SendMessageResponse>(
      `/chat/sessions/${sessionId}/messages`,
      { content }
    );
    return response.data;
  },

  /**
   * Create a new session and send the first message in one operation
   */
  createSessionWithMessage: async (content: string): Promise<CreateSessionWithMessageResponse> => {
    const response = await axiosInstance.post<CreateSessionWithMessageResponse>(
      '/chat/sessions/new-message',
      { content }
    );
    return response.data;
  },
};

export default chatService;
