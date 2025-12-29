import React, { useState } from 'react';
import './AlertCard.css';
import axios from 'axios';
import { API_BASE_URL } from '../config';

function AlertCard({ alert, onRefresh }) {
  const [deleting, setDeleting] = useState(false);

  const handleDelete = async () => {
    if (!window.confirm('¿Eliminar esta alerta?')) return;

    setDeleting(true);
    try {
      await axios.delete(`${API_BASE_URL}/alert`, {
        data: { alert_id: alert.alertId }
      });
      onRefresh(); // Refresh dashboard
    } catch (err) {
      console.error('No se pudo eliminar la alerta:', err);
      alert('No se pudo eliminar la alerta');
    } finally {
      setDeleting(false);
    }
  };

  // Format alert description
  const getDescription = () => {
    const assetName = alert.asset.toUpperCase();
    
    if (alert.type === 'price_absolute') {
      const { operator, threshold } = alert.condition;
      const operatorText = operator === 'greater_than' ? 'por encima de' : 'por debajo de';
      return `${assetName} cruza ${operatorText} $${threshold.toLocaleString('es-ES')}`;
    } else if (alert.type === 'price_percentage_change') {
      const { percent, timeframe_minutes } = alert.condition;
      const timeText = timeframe_minutes === 60 ? '1 hora' : `${timeframe_minutes} min`;
      return `${assetName} se mueve ${percent}% en ${timeText}`;
    }
    
    return alert.message || 'Alerta personalizada';
  };

  const formatDate = (isoString) => {
    const date = new Date(isoString);
    return date.toLocaleString('es-ES', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const STATUS_LABELS = {
    active: 'Activa',
    triggered: 'Activada',
    cancelled: 'Cancelada'
  };

  return (
    <div className="alert-card">
      <div className="alert-content">
        <div className="alert-icon">🔔</div>
        <div className="alert-details">
          <p className="alert-description">{getDescription()}</p>
          <p className="alert-meta">
            Creada {formatDate(alert.createdAt)} • 
            <span className={`status ${alert.status}`}> {STATUS_LABELS[alert.status] || alert.status}</span>
          </p>
        </div>
      </div>
      <button 
        onClick={handleDelete} 
        className="delete-button"
        disabled={deleting}
        title="Eliminar alerta"
      >
        {deleting ? '...' : '🗑️'}
      </button>
    </div>
  );
}

export default AlertCard;

