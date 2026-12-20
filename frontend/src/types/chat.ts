// Types for Chat data
import { Recipe } from './recipe';

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  recipes?: Recipe[];
  created_at: string;
}

export interface ChatSession {
  id: string;
  user_id: string;
  title: string;
  messages: ChatMessage[];
  created_at: string;
  updated_at: string;
}

export interface ChatSessionListItem {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface SendMessageResponse {
  user_message: ChatMessage;
  assistant_message: ChatMessage;
}

export interface CreateSessionWithMessageResponse {
  session: ChatSessionListItem;
  user_message: ChatMessage;
  assistant_message: ChatMessage;
}

