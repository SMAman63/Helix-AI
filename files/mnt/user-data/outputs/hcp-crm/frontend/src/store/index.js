import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from './interactionSlice';
import chatReducer from './chatSlice';
import uiReducer from './uiSlice';

export const store = configureStore({
  reducer: {
    interactions: interactionReducer,
    chat: chatReducer,
    ui: uiReducer,
  },
});

export default store;
