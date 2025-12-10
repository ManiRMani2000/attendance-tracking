import React, { useEffect, useState } from 'react';
import Sidebar from '../components/Sidebar';
import Header from '../components/Header';
import axios from '../utils/axios'; // ✅ Import Axios
import './Dashboard.css';

const Dashboard = () => {
  const [stats, setStats] = useState({
    activeCameras: 0,
    detectionsToday: 0,
    alertRate: 0,
    totalDetections: 0,
    activeAlerts: 0,
  });

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const response = await axios.get('/dashboard/summary'); // Adjust this to your real API
        setStats(response.data);
      } catch (error) {
        console.error('Failed to load dashboard data', error);
      }
    };

    fetchDashboardData();
  }, []);

  return (
    <div className="dashboard-container">
      <div className="main">
        <Header title="Welcome back Attentionkart" />
        <div className="dashboard-content">
          {/* Hero Banner */}
          <div className="hero-banner">
            <h3>Experience the power of AI-driven surveillance analytics.</h3>
            <p>
              Monitor live CCTV feeds, detect vehicles and people in real-time, track movements, and receive instant alerts.
            </p>
            <button className="btn-analytics">📊 View Analytics</button>
          </div>

          {/* Stats */}
          <div className="stats-grid">
            <div className="stat-box">Active Cameras<br /><strong>{stats.activeCameras}</strong></div>
            <div className="stat-box">Detections Today<br /><strong>{stats.detectionsToday}</strong></div>
            <div className="stat-box">Alert Rate<br /><strong>{stats.alertRate}%</strong></div>
          </div>

          {/* Detections */}
          <div className="detections-overview">
            <h4>Detection Trends</h4>
            <p>Daily Overview (+43%)</p>
            <div className="chart-mock">📈 Chart placeholder</div>
            <div className="summary">
              <div className="circle-box">{stats.totalDetections}<br />Total Detections</div>
              <div className="circle-box">{stats.activeAlerts}<br />Active Alerts</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
