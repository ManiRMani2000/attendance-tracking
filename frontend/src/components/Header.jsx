// src/components/Header.jsx
import React from 'react';
import './Header.css';

const Header = ({ title }) => {
  return (
    <div className="header">
      <h2>{title}</h2>
      <div className="header-right">
        <button>🔍</button>
        <button>🇬🇧</button>
        <button>🔔<span className="dot">3</span></button>
        <button>⚙️</button>
        <button className="avatar-icon">🧑</button>
      </div>
    </div>
  );
};

export default Header;
