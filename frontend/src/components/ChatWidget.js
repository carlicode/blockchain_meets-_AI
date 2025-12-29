import React, { useState, useRef, useEffect } from 'react';
import './ChatWidget.css';
import axios from 'axios';
import { API_BASE_URL } from '../config';

function ChatWidget({ onAlertCreated }) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      type: 'assistant',
      text: '¡Hola! 👋 Puedo ayudarte a crear alertas de precios cripto. Prueba diciendo: "Avísame cuando Bitcoin llegue a 50000" o "Monitorea si ETH se mueve 5% en una hora".'
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!inputValue.trim() || loading) return;

    const userMessage = inputValue.trim();
    setInputValue('');

    // Add user message
    setMessages(prev => [...prev, { type: 'user', text: userMessage }]);
    setLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/chat`, {
        message: userMessage
      });

      // Add assistant response
      setMessages(prev => [...prev, {
        type: 'assistant',
        text: response.data.response,
        config: response.data.structured_config
      }]);

      // If alert was created, notify parent
      if (response.data.alert_id) {
        onAlertCreated();
      }

    } catch (err) {
      console.error('Chat error:', err);
      setMessages(prev => [...prev, {
        type: 'assistant',
        text: '❌ Ups, algo salió mal. Asegúrate de que el backend esté en ejecución e inténtalo de nuevo.',
        error: true
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const examplePrompts = [
    "Avísame si Bitcoin se mueve 1% en 15 minutos",
    "Dime si ETH baja de 3200",
    "Notifícame si Solana supera 150"
  ];

  const handleExampleClick = (prompt) => {
    setInputValue(prompt);
  };

  return (
    <div className={`chat-widget ${isOpen ? 'open' : ''}`}>
      <button 
        className="chat-toggle"
        onClick={() => setIsOpen(!isOpen)}
        title={isOpen ? 'Cerrar chat' : 'Abrir chat'}
      >
        {isOpen ? '✕' : '💬'}
      </button>

      {isOpen && (
        <div className="chat-container">
          <div className="chat-header">
            <h3>🤖 Asistente IA</h3>
            <p>Crea alertas con lenguaje natural</p>
          </div>

          <div className="chat-messages">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.type} ${msg.error ? 'error' : ''}`}>
                <div className="message-content">
                  {msg.text}
                  {msg.config && (
                    <div className="config-preview">
                      <small>📋 ID de alerta: {msg.config.alertId?.slice(-8)}</small>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="message assistant loading-message">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {messages.length === 1 && (
            <div className="example-prompts">
              <p className="examples-label">Prueba con estas frases:</p>
              {examplePrompts.map((prompt, idx) => (
                <button
                  key={idx}
                  className="example-button"
                  onClick={() => handleExampleClick(prompt)}
                >
                  {prompt}
                </button>
              ))}
            </div>
          )}

          <div className="chat-input-container">
            <textarea
              className="chat-input"
              placeholder="Escribe tu mensaje..."
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              rows={2}
              disabled={loading}
            />
            <button 
              className="chat-send"
              onClick={handleSend}
              disabled={loading || !inputValue.trim()}
            >
              {loading ? '⏳' : '📤'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default ChatWidget;

