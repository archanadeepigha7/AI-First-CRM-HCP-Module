import { configureStore } from '@reduxjs/toolkit';
import crmReducer from './slices/crmSlice';
import uiReducer from './slices/uiSlice';

export const store = configureStore({
  reducer: {
    crm: crmReducer,
    ui: uiReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
