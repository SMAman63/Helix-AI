import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions } from '../store/interactionSlice';
import { setActiveTab, clearNotification } from '../store/uiSlice';
import InteractionForm from '../components/InteractionForm';
import ChatPanel from '../components/ChatPanel';
import InteractionHistory from '../components/InteractionHistory';
import TopNav from '../components/TopNav';
import Notification from '../components/Notification';
import './LogInteractionScreen.css';

export default function LogInteractionScreen() {
  const dispatch = useDispatch();
  const { activeTab } = useSelector(s => s.ui);
  const { notification } = useSelector(s => s.ui);

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <div className="app-shell">
      <TopNav />

      <main className="app-main">
        {/* Tab bar */}
        <div className="tab-bar">
          <button
            className={`tab-btn ${activeTab === 'log' ? 'active' : ''}`}
            onClick={() => dispatch(setActiveTab('log'))}
          >
            <span className="tab-icon">✏️</span> Log Interaction
          </button>
          <button
            className={`tab-btn ${activeTab === 'history' ? 'active' : ''}`}
            onClick={() => dispatch(setActiveTab('history'))}
          >
            <span className="tab-icon">📋</span> Interaction History
          </button>
        </div>

        {activeTab === 'log' && (
          <div className="log-layout fade-in">
            {/* Left: structured form */}
            <section className="form-section card">
              <div className="section-header">
                <h2>Log HCP Interaction</h2>
                <p className="section-sub">Fill the form or use the AI chat to log naturally</p>
              </div>
              <InteractionForm />
            </section>

            {/* Right: AI chat */}
            <section className="chat-section card">
              <div className="section-header">
                <div className="ai-badge">
                  <span>🤖</span>
                  <span>AI Assistant</span>
                </div>
                <p className="section-sub">Log interaction details here via chat</p>
              </div>
              <ChatPanel />
            </section>
          </div>
        )}

        {activeTab === 'history' && (
          <div className="fade-in">
            <InteractionHistory />
          </div>
        )}
      </main>

      {notification && (
        <Notification
          message={notification.message}
          type={notification.type}
          onClose={() => dispatch(clearNotification())}
        />
      )}
    </div>
  );
}
