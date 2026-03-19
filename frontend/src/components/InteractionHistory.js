import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { deleteInteraction } from '../store/interactionSlice';
import { setFormData, setEditingId, setActiveTab, showNotification } from '../store/uiSlice';
import './InteractionHistory.css';

const SENTIMENT_COLORS = {
  Positive: 'badge-positive',
  Neutral: 'badge-neutral',
  Negative: 'badge-negative',
};

function InteractionCard({ interaction }) {
  const dispatch = useDispatch();
  const [expanded, setExpanded] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const handleEdit = () => {
    dispatch(setFormData(interaction));
    dispatch(setEditingId(interaction.id));
    dispatch(setActiveTab('log'));
  };

  const handleDelete = async () => {
    if (!window.confirm('Delete this interaction?')) return;
    setDeleting(true);
    await dispatch(deleteInteraction(interaction.id));
    dispatch(showNotification({ message: 'Interaction deleted', type: 'info' }));
  };

  return (
    <div className={`interaction-card card fade-in ${expanded ? 'expanded' : ''}`}>
      <div className="card-header" onClick={() => setExpanded(!expanded)}>
        <div className="card-left">
          <div className="hcp-avatar">{interaction.hcp_name?.[0] || '?'}</div>
          <div>
            <div className="hcp-name">{interaction.hcp_name}</div>
            <div className="card-meta">
              <span className="meta-tag">{interaction.interaction_type}</span>
              <span>{interaction.date} {interaction.time}</span>
            </div>
          </div>
        </div>
        <div className="card-right">
          <span className={`badge ${SENTIMENT_COLORS[interaction.sentiment] || 'badge-neutral'}`}>
            {interaction.sentiment === 'Positive' ? '↑' : interaction.sentiment === 'Negative' ? '↓' : '–'}{' '}
            {interaction.sentiment}
          </span>
          <span className="expand-arrow">{expanded ? '▲' : '▼'}</span>
        </div>
      </div>

      {interaction.topics_discussed && (
        <div className="card-topics">{interaction.topics_discussed}</div>
      )}

      {expanded && (
        <div className="card-details slide-in">
          {interaction.ai_summary && (
            <div className="detail-row">
              <span className="detail-label">AI Summary</span>
              <span className="detail-val summary-val">🤖 {interaction.ai_summary}</span>
            </div>
          )}
          {interaction.materials_shared && (
            <div className="detail-row">
              <span className="detail-label">Materials</span>
              <span className="detail-val">{interaction.materials_shared}</span>
            </div>
          )}
          {interaction.follow_up_action && (
            <div className="detail-row">
              <span className="detail-label">Follow-up</span>
              <span className="detail-val">{interaction.follow_up_action}</span>
            </div>
          )}
          {interaction.follow_up_date && (
            <div className="detail-row">
              <span className="detail-label">Follow-up Date</span>
              <span className="detail-val">{interaction.follow_up_date}</span>
            </div>
          )}
          {interaction.raw_notes && (
            <div className="detail-row">
              <span className="detail-label">Notes</span>
              <span className="detail-val notes-val">{interaction.raw_notes}</span>
            </div>
          )}
          <div className="card-actions">
            <button className="btn btn-secondary btn-sm" onClick={handleEdit}>✏️ Edit</button>
            <button className="btn btn-danger btn-sm" onClick={handleDelete} disabled={deleting}>
              {deleting ? '...' : '🗑️ Delete'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default function InteractionHistory() {
  const { list, loading } = useSelector(s => s.interactions);
  const [search, setSearch] = useState('');
  const [filterType, setFilterType] = useState('All');
  const [filterSentiment, setFilterSentiment] = useState('All');

  const filtered = list.filter(i => {
    const matchSearch = !search ||
      i.hcp_name?.toLowerCase().includes(search.toLowerCase()) ||
      i.topics_discussed?.toLowerCase().includes(search.toLowerCase());
    const matchType = filterType === 'All' || i.interaction_type === filterType;
    const matchSentiment = filterSentiment === 'All' || i.sentiment === filterSentiment;
    return matchSearch && matchType && matchSentiment;
  });

  const types = ['All', ...new Set(list.map(i => i.interaction_type).filter(Boolean))];

  return (
    <div className="history-screen">
      <div className="history-header">
        <div>
          <h2>Interaction History</h2>
          <p className="section-sub">{filtered.length} interactions found</p>
        </div>
      </div>

      {/* Filters */}
      <div className="history-filters card">
        <input
          className="search-input"
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="🔍 Search by HCP name or topic..."
        />
        <select value={filterType} onChange={e => setFilterType(e.target.value)}>
          {types.map(t => <option key={t}>{t}</option>)}
        </select>
        <select value={filterSentiment} onChange={e => setFilterSentiment(e.target.value)}>
          {['All', 'Positive', 'Neutral', 'Negative'].map(s => <option key={s}>{s}</option>)}
        </select>
      </div>

      {loading && <div className="loading-state"><span className="spinner spinner-dark" /></div>}

      {!loading && filtered.length === 0 && (
        <div className="empty-history">
          <div style={{ fontSize: '40px' }}>📋</div>
          <p>No interactions found. Start by logging one!</p>
        </div>
      )}

      <div className="history-list">
        {filtered.map(i => <InteractionCard key={i.id} interaction={i} />)}
      </div>
    </div>
  );
}
