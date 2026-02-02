import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from './services/ConfigContext';
import DataIngestionPage from './pages/DataIngestionPage';
import DashboardPage from './pages/DashboardPage';
import ChatPage from './pages/ChatPage';

function App() {
  return (
    <ConfigProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/ingest" element={<DataIngestionPage />} />
          <Route path="/chat" element={<ChatPage />} />
          {/* Config pages can be added later */}
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}

export default App;
