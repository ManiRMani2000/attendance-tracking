// src/components/Sidebar.jsx
import React, { useState } from 'react';
import { Link } from 'react-router-dom'; // ✅ Import Link for proper routing
import './Sidebar.css';

const Sidebar = () => {
  const [isCameraKartOpen, setIsCameraKartOpen] = useState(false);

  const toggleCameraKart = () => {
    setIsCameraKartOpen((prev) => !prev);
  };

  return (
    <div className="sidebar">
      <div className="logo"> {/* Replace with actual logo */}
        <img src="/logo192.png" alt="Logo" />
      </div>

      <nav className="nav-links">
        {/* ✅ Use Link with your original class names */}
        <Link to="/dashboard/user/account" className="nav-link">Profile</Link>
        <Link to="/dashboard" className="nav-link">Home</Link>

        {/* CameraKart Dropdown */}
        <div className="camerakart-group">
          <div onClick={toggleCameraKart} className="camerakart-toggle">
            CameraKart <span className="arrow">{isCameraKartOpen ? '▲' : '▼'}</span>
          </div>
          {isCameraKartOpen && (
            <div className="camerakart-submenu">
              <Link to="/dashboard/camerakart/live-preview" className="submenu-link">Live Preview</Link>
              <Link to="/dashboard/camerakart/object-tracking" className="submenu-link">Object Tracking</Link>
            </div>
          )}
        </div>

        <Link to="/dashboard/help" className="support">Help & Support <span>+1</span></Link>
      </nav>

      <div className="profile">
        <div className="avatar">A <span className="paid">Paid</span></div>
        <div className="info">
          <p>Attentionkart</p>
          <small>info@attentionkart.com</small>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
