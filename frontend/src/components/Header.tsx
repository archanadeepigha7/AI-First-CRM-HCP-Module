import React from 'react';
import { Database } from 'lucide-react';
import '../styles/panels.css';

const Header: React.FC = () => {
  return (
    <header className="header">
      <div className="header-logo">
        <Database size={20} />
        <span>PharmaCRM</span>
      </div>
      <div className="header-title">Log HCP Interaction</div>
      <div className="header-status">
        <span className="status-dot"></span>
        <span>Secure Session</span>
      </div>
    </header>
  );
};

export default Header;
