"""
Amazon Bedrock Integration
Uses Claude to parse natural language into structured alert configs
"""
import boto3
import json
from typing import Dict
from config import AWS_REGION, BEDROCK_MODEL_ID


class BedrockClient:
    """Client for interacting with Amazon Bedrock"""
    
    def __init__(self):
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=AWS_REGION
        )
        self.model_id = BEDROCK_MODEL_ID
    
    def parse_alert_intent(self, user_message: str, active_alerts: Dict = None, recent_events: Dict = None) -> Dict:
        """
        Parse user's natural language message into structured alert config
        
        Args:
            user_message: User's natural language request
        
        Returns:
            Structured alert configuration or error dict
        """
        
        alert_context = {
            "active_alerts": active_alerts or [],
            "recent_events": recent_events or []
        }

        # Craft the prompt for Claude
        prompt = f"""You are an assistant for a crypto monitoring system. You can either create new alerts or answer questions about existing alerts.

Known data (JSON):
{json.dumps(alert_context, indent=2)}

User request: "{user_message}"

Respond ONLY with a JSON object (no markdown). You must choose one of two modes:

1) Create a new alert:
{{
  "mode": "create_alert",
  "type": "price_absolute" or "price_percentage_change",
  "asset": "bitcoin" or "ethereum" or "solana",
  "condition": {{
    // price_absolute
    "operator": "greater_than" or "less_than",
    "threshold": <number>,
    // price_percentage_change
    "percent": <number>,
    "timeframe_minutes": <number>
  }},
  "confidence": "high" or "medium" or "low"
}}

2) Answer a question about existing alerts or events (the answer must be in Spanish):
{{
  "mode": "answer",
  "answer": "Respuesta corta en español que use los datos disponibles. Si la información falta, indica que no lo sabes.",
  "referenced_alert_ids": ["alert_id_1", "..."] // optional, include any IDs you used
}}

If the request is unclear or you cannot comply, return:
{{"mode": "error", "message": "Mensaje breve en español explicando qué información falta o por qué no puedes responder."}}."""

        try:
            # Call Claude via Bedrock
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 500,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3
            }
            
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            assistant_message = response_body['content'][0]['text']
            
            # Clean up the response (remove markdown if present)
            assistant_message = assistant_message.strip()
            if assistant_message.startswith('```json'):
                assistant_message = assistant_message.replace('```json', '').replace('```', '').strip()
            elif assistant_message.startswith('```'):
                assistant_message = assistant_message.replace('```', '').strip()
            
            # Parse JSON
            intent = json.loads(assistant_message)
            return intent
        
        except json.JSONDecodeError as e:
            return {
                "error": f"Failed to parse AI response: {str(e)}",
                "raw_response": assistant_message if 'assistant_message' in locals() else None
            }
        
        except Exception as e:
            return {
                "error": f"AI processing failed: {str(e)}"
            }
    
    def generate_dashboard_summary(self, prices: Dict[str, float], alerts: list) -> str:
        """
        Generate a friendly summary of the current dashboard state
        
        Args:
            prices: Dictionary of asset prices
            alerts: List of active alerts
        
        Returns:
            Human-readable summary
        """
        
        prompt = f"""Eres un asistente cripto amigable. Genera un resumen breve y casual (máximo 2-3 oraciones) del estado actual del mercado y las alertas.

Precios actuales:
{json.dumps(prices, indent=2)}

Alertas activas: {len(alerts)}

Escribe la respuesta en español, tono cercano pero profesional.

Tu resumen:"""

        try:
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 200,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7
            }
            
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            response_body = json.loads(response['body'].read())
            summary = response_body['content'][0]['text'].strip()
            return summary
        
        except Exception as e:
            return f"Dashboard is active with {len(alerts)} alerts monitoring ${len(prices)} assets."


# Test the client
if __name__ == "__main__":
    print("Testing Bedrock client...")
    
    client = BedrockClient()
    
    test_messages = [
        "Alert me when Bitcoin hits 50000",
        "Tell me if ETH moves 5% in 1 hour",
        "BTC above 45k",
        "Notify me if Solana drops below 100"
    ]
    
    for msg in test_messages:
        print(f"\nUser: {msg}")
        result = client.parse_alert_intent(msg)
        print(f"Result: {json.dumps(result, indent=2)}")

