import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface AlertState {
  type: 'success' | 'error' | 'warning' | null;
  text: string;
}

export interface UIState {
  processingStatus: string; // e.g. "Completed", "Understanding request..."
  isLoading: boolean;
  alert: AlertState;
}

const initialState: UIState = {
  processingStatus: 'Completed',
  isLoading: false,
  alert: {
    type: null,
    text: '',
  },
};

export const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setProcessingStatus: (state, action: PayloadAction<string>) => {
      state.processingStatus = action.payload;
    },
    setIsLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    showAlert: (state, action: PayloadAction<{ type: 'success' | 'error' | 'warning'; text: string }>) => {
      state.alert = action.payload;
    },
    hideAlert: (state) => {
      state.alert = { type: null, text: '' };
    },
  },
});

export const {
  setProcessingStatus,
  setIsLoading,
  showAlert,
  hideAlert,
} = uiSlice.actions;

export default uiSlice.reducer;
