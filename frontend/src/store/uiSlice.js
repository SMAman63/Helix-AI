import { createSlice } from '@reduxjs/toolkit';

const uiSlice = createSlice({
  name: 'ui',
  initialState: {
    activeTab: 'log',  // 'log' | 'history' | 'dashboard'
    formData: {
      hcp_name: '',
      interaction_type: 'Meeting',
      date: new Date().toISOString().split('T')[0],
      time: new Date().toTimeString().slice(0, 5),
      attendees: '',
      topics_discussed: '',
      materials_shared: '',
      samples_distributed: '',
      sentiment: 'Neutral',
      follow_up_action: '',
      follow_up_date: '',
      next_steps: '',
      raw_notes: '',
    },
    editingId: null,
    notification: null,
  },
  reducers: {
    setActiveTab: (state, action) => { state.activeTab = action.payload; },
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.formData[field] = value;
    },
    setFormData: (state, action) => { state.formData = { ...state.formData, ...action.payload }; },
    resetForm: (state) => {
      state.formData = {
        hcp_name: '',
        interaction_type: 'Meeting',
        date: new Date().toISOString().split('T')[0],
        time: new Date().toTimeString().slice(0, 5),
        attendees: '',
        topics_discussed: '',
        materials_shared: '',
        samples_distributed: '',
        sentiment: 'Neutral',
        follow_up_action: '',
        follow_up_date: '',
        next_steps: '',
        raw_notes: '',
      };
      state.editingId = null;
    },
    setEditingId: (state, action) => { state.editingId = action.payload; },
    showNotification: (state, action) => { state.notification = action.payload; },
    clearNotification: (state) => { state.notification = null; },
  }
});

export const {
  setActiveTab, updateFormField, setFormData, resetForm,
  setEditingId, showNotification, clearNotification
} = uiSlice.actions;
export default uiSlice.reducer;
