import React from 'react';
import './Dashboard.css';
import PriceCard from './PriceCard';
import AlertCard from './AlertCard';
import EventCard from './EventCard';

function Dashboard({ data, onRefresh }) {
  if (!data) return null;

  const { prices, active_alerts, recent_events } = data;

  return (
    <div className="dashboard">
      {/* Prices Section */}
      <section className="dashboard-section">
        <div className="section-header">
          <h2>💰 Precios en vivo</h2>
          <button onClick={onRefresh} className="refresh-button" title="Actualizar datos">
            🔄
          </button>
        </div>
        <div className="prices-grid">
          {prices && prices.length > 0 ? (
            prices.map((priceData) => (
              <PriceCard key={priceData.asset} data={priceData} />
            ))
          ) : (
            <p className="empty-state">No hay datos de precio disponibles</p>
          )}
        </div>
      </section>

      {/* Active Alerts Section */}
      <section className="dashboard-section">
        <div className="section-header">
          <h2>🔔 Alertas activas ({active_alerts?.length || 0})</h2>
        </div>
        <div className="alerts-list">
          {active_alerts && active_alerts.length > 0 ? (
            active_alerts.map((alert) => (
              <AlertCard key={alert.alertId} alert={alert} onRefresh={onRefresh} />
            ))
          ) : (
            <div className="empty-state-card">
              <p>No hay alertas activas</p>
              <p className="hint">💬 Usa el chat para crear tu primera alerta</p>
            </div>
          )}
        </div>
      </section>

      {/* Recent Triggers Section */}
      <section className="dashboard-section">
        <div className="section-header">
          <h2>🚨 Alertas recientes</h2>
        </div>
        <div className="events-list">
          {recent_events && recent_events.length > 0 ? (
            recent_events.map((event) => (
              <EventCard key={event.eventId} event={event} />
            ))
          ) : (
            <div className="empty-state-card">
              <p>Aún no se han activado alertas</p>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}

export default Dashboard;

