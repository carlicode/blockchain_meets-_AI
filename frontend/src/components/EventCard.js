import React from 'react';
import './EventCard.css';

function EventCard({ event }) {
  const formatDate = (isoString) => {
    const date = new Date(isoString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Hace instantes';
    if (diffMins < 60) return `Hace ${diffMins} min`;
    if (diffMins < 1440) return `Hace ${Math.floor(diffMins / 60)} h`;
    return date.toLocaleDateString('es-ES', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="event-card">
      <div className="event-icon">🚨</div>
      <div className="event-content">
        <p className="event-message">{event.message}</p>
        <p className="event-time">{formatDate(event.triggeredAt)}</p>
      </div>
    </div>
  );
}

export default EventCard;

