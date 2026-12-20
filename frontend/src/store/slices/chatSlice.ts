import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { ChatSessionListItem } from '@/types';

interface ChatState {
  sessions: ChatSessionListItem[];
  activeSessionId: string | null;
  sessionsLoading: boolean;
}

const initialState: ChatState = {
  sessions: [],
  activeSessionId: null,
  sessionsLoading: false,
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    setSessions: (state, action: PayloadAction<ChatSessionListItem[]>) => {
      state.sessions = action.payload;
    },
    addSession: (state, action: PayloadAction<ChatSessionListItem>) => {
      state.sessions.unshift(action.payload);
    },
    removeSession: (state, action: PayloadAction<string>) => {
      state.sessions = state.sessions.filter(s => s.id !== action.payload);
      if (state.activeSessionId === action.payload) {
        state.activeSessionId = null;
      }
    },
    updateSessionTitle: (state, action: PayloadAction<{ id: string; title: string }>) => {
      const session = state.sessions.find(s => s.id === action.payload.id);
      if (session) {
        session.title = action.payload.title;
      }
    },
    setActiveSession: (state, action: PayloadAction<string | null>) => {
      state.activeSessionId = action.payload;
    },
    setSessionsLoading: (state, action: PayloadAction<boolean>) => {
      state.sessionsLoading = action.payload;
    },
    clearChat: (state) => {
      state.activeSessionId = null;
    },
  },
});

export const {
  setSessions,
  addSession,
  removeSession,
  updateSessionTitle,
  setActiveSession,
  setSessionsLoading,
  clearChat,
} = chatSlice.actions;

export default chatSlice.reducer;

