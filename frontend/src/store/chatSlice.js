import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../services/api';

export const sendChatMessage = createAsyncThunk(
  'chat/send',
  async ({ message, context }) => {
    const res = await api.post('/chat/', { message, context });
    return { userMessage: message, ...res.data };
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [],
    loading: false,
    lastInteractionData: null,
    lastAction: null,
    suggestions: [],
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload, timestamp: Date.now() });
    },
    clearChat: (state) => {
      state.messages = [];
      state.lastInteractionData = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state, action) => {
        state.loading = true;
        state.messages.push({
          role: 'user',
          content: action.meta.arg.message,
          timestamp: Date.now()
        });
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.messages.push({
          role: 'assistant',
          content: action.payload.reply,
          timestamp: Date.now(),
          action_taken: action.payload.action_taken,
          interaction_data: action.payload.interaction_data,
        });
        state.lastInteractionData = action.payload.interaction_data;
        state.lastAction = action.payload.action_taken;
        state.suggestions = action.payload.suggestions || [];
      })
      .addCase(sendChatMessage.rejected, (state) => {
        state.loading = false;
        state.messages.push({
          role: 'assistant',
          content: '⚠️ Unable to reach AI assistant. Please check your connection.',
          timestamp: Date.now(),
        });
      });
  }
});

export const { addUserMessage, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
