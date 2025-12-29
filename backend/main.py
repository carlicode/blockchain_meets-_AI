"""
FastAPI Backend for Blockchain AI MVP
Provides chat and dashboard endpoints
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timezone
import uuid

# Import our modules
from bedrock_client import BedrockClient
from crypto_api import get_multiple_prices, get_price_with_metadata, CryptoAPIError
from db_utils import (
    save_alert, get_all_active_alerts, get_recent_events,
    save_price, get_all_prices, update_alert_status, delete_alert,
    get_price
)
from config import ASSET_DISPLAY_NAMES

# Initialize FastAPI app
app = FastAPI(
    title="Blockchain AI MVP",
    description="Natural language crypto alerts powered by AI",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Bedrock client
bedrock_client = BedrockClient()


# ============= REQUEST/RESPONSE MODELS =============

class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    structured_config: Optional[dict] = None
    alert_id: Optional[str] = None


class DashboardResponse(BaseModel):
    prices: List[dict]
    active_alerts: List[dict]
    recent_events: List[dict]
    summary: Optional[str] = None


class AlertDeleteRequest(BaseModel):
    alert_id: str


# ============= ENDPOINTS =============

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Blockchain AI MVP",
        "version": "1.0.0"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(msg: ChatMessage):
    """
    Process user's natural language message and create alert
    """
    try:
        # Gather context for assistant
        active_alerts_context = get_all_active_alerts()
        recent_events_context = get_recent_events(limit=5)

        # Use Bedrock to parse intent or answer question
        intent = bedrock_client.parse_alert_intent(
            msg.message,
            active_alerts=active_alerts_context,
            recent_events=recent_events_context
        )
        
        # Handle non-alert answers
        if intent.get("mode") == "answer":
            return ChatResponse(
                response=intent.get("answer", "No tengo datos suficientes para responder eso."),
                structured_config=None,
                alert_id=None
            )

        if intent.get("mode") == "error":
            return ChatResponse(
                response=intent.get("message", "No pude entender esa solicitud."),
                structured_config=None,
                alert_id=None
            )
        
        # Check for errors
        if "error" in intent:
            return ChatResponse(
                response=intent["error"],
                structured_config=None,
                alert_id=None
            )
        
        if intent.get("mode") != "create_alert":
            return ChatResponse(
                response="No pude entender esa solicitud. Intenta pedirme que cree una alerta de precio.",
                structured_config=None,
                alert_id=None
            )

        alert_spec = {k: v for k, v in intent.items() if k != "mode"}

        # Generate alert ID
        alert_id = f"alert_{int(datetime.now(timezone.utc).timestamp())}_{intent['asset']}_{str(uuid.uuid4())[:8]}"
        
        # Build complete alert config
        alert_config = {
            "alertId": alert_id,
            "userId": "demo_user",  # For MVP, single user
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "status": "active",
            **alert_spec
        }
        
        # For percentage change alerts, add baseline price
        if alert_spec["type"] == "price_percentage_change":
            try:
                current_price = get_price_with_metadata(alert_spec["asset"])["price"]
                alert_config["condition"]["baseline_price"] = current_price
                alert_config["condition"]["baseline_time"] = datetime.now(timezone.utc).isoformat()
            except CryptoAPIError as e:
                # Intentar usar precio en caché
                cached_price = get_price(alert_spec["asset"])
                if cached_price and cached_price.get("price"):
                    alert_config["condition"]["baseline_price"] = cached_price["price"]
                    alert_config["condition"]["baseline_time"] = cached_price.get("lastUpdated", datetime.now(timezone.utc).isoformat())
                else:
                    return ChatResponse(
                        response=f"No pude obtener el precio actual de {alert_spec['asset']} (CoinGecko devolvió {str(e)}). Intenta nuevamente en unos segundos.",
                        structured_config=None,
                        alert_id=None
                    )
        
        # Save to DynamoDB
        success = save_alert(alert_config)
        
        if not success:
            raise HTTPException(status_code=500, detail="No se pudo guardar la alerta")
        
        # Generate friendly response
        asset_display = ASSET_DISPLAY_NAMES.get(alert_spec["asset"], alert_spec["asset"].upper())
        
        if alert_spec["type"] == "price_absolute":
            operator_text = "por encima de" if alert_spec["condition"]["operator"] == "greater_than" else "por debajo de"
            threshold = alert_spec["condition"]["threshold"]
            response_text = f"✅ ¡Alerta creada! Te avisaré cuando {asset_display} esté {operator_text} ${threshold:,.2f}"
        else:
            percent = alert_spec["condition"]["percent"]
            timeframe = alert_spec["condition"]["timeframe_minutes"]
            timeframe_text = f"{timeframe} minutos" if timeframe != 60 else "1 hora"
            response_text = f"✅ ¡Alerta creada! Te avisaré si {asset_display} se mueve {percent}% en {timeframe_text}"
        
        return ChatResponse(
            response=response_text,
            structured_config=alert_config,
            alert_id=alert_id
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al procesar el mensaje: {str(e)}")


@app.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard():
    """
    Get current dashboard data: prices, alerts, and recent events
    """
    try:
        # Fetch live prices for main assets
        assets = ["bitcoin", "ethereum", "solana"]
        
        try:
            live_prices = get_multiple_prices(assets)
            
            # Enhance with metadata
            prices_data = []
            for asset in assets:
                try:
                    metadata = get_price_with_metadata(asset)
                    prices_data.append({
                        "asset": asset,
                        "display_name": ASSET_DISPLAY_NAMES.get(asset, asset.upper()),
                        "price": metadata["price"],
                        "change_24h": metadata.get("change_24h", 0),
                        "lastUpdated": datetime.now(timezone.utc).isoformat()
                    })
                    
                    # Cache in DynamoDB
                    save_price(asset, metadata["price"], {
                        "change_24h": metadata.get("change_24h", 0)
                    })
                except:
                    # Fallback to simple price
                    if asset in live_prices:
                        prices_data.append({
                            "asset": asset,
                            "display_name": ASSET_DISPLAY_NAMES.get(asset, asset.upper()),
                            "price": live_prices[asset],
                            "change_24h": 0,
                            "lastUpdated": datetime.now(timezone.utc).isoformat()
                        })
        
        except CryptoAPIError:
            # Fallback to cached prices
            prices_data = get_all_prices()
        
        # Get active alerts
        active_alerts = get_all_active_alerts()
        
        # Get recent triggered events
        recent_events = get_recent_events(limit=10)
        
        # Generate AI summary (optional, can be slow)
        summary = None
        # Uncomment to enable AI summaries:
        # try:
        #     price_dict = {p["asset"]: p["price"] for p in prices_data}
        #     summary = bedrock_client.generate_dashboard_summary(price_dict, active_alerts)
        # except:
        #     pass
        
        return DashboardResponse(
            prices=prices_data,
            active_alerts=active_alerts,
            recent_events=recent_events,
            summary=summary
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener los datos del panel: {str(e)}")


@app.delete("/alert")
async def delete_alert_endpoint(request: AlertDeleteRequest):
    """
    Delete/cancel an alert
    """
    try:
        success = delete_alert(request.alert_id)
        if success:
            return {"status": "success", "message": "Alerta eliminada"}
        else:
            raise HTTPException(status_code=404, detail="Alerta no encontrada")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar la alerta: {str(e)}")


@app.get("/health")
async def health_check():
    """
    Detailed health check
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "services": {
            "bedrock": "available",
            "dynamodb": "available",
            "coingecko": "available"
        }
    }


# Run locally for development
if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Blockchain AI MVP Backend...")
    print("📡 API will be available at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

