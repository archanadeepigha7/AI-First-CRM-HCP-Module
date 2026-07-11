import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '../store';
import { 
  addChatMessage, 
  setForm, 
  setChatHistory, 
  setSuggestedFollowups, 
  setActiveHcp,
  setLastExecutedTool
} from '../store/slices/crmSlice';
import { setProcessingStatus, setIsLoading, showAlert } from '../store/slices/uiSlice';
import { Send } from 'lucide-react';
import '../styles/panels.css';

const ChatPanel: React.FC = () => {
  const dispatch = useDispatch();
  
  // Read all required states from Redux
  const messages = useSelector((state: RootState) => state.crm.chatHistory);
  const currentFormState = useSelector((state: RootState) => state.crm.currentForm);
  const activeHcp = useSelector((state: RootState) => state.crm.activeHcp);
  const isLoading = useSelector((state: RootState) => state.ui.isLoading);
  const status = useSelector((state: RootState) => state.ui.processingStatus);

  const [input, setInput] = useState('');
  const messageEndRef = useRef<HTMLDivElement | null>(null);

  // Auto scroll to bottom of chat
  useEffect(() => {
    messageEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, status]);

  // Basic markdown helper parser for assistant responses
  const renderMessageContent = (text: string) => {
    const lines = text.split('\n');
    return lines.map((line, idx) => {
      let content: React.ReactNode = line;

      // Handle bold tags **text**
      const boldRegex = /\*\*(.*?)\*\*/g;
      if (boldRegex.test(line)) {
        const parts = line.split(boldRegex);
        content = parts.map((part, i) => (i % 2 === 1 ? <strong key={i}>{part}</strong> : part));
      }

      // Handle bullet lists
      if (line.trim().startsWith('- ') || line.trim().startsWith('* ')) {
        const listText = line.replace(/^[-*]\s+/, '');
        // Nested bold check inside list
        const parts = listText.split(boldRegex);
        const parsedListText = parts.map((part, i) => (i % 2 === 1 ? <strong key={i}>{part}</strong> : part));
        return <li key={idx} style={{ marginLeft: '16px', listStyleType: 'disc' }}>{parsedListText}</li>;
      }

      return <p key={idx} style={{ minHeight: '1em' }}>{content}</p>;
    });
  };

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');

    // 1. Dispatch User Message immediately
    dispatch(addChatMessage({ role: 'user', content: userMessage }));
    dispatch(setIsLoading(true));
    dispatch(setProcessingStatus('Understanding request...'));

    // 2. Start progress status tracking simulation
    const statusCycle = [
      'Understanding request...',
      'Detecting intent...',
      'Extracting entities...',
      'Selecting tool...',
      'Updating interaction...',
      'Saving to database...',
      'Generating response...'
    ];
    
    let currentStep = 0;
    const statusInterval = setInterval(() => {
      if (currentStep < statusCycle.length - 1) {
        currentStep++;
        dispatch(setProcessingStatus(statusCycle[currentStep]));
      }
    }, 400);

    try {
      // 3. Make real POST API call to FastAPI backend
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage,
          chat_history: messages,
          current_form_state: currentFormState,
          active_hcp: activeHcp,
        }),
      });

      clearInterval(statusInterval);

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();

      // 4. Update Redux states based on API returns
      dispatch(setProcessingStatus('Completed'));
      dispatch(setIsLoading(false));

      if (result.error_state) {
        dispatch(showAlert({ type: 'warning', text: result.error_state }));
      } else {
        dispatch(showAlert({ type: 'success', text: 'AI Agent synchronized form data successfully' }));
      }

      // Populate form fields
      if (result.current_form_state) {
        dispatch(setForm(result.current_form_state));
      }

      // Populate active matched HCP details
      if (result.active_hcp) {
        dispatch(setActiveHcp(result.active_hcp));
      }

      // Populate last executed tool
      if (result.last_executed_tool) {
        dispatch(setLastExecutedTool(result.last_executed_tool));
      }

      // Populate AI recommendations if present
      if (result.structured_extraction && result.structured_extraction.ai_suggested_followups) {
        dispatch(setSuggestedFollowups(result.structured_extraction.ai_suggested_followups));
      }

      // Add final assistant message log
      if (result.chat_history && result.chat_history.length > 0) {
        dispatch(setChatHistory(result.chat_history));
      }

    } catch (err: any) {
      clearInterval(statusInterval);
      dispatch(setIsLoading(false));
      dispatch(setProcessingStatus('Completed'));
      
      const errorMsg = 'Unable to connect to the backend server. Please verify if it is running.';
      dispatch(addChatMessage({ role: 'assistant', content: `[Error]: ${errorMsg}` }));
      dispatch(showAlert({ type: 'error', text: 'Network connection failed' }));
      logger.error(`Frontend integration failed: ${err}`);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <div className="chat-title">AI Assistant</div>
        <div className="chat-subtitle">Log interaction via chat</div>
      </div>

      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div 
            key={idx} 
            className={`message-bubble ${msg.role === 'user' ? 'message-user' : 'message-assistant'}`}
          >
            {renderMessageContent(msg.content)}
          </div>
        ))}
        <div ref={messageEndRef} />
      </div>

      {(isLoading || status !== 'Completed') && (
        <div className="status-tracker-bar">
          <div className="status-spinner"></div>
          <span>{status}</span>
        </div>
      )}

      <form className="chat-input-bar" onSubmit={handleSend}>
        <input 
          type="text"
          className="chat-textarea"
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={isLoading}
        />
        <button 
          type="submit" 
          className="chat-log-btn" 
          disabled={isLoading || !input.trim()}
        >
          <Send size={16} style={{ marginRight: '6px' }} />
          <span>Log</span>
        </button>
      </form>
    </div>
  );
};

// Simple logger fallback mock to satisfy namespaces
const logger = {
  error: (msg: string) => console.error(msg)
};

export default ChatPanel;
