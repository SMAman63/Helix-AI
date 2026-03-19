import React from 'react';
import { useSelector } from 'react-redux';
import './TopNav.css';

export default function TopNav() {
  const { list } = useSelector(s => s.interactions);
  const positive = list.filter(i => i.sentiment === 'Positive').length;

  return (
    <header className="topnav">
      <div className="topnav-inner">
        <div className="topnav-brand">
          <div className="brand-icon">⚕️</div>
          <div>
            <span className="brand-name">HCP CRM</span>
            <span className="brand-sub">Life Sciences Field Intelligence</span>
          </div>
        </div>

        <div className="topnav-stats">
          <div className="stat-chip">
            <span className="stat-val">{list.length}</span>
            <span className="stat-lbl">Interactions</span>
          </div>
          <div className="stat-chip positive">
            <span className="stat-val">{positive}</span>
            <span className="stat-lbl">Positive</span>
          </div>
          <div className="stat-chip">
            <span className="stat-val">{new Set(list.map(i => i.hcp_name)).size}</span>
            <span className="stat-lbl">HCPs</span>
          </div>
        </div>

        <div className="topnav-user">
          <div className="user-avatar">SR</div>
          <div>
            <div className="user-name">Sales Rep</div>
            <div className="user-role">Field Representative</div>
          </div>
        </div>
      </div>
    </header>
  );
}
