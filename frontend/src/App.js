import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import Dashboard from './components/Dashboard';
import ChatWidget from './components/ChatWidget';
import axios from 'axios';
import { API_BASE_URL } from './config';

function App() {
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const audioRef = useRef(null);
  const lastEventIdsRef = useRef([]);

  useEffect(() => {
    if (typeof Audio !== 'undefined') {
      audioRef.current = new Audio('/new-notification.mp3');
    }
  }, []);

  // Fetch dashboard data
  const fetchDashboard = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/dashboard`);
      const recentEvents = response.data?.recent_events || [];
      const newEventIds = recentEvents.map((event) => event.eventId);
      const hadPreviousEvents = lastEventIdsRef.current.length > 0;
      const hasNewEvent = newEventIds.some((id) => !lastEventIdsRef.current.includes(id));

      setDashboardData(response.data);
      setError(null);

      if (audioRef.current && hadPreviousEvents && hasNewEvent) {
        audioRef.current.currentTime = 0;
        audioRef.current.play().catch(() => {
          // Ignorar cualquier error de reproducción (p.ej., falta interacción del usuario)
        });
      }

      lastEventIdsRef.current = newEventIds;
    } catch (err) {
      setError('No se pudo cargar el panel. Asegúrate de que el backend esté en ejecución.');
      console.error('Dashboard fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  // Initial fetch
  useEffect(() => {
    fetchDashboard();

    // Auto-refresh every 15 seconds
    const interval = setInterval(fetchDashboard, 15000);

    return () => clearInterval(interval);
  }, []);

  // Callback when new alert is created
  const handleAlertCreated = () => {
    // Refresh dashboard to show new alert
    fetchDashboard();
  };

  return (
    <div className="App">
      <header className="App-header">
        <div className="header-content">
          <h1>🔗 Blockchain se encuentra con IA</h1>
          <p className="subtitle">Vibe Coding + Web3 | Conferencia Blockchain Bolivia 2025</p>
        </div>
      </header>

      <main className="App-main">
        {loading ? (
          <div className="loading">
            <div className="spinner"></div>
            <p>Cargando panel...</p>
          </div>
        ) : error ? (
          <div className="error-container">
            <p className="error">{error}</p>
            <button onClick={fetchDashboard} className="retry-button">
              Reintentar
            </button>
          </div>
        ) : (
          <Dashboard 
            data={dashboardData} 
            onRefresh={fetchDashboard}
          />
        )}
      </main>

      <ChatWidget onAlertCreated={handleAlertCreated} />

      <footer className="App-footer">
        <p>Demo educativa - Sin operaciones reales | Construido con AWS Bedrock y APIs Web3</p>
      </footer>
    </div>
  );
}

export default App;

