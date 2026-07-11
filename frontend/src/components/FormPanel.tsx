import React from 'react';
import { useSelector } from 'react-redux';
import { RootState } from '../store';
import { Lock, FileText, Sparkles, UserCheck } from 'lucide-react';
import '../styles/panels.css';

const FormPanel: React.FC = () => {
  const form = useSelector((state: RootState) => state.crm.currentForm);
  const activeHcp = useSelector((state: RootState) => state.crm.activeHcp);
  const suggestions = useSelector((state: RootState) => state.crm.aiSuggestedFollowups);

  return (
    <div className="left-panel">
      <div className="form-title">
        <span>Log HCP Interaction Form</span>
        <div className="form-lock-badge">
          <Lock size={12} />
          <span>AI Controlled</span>
        </div>
      </div>

      {activeHcp && activeHcp.id && (
        <div style={{
          backgroundColor: '#f0fdf4',
          border: '1px solid #bbf7d0',
          borderRadius: '4px',
          padding: '12px',
          marginBottom: '16px',
          fontSize: '13px',
          color: '#166534',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <UserCheck size={16} />
          <span>
            Matched HCP Directory Profile: <strong>{activeHcp.name}</strong> ({activeHcp.specialty}) at {activeHcp.hospital}.
          </span>
        </div>
      )}

      <div className="form-card">
        <div className="form-card-title">Interaction Details</div>
        
        <div className="form-grid">
          <div className="form-group-full">
            <label className="form-label">HCP Name</label>
            <input 
              type="text" 
              className="form-control" 
              value={form.hcp_name} 
              readOnly 
              disabled 
            />
          </div>

          <div>
            <label className="form-label">Interaction Type</label>
            <select className="form-control" value={form.interaction_type} disabled>
              <option value="Meeting">Meeting</option>
              <option value="Call">Call</option>
              <option value="Email">Email</option>
              <option value="Webinar">Webinar</option>
              <option value="">Select type...</option>
            </select>
          </div>

          <div>
            <label className="form-label">Date</label>
            <input 
              type="date" 
              className="form-control" 
              value={form.date} 
              readOnly 
              disabled 
            />
          </div>

          <div>
            <label className="form-label">Time</label>
            <input 
              type="time" 
              className="form-control" 
              value={form.time} 
              readOnly 
              disabled 
            />
          </div>

          <div>
            <label className="form-label">Attendees</label>
            <div className="chip-container">
              {form.attendees && form.attendees.length > 0 ? (
                form.attendees.map((attendee, idx) => (
                  <span className="chip" key={idx}>{attendee}</span>
                ))
              ) : (
                <span className="empty-list-placeholder">No attendees added</span>
              )}
            </div>
          </div>

          <div className="form-group-full">
            <label className="form-label">Topics Discussed</label>
            <textarea 
              className="form-control" 
              value={form.topics_discussed} 
              readOnly 
              disabled 
            />
          </div>

          <div className="form-group-full">
            <div className="voice-note-helper">
              <Sparkles size={14} style={{ color: '#3b82f6' }} />
              <span>Summarize from Voice Note (Requires Consent)</span>
            </div>
          </div>
        </div>
      </div>

      <div className="form-card">
        <div className="form-card-title">Shared Assets & Distributions</div>
        
        <div className="form-grid">
          <div>
            <div className="flex-header-group">
              <label className="form-label">Materials Shared</label>
              <button className="visual-search-btn" disabled>Search/Add</button>
            </div>
            <div className="chip-container">
              {form.materials_shared && form.materials_shared.length > 0 ? (
                form.materials_shared.map((item, idx) => (
                  <span className="chip" key={idx}>{item}</span>
                ))
              ) : (
                <span className="empty-list-placeholder">No materials added</span>
              )}
            </div>
          </div>

          <div>
            <div className="flex-header-group">
              <label className="form-label">Samples Distributed</label>
              <button className="visual-search-btn" disabled>Add Sample</button>
            </div>
            <div className="chip-container">
              {form.samples_distributed && form.samples_distributed.length > 0 ? (
                form.samples_distributed.map((item, idx) => (
                  <span className="chip" key={idx}>{item}</span>
                ))
              ) : (
                <span className="empty-list-placeholder">No samples added</span>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="form-card">
        <div className="form-card-title">Observation & Outcomes</div>

        <div className="form-grid">
          <div className="form-group-full">
            <label className="form-label">Observed/Inferred HCP Sentiment</label>
            <div className="sentiment-group">
              <label className={`sentiment-option sentiment-Positive`}>
                <input 
                  type="radio" 
                  name="sentiment" 
                  checked={form.sentiment === 'Positive'} 
                  disabled 
                  readOnly
                />
                Positive
              </label>
              <label className={`sentiment-option sentiment-Neutral`}>
                <input 
                  type="radio" 
                  name="sentiment" 
                  checked={form.sentiment === 'Neutral'} 
                  disabled 
                  readOnly
                />
                Neutral
              </label>
              <label className={`sentiment-option sentiment-Negative`}>
                <input 
                  type="radio" 
                  name="sentiment" 
                  checked={form.sentiment === 'Negative'} 
                  disabled 
                  readOnly
                />
                Negative
              </label>
            </div>
          </div>

          <div className="form-group-full">
            <label className="form-label">Outcomes</label>
            <textarea 
              className="form-control" 
              value={form.outcomes} 
              readOnly 
              disabled 
            />
          </div>

          <div className="form-group-full">
            <label className="form-label">Follow-up Actions</label>
            <textarea 
              className="form-control" 
              value={form.followup_actions} 
              readOnly 
              disabled 
            />
          </div>
        </div>
      </div>

      {suggestions && suggestions.length > 0 && (
        <div className="suggestions-box">
          <div className="suggestions-title">
            <FileText size={16} />
            <span>AI Suggested Follow-ups</span>
          </div>
          <ul className="suggestions-list">
            {suggestions.map((suggestion, idx) => (
              <li className="suggestion-item" key={idx}>{suggestion}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default FormPanel;
