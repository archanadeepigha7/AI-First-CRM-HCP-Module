import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface FormState {
  hcp_name: string;
  interaction_type: string;
  date: string;
  time: string;
  attendees: string[];
  topics_discussed: string;
  materials_shared: string[];
  samples_distributed: string[];
  sentiment: 'Positive' | 'Neutral' | 'Negative' | '';
  outcomes: string;
  followup_actions: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface HCPDetails {
  id: string | null;
  name: string;
  specialty: string;
  hospital: string;
  email: string | null;
  phone: string | null;
}

export interface CRMState {
  currentForm: FormState;
  aiSuggestedFollowups: string[];
  chatHistory: ChatMessage[];
  activeHcp: HCPDetails | null;
  lastExecutedTool: string | null;
}

const initialFormState: FormState = {
  hcp_name: '',
  interaction_type: '',
  date: '',
  time: '',
  attendees: [],
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: '',
  outcomes: '',
  followup_actions: '',
};

const initialChatHistory: ChatMessage[] = [
  {
    role: 'assistant',
    content: 'Log interaction details here (e.g., "Met Dr. Smith today, discussed efficacy, positive sentiment, shared brochures") or ask for help.',
  },
];

const initialState: CRMState = {
  currentForm: initialFormState,
  aiSuggestedFollowups: [],
  chatHistory: initialChatHistory,
  activeHcp: null,
  lastExecutedTool: null,
};

export const crmSlice = createSlice({
  name: 'crm',
  initialState,
  reducers: {
    updateForm: (state, action: PayloadAction<Partial<FormState>>) => {
      state.currentForm = { ...state.currentForm, ...action.payload };
    },
    setForm: (state, action: PayloadAction<FormState>) => {
      state.currentForm = action.payload;
    },
    clearForm: (state) => {
      state.currentForm = {
        hcp_name: '',
        interaction_type: '',
        date: '',
        time: '',
        attendees: [],
        topics_discussed: '',
        materials_shared: [],
        samples_distributed: [],
        sentiment: '',
        outcomes: '',
        followup_actions: '',
      };
      state.activeHcp = null;
      state.aiSuggestedFollowups = [];
    },
    addChatMessage: (state, action: PayloadAction<ChatMessage>) => {
      state.chatHistory.push(action.payload);
    },
    setChatHistory: (state, action: PayloadAction<ChatMessage[]>) => {
      state.chatHistory = action.payload;
    },
    setSuggestedFollowups: (state, action: PayloadAction<string[]>) => {
      state.aiSuggestedFollowups = action.payload;
    },
    setActiveHcp: (state, action: PayloadAction<HCPDetails | null>) => {
      state.activeHcp = action.payload;
    },
    setLastExecutedTool: (state, action: PayloadAction<string | null>) => {
      state.lastExecutedTool = action.payload;
    },
  },
});

export const {
  updateForm,
  setForm,
  clearForm,
  addChatMessage,
  setChatHistory,
  setSuggestedFollowups,
  setActiveHcp,
  setLastExecutedTool,
} = crmSlice.actions;

export default crmSlice.reducer;
