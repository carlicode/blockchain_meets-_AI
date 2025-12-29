import React from 'react';
import './PriceCard.css';

function PriceCard({ data }) {
  const { display_name, price, change_24h } = data;
  
  const isPositive = change_24h >= 0;
  const changeClass = isPositive ? 'positive' : 'negative';
  const changeIcon = isPositive ? '📈' : '📉';
  const formattedPrice = price.toLocaleString('es-ES', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });
  const formattedChange = change_24h.toLocaleString('es-ES', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  });

  return (
    <div className="price-card">
      <h3 className="asset-name">{display_name}</h3>
      <div className="price-value">
        ${formattedPrice}
      </div>
      <div className={`price-change ${changeClass}`}>
        {changeIcon} {change_24h >= 0 ? '+' : ''}{formattedChange}% (24 h)
      </div>
    </div>
  );
}

export default PriceCard;

