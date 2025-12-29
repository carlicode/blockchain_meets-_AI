"""
AWS Lambda Function: Alert Monitor
Runs every 5 minutes to check all active alerts
Triggered by EventBridge/CloudWatch Events
"""
import json
import os
from datetime import datetime, timezone
from typing import List, Dict
import boto3
from decimal import Decimal

# For Lambda, we need to import differently (modules are in same directory)
try:
    from crypto_api import get_current_price, CryptoAPIError
    from db_utils import (
        get_all_active_alerts,
        save_alert_event,
        update_alert_status,
        save_price,
        dynamodb_to_python
    )
except ImportError:
    # Fallback for Lambda environment
    import crypto_api
    import db_utils
    get_current_price = crypto_api.get_current_price
    CryptoAPIError = crypto_api.CryptoAPIError
    get_all_active_alerts = db_utils.get_all_active_alerts
    save_alert_event = db_utils.save_alert_event
    update_alert_status = db_utils.update_alert_status
    save_price = db_utils.save_price
    dynamodb_to_python = db_utils.dynamodb_to_python


def check_price_absolute_alert(alert: Dict, current_price: float) -> bool:
    """
    Check if an absolute price alert should trigger
    
    Args:
        alert: Alert configuration
        current_price: Current asset price
    
    Returns:
        True if alert should trigger
    """
    condition = alert["condition"]
    threshold = float(condition["threshold"])
    operator = condition["operator"]
    
    if operator == "greater_than":
        return current_price >= threshold
    elif operator == "less_than":
        return current_price <= threshold
    
    return False


def check_price_percentage_alert(alert: Dict, current_price: float) -> bool:
    """
    Check if a percentage change alert should trigger
    
    Args:
        alert: Alert configuration
        current_price: Current asset price
    
    Returns:
        True if alert should trigger
    """
    condition = alert["condition"]
    baseline_price = float(condition.get("baseline_price", current_price))
    target_percent = float(condition["percent"])
    
    # Calculate actual percentage change
    price_change = abs((current_price - baseline_price) / baseline_price * 100)
    
    return price_change >= target_percent


def format_alert_message(alert: Dict, current_price: float) -> str:
    """
    Generate a friendly alert message
    
    Args:
        alert: Alert configuration
        current_price: Current price that triggered the alert
    
    Returns:
        Formatted message
    """
    asset_name = alert["asset"].upper()
    
    if alert["type"] == "price_absolute":
        threshold = alert["condition"]["threshold"]
        operator = alert["condition"]["operator"]
        operator_text = "por encima de" if operator == "greater_than" else "por debajo de"
        return f"🚨 {asset_name} ahora está en ${current_price:,.2f} ({operator_text} tu objetivo de ${threshold:,.2f})"
    
    else:  # percentage change
        baseline_price = float(alert["condition"].get("baseline_price", current_price))
        percent_change = abs((current_price - baseline_price) / baseline_price * 100)
        direction = "al alza" if current_price > baseline_price else "a la baja"
        return f"🚨 {asset_name} se movió {percent_change:.2f}% {direction} hasta ${current_price:,.2f} (desde ${baseline_price:,.2f})"


def lambda_handler(event, context):
    """
    Main Lambda handler function
    Called by EventBridge every 5 minutes
    
    Args:
        event: EventBridge event (not used)
        context: Lambda context
    
    Returns:
        Status report
    """
    print(f"🔍 Alert Monitor started at {datetime.now(timezone.utc).isoformat()}")
    
    # Track statistics
    stats = {
        "alerts_checked": 0,
        "alerts_triggered": 0,
        "errors": 0,
        "assets_monitored": set()
    }
    
    try:
        # Get all active alerts
        active_alerts = get_all_active_alerts()
        print(f"📋 Found {len(active_alerts)} active alerts")
        
        if not active_alerts:
            return {
                "statusCode": 200,
        "body": json.dumps({
            "message": "No hay alertas activas para revisar",
                    "stats": {**stats, "assets_monitored": list(stats["assets_monitored"])}
                })
            }
        
        # Group alerts by asset to minimize API calls
        alerts_by_asset = {}
        for alert in active_alerts:
            asset = alert["asset"]
            if asset not in alerts_by_asset:
                alerts_by_asset[asset] = []
            alerts_by_asset[asset].append(alert)
            stats["assets_monitored"].add(asset)
        
        print(f"📊 Monitoring {len(alerts_by_asset)} unique assets")
        
        # Check each asset
        for asset, alerts in alerts_by_asset.items():
            try:
                # Fetch current price
                current_price = get_current_price(asset)
                print(f"💰 {asset}: ${current_price:,.2f}")
                
                # Cache the price
                save_price(asset, current_price)
                
                # Check each alert for this asset
                for alert in alerts:
                    stats["alerts_checked"] += 1
                    alert_id = alert["alertId"]
                    
                    # Determine alert type and check condition
                    should_trigger = False
                    
                    if alert["type"] == "price_absolute":
                        should_trigger = check_price_absolute_alert(alert, current_price)
                    
                    elif alert["type"] == "price_percentage_change":
                        should_trigger = check_price_percentage_alert(alert, current_price)
                    
                    # If alert triggered, log it
                    if should_trigger:
                        print(f"🚨 ALERT TRIGGERED: {alert_id}")
                        
                        # Create event
                        event_id = f"event_{int(datetime.now(timezone.utc).timestamp())}_{alert_id}"
                        alert_event = {
                            "eventId": event_id,
                            "alertId": alert_id,
                            "triggeredAt": datetime.now(timezone.utc).isoformat(),
                            "asset": asset,
                            "currentPrice": current_price,
                            "message": format_alert_message(alert, current_price),
                            "acknowledged": False
                        }
                        
                        # Save event
                        save_alert_event(alert_event)
                        
                        # Update alert status to 'triggered'
                        # (in production, you might want to keep it active for recurring alerts)
                        update_alert_status(alert_id, "triggered")
                        
                        stats["alerts_triggered"] += 1
            
            except CryptoAPIError as e:
                print(f"❌ Error fetching price for {asset}: {e}")
                stats["errors"] += 1
            
            except Exception as e:
                print(f"❌ Unexpected error checking {asset}: {e}")
                stats["errors"] += 1
        
        # Return summary
        summary = {
            "message": "Monitoreo de alertas completado correctamente",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stats": {
                **stats,
                "assets_monitored": list(stats["assets_monitored"])
            }
        }
        
        print(f"✅ Monitor completed: {json.dumps(summary, indent=2)}")
        
        return {
            "statusCode": 200,
            "body": json.dumps(summary)
        }
    
    except Exception as e:
        error_msg = f"Fatal error in alert monitor: {str(e)}"
        print(f"❌ {error_msg}")
        
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": error_msg,
                "stats": {**stats, "assets_monitored": list(stats["assets_monitored"])}
            })
        }


# For local testing
if __name__ == "__main__":
    print("🧪 Testing Alert Monitor Lambda locally...")
    
    # Simulate EventBridge event
    test_event = {}
    test_context = type('Context', (), {
        'function_name': 'test-alert-monitor',
        'invoked_function_arn': 'arn:aws:lambda:us-east-1:123456789:function:test'
    })()
    
    result = lambda_handler(test_event, test_context)
    print(f"\n📊 Result:\n{json.dumps(json.loads(result['body']), indent=2)}")

