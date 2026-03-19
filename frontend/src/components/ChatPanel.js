import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChatMessage, clearChat } from '../store/chatSlice';
import { setFormData, showNotification } from '../store/uiSlice';
import { fetchInteractions } from '../store/interactionSlice';
import './ChatPanel.css';

const QUICK_ACTIONS = [
  { label: '📋 Log Visit', text: 'Met Dr. Smith today, discussed Product X efficacy, positive sentiment, shared brochure' },
  { label: '🎯 Analyze Sentiment', text: 'Analyze the sentiment of this interaction' },
  { label: '📅 Follow-up Plan', text: 'Suggest a follow-up plan for this interaction' },
  { label: '📝 Summarize', text: 'Summarize my latest interaction notes' },
];

function MessageBubble({ msg }) {
  const isUser = msg.role === 'user';
  const actionMap = {
    log_interaction: '🗂️ Logged',
    edit_interaction: '✏️ Updated',
    analyze_sentiment: '🎯 Sentiment',
    suggest_follow_up: '📅 Follow-up',
    summarize_interaction: '📝 Summary',
  };

  return (
    <div className={`msg-row ${isUser ? 'msg-user' : 'msg-ai'} slide-in`}>
      {!isUser && <div className="msg-avatar ai">🤖</div>}
      <div className={`msg-bubble ${isUser ? 'bubble-user' : 'bubble-ai'}`}>
        {msg.action_taken && actionMap[msg.action_taken] && (
          <span className="action-tag">{actionMap[msg.action_taken]}</span>
        )}
        <p>{msg.content}</p>
        {msg.interaction_data && Object.keys(msg.interaction_data).length > 0 && (
          <DataCard data={msg.interaction_data} action={msg.action_taken} />
        )}
      </div>
      {isUser && <div className="msg-avatar user">👤</div>}
    </div>
  );
}

function DataCard({ data, action }) {
  const fields = Object.entries(data).filter(([k, v]) =>
    v && !['id', 'raw_notes', 'interaction_id'].includes(k) && 
    (typeof v !== 'object' || Array.isArray(v)) &&
    v !== '0.5' // Keep 'Unknown' but skip boring default scores
  );

  if (fields.length === 0) return null;

  return (
    <div className="data-card">
      {fields.map(([key, val]) => (
        <div key={key} className="data-row">
          <span className="data-key">{key.replace(/_/g, ' ')}</span>
          <span className="data-val">
            {Array.isArray(val) ? val.join(', ') : String(val).substring(0, 80)}
          </span>
        </div>
      ))}
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="msg-row msg-ai">
      <div className="msg-avatar ai">🤖</div>
      <div className="msg-bubble bubble-ai typing-bubble">
        <span /><span /><span />
      </div>
    </div>
  );
}

export default function ChatPanel() {
  const dispatch = useDispatch();
  const { messages, loading, suggestions, lastInteractionData, lastAction } = useSelector(s => s.chat);
  const [input, setInput] = useState('');
  const [context, setContext] = useState({});
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Sync form when AI logs or edits an interaction
  useEffect(() => {
    if (lastInteractionData) {
      if (lastAction === 'log_interaction') {
        dispatch(setFormData(lastInteractionData));
        dispatch(fetchInteractions());
      } else if (lastAction === 'edit_interaction' || lastAction === 'analyze_sentiment' || lastAction === 'suggest_follow_up' || lastAction === 'summarize_interaction') {
        dispatch(setFormData(lastInteractionData));
        dispatch(fetchInteractions()); // refresh history to show updates
      }
    }
  }, [lastAction, lastInteractionData, dispatch]);

  const send = async (text) => {
    const msg = text || input.trim();
    if (!msg) return;
    setInput('');
    await dispatch(sendChatMessage({ message: msg, context }));
    inputRef.current?.focus();
  };

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  };

  const isEmpty = messages.length === 0;

  return (
    <div className="chat-panel">
      {/* Messages area */}
      <div className="messages-area">
        {isEmpty && (
          <div className="chat-empty">
            <div className="empty-icon">💬</div>
            <p className="empty-title">AI Assistant Ready</p>
            <p className="empty-sub">Describe your HCP interaction in natural language to auto-fill the form, or use the quick actions below.</p>
            <div className="quick-actions">
              {QUICK_ACTIONS.map(a => (
                <button key={a.label} className="quick-btn" onClick={() => send(a.text)}>
                  {a.label}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <MessageBubble key={i} msg={msg} />
        ))}

        {loading && <TypingIndicator />}

        {suggestions.length > 0 && !loading && (
          <div className="suggestions-row">
            {suggestions.map((s, i) => (
              <button key={i} className="suggestion-chip" onClick={() => send(s)}>
                {s}
              </button>
            ))}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input area */}
      <div className="chat-input-area">
        <textarea
          ref={inputRef}
          className="chat-input"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder='Describe interaction... (e.g., "Met Dr. Chen, discussed Product X efficacy, positive sentiment")'
          rows={2}
          disabled={loading}
        />
        <div className="chat-input-actions">
          <button className="btn btn-secondary btn-sm" onClick={() => dispatch(clearChat())} title="Clear chat">
            🗑️
          </button>
          <button
            className="btn btn-primary"
            onClick={() => send()}
            disabled={loading || !input.trim()}
          >
            {loading ? <span className="spinner" /> : '↑'} Log
          </button>
        </div>
      </div>
    </div>
  );
}
