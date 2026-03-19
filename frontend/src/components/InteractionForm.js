import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { createInteraction, updateInteraction, fetchInteractions } from '../store/interactionSlice';
import { updateFormField, resetForm, showNotification } from '../store/uiSlice';
import './InteractionForm.css';

const INTERACTION_TYPES = ['Meeting', 'Call', 'Email', 'Conference', 'Demo', 'Lunch', 'Webinar'];
const SENTIMENTS = ['Positive', 'Neutral', 'Negative'];
const MATERIALS = ['Brochure', 'Clinical Study', 'Sample', 'Detail Aid', 'Leave Behind', 'Digital Content'];

export default function InteractionForm() {
  const dispatch = useDispatch();
  const { formData, editingId } = useSelector(s => s.ui);
  const { loading } = useSelector(s => s.interactions);
  const [materialInput, setMaterialInput] = useState('');
  const [saving, setSaving] = useState(false);

  const handleChange = (field, val) => {
    dispatch(updateFormField({ field, value: val }));
  };

  const addMaterial = (mat) => {
    const current = formData.materials_shared ? formData.materials_shared.split(',').filter(Boolean) : [];
    if (!current.includes(mat)) {
      handleChange('materials_shared', [...current, mat].join(', '));
    }
    setMaterialInput('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.hcp_name.trim()) {
      dispatch(showNotification({ message: 'HCP Name is required', type: 'error' }));
      return;
    }
    setSaving(true);
    try {
      if (editingId) {
        await dispatch(updateInteraction({ id: editingId, data: formData })).unwrap();
        dispatch(showNotification({ message: '✏️ Interaction updated successfully', type: 'success' }));
      } else {
        await dispatch(createInteraction(formData)).unwrap();
        dispatch(showNotification({ message: '✅ Interaction logged successfully', type: 'success' }));
      }
      dispatch(resetForm());
      dispatch(fetchInteractions());
    } catch (err) {
      dispatch(showNotification({ message: 'Error saving interaction', type: 'error' }));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form className="interaction-form" onSubmit={handleSubmit}>
      {/* Interaction Details */}
      <div className="form-section-title">Interaction Details</div>

      <div className="form-row-2">
        <div className="form-group">
          <label>HCP Name *</label>
          <input
            value={formData.hcp_name}
            onChange={e => handleChange('hcp_name', e.target.value)}
            placeholder="Dr. Smith"
            required
          />
        </div>
        <div className="form-group">
          <label>Interaction Type</label>
          <select value={formData.interaction_type} onChange={e => handleChange('interaction_type', e.target.value)}>
            {INTERACTION_TYPES.map(t => <option key={t}>{t}</option>)}
          </select>
        </div>
      </div>

      <div className="form-row-2">
        <div className="form-group">
          <label>Date</label>
          <input type="date" value={formData.date} onChange={e => handleChange('date', e.target.value)} />
        </div>
        <div className="form-group">
          <label>Time</label>
          <input type="time" value={formData.time} onChange={e => handleChange('time', e.target.value)} />
        </div>
      </div>

      <div className="form-group">
        <label>Attendees</label>
        <input
          value={formData.attendees}
          onChange={e => handleChange('attendees', e.target.value)}
          placeholder="Enter names or search..."
        />
      </div>

      <div className="form-group">
        <label>Topics Discussed</label>
        <textarea
          value={formData.topics_discussed}
          onChange={e => handleChange('topics_discussed', e.target.value)}
          placeholder="Product X efficacy, safety profile, patient outcomes..."
          rows={3}
        />
      </div>

      {/* Materials */}
      <div className="form-section-title" style={{ marginTop: '16px' }}>Materials Shared / Samples</div>

      <div className="form-group">
        <label>Materials Shared</label>
        <div className="material-quick-btns">
          {MATERIALS.map(m => (
            <button key={m} type="button" className="btn btn-secondary btn-sm" onClick={() => addMaterial(m)}>
              + {m}
            </button>
          ))}
        </div>
        <input
          value={formData.materials_shared}
          onChange={e => handleChange('materials_shared', e.target.value)}
          placeholder="Brochures, clinical studies..."
          style={{ marginTop: '8px' }}
        />
      </div>

      <div className="form-group">
        <label>Samples Distributed</label>
        <input
          value={formData.samples_distributed}
          onChange={e => handleChange('samples_distributed', e.target.value)}
          placeholder="Product X (2 units)..."
        />
      </div>

      {/* Sentiment & Follow-up */}
      <div className="form-section-title" style={{ marginTop: '16px' }}>Outcome & Follow-up</div>

      <div className="form-row-2">
        <div className="form-group">
          <label>Sentiment</label>
          <div className="sentiment-selector">
            {SENTIMENTS.map(s => (
              <button
                key={s}
                type="button"
                className={`sentiment-btn ${formData.sentiment === s ? 'active-' + s.toLowerCase() : ''}`}
                onClick={() => handleChange('sentiment', s)}
              >
                {s === 'Positive' ? '😊' : s === 'Negative' ? '😟' : '😐'} {s}
              </button>
            ))}
          </div>
        </div>
        <div className="form-group">
          <label>Follow-up Date</label>
          <input type="date" value={formData.follow_up_date} onChange={e => handleChange('follow_up_date', e.target.value)} />
        </div>
      </div>

      <div className="form-group">
        <label>Follow-up Action</label>
        <input
          value={formData.follow_up_action}
          onChange={e => handleChange('follow_up_action', e.target.value)}
          placeholder="Schedule next meeting, send clinical data..."
        />
      </div>

      <div className="form-group">
        <label>Notes / Next Steps</label>
        <textarea
          value={formData.raw_notes}
          onChange={e => handleChange('raw_notes', e.target.value)}
          placeholder="Additional notes..."
          rows={2}
        />
      </div>

      {/* Actions */}
      <div className="form-actions">
        <button type="button" className="btn btn-secondary" onClick={() => dispatch(resetForm())}>
          Clear
        </button>
        <button type="submit" className="btn btn-primary" disabled={saving}>
          {saving ? <><span className="spinner" /> Saving...</> : (editingId ? '✏️ Update Interaction' : '💾 Log Interaction')}
        </button>
      </div>
    </form>
  );
}
