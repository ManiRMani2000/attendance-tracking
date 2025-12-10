// App.js
import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';

import LoginPage from './components/LoginPage';
import Sidebar from './components/Sidebar';

import Dashboard from './pages/Dashboard';
import AccountPage from './pages/AccountPage';
import MailCompose from './pages/MailCompose';
import LivePreview from './pages/LivePreview';
import ObjectTracking from './pages/ObjectTracking';

function DashboardLayout({ children }) {
  return (
    <div className="app-layout" style={{ display: 'flex' }}>
      <Sidebar />
      <div className="page-content" style={{ flex: 1, padding: '1rem' }}>
        {children}
      </div>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public Route */}
        <Route path="/" element={<LoginPage />} />

        {/* Dashboard Routes with Sidebar */}
        <Route
          path="/dashboard"
          element={
            <DashboardLayout>
              <Dashboard />
            </DashboardLayout>
          }
        />

        <Route
          path="/dashboard/user/account"
          element={
            <DashboardLayout>
              <AccountPage />
            </DashboardLayout>
          }
        />

        {/* MailCompose used for both Help and Mail */}
        <Route
          path="/dashboard/mail"
          element={
            <DashboardLayout>
              <MailCompose />
            </DashboardLayout>
          }
        />
        <Route
          path="/dashboard/help"
          element={
            <DashboardLayout>
              <MailCompose />
            </DashboardLayout>
          }
        />

        {/* CameraKart Submenus */}
        <Route
          path="/dashboard/camerakart/live-preview"
          element={
            <DashboardLayout>
              <LivePreview />
            </DashboardLayout>
          }
        />
        <Route
          path="/dashboard/camerakart/object-tracking"
          element={
            <DashboardLayout>
              <ObjectTracking />
            </DashboardLayout>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
