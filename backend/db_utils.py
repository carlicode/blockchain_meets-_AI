"""
DynamoDB Helper Utilities
Provides convenient functions for database operations
"""
import boto3
from boto3.dynamodb.conditions import Key, Attr
from typing import List, Dict, Optional
from datetime import datetime, timezone
from decimal import Decimal
import json
from config import AWS_REGION, ALERTS_TABLE, EVENTS_TABLE, PRICES_TABLE


# Initialize DynamoDB resource
dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)

alerts_table = dynamodb.Table(ALERTS_TABLE)
events_table = dynamodb.Table(EVENTS_TABLE)
prices_table = dynamodb.Table(PRICES_TABLE)


def python_to_dynamodb(obj):
    """Convert Python objects to DynamoDB-compatible format"""
    if isinstance(obj, float):
        return Decimal(str(obj))
    elif isinstance(obj, dict):
        return {k: python_to_dynamodb(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [python_to_dynamodb(v) for v in obj]
    return obj


def dynamodb_to_python(obj):
    """Convert DynamoDB Decimal objects to Python types"""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: dynamodb_to_python(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [dynamodb_to_python(v) for v in obj]
    return obj


# ============= ALERTS TABLE =============

def save_alert(alert_config: Dict) -> bool:
    """
    Save an alert configuration to DynamoDB
    
    Args:
        alert_config: Alert configuration dictionary
    
    Returns:
        True if successful
    """
    try:
        alert_config_db = python_to_dynamodb(alert_config)
        alerts_table.put_item(Item=alert_config_db)
        return True
    except Exception as e:
        print(f"Error saving alert: {e}")
        return False


def get_alert(alert_id: str) -> Optional[Dict]:
    """
    Retrieve a specific alert by ID
    
    Args:
        alert_id: Alert identifier
    
    Returns:
        Alert configuration or None if not found
    """
    try:
        response = alerts_table.get_item(Key={'alertId': alert_id})
        if 'Item' in response:
            return dynamodb_to_python(response['Item'])
        return None
    except Exception as e:
        print(f"Error getting alert: {e}")
        return None


def get_all_active_alerts() -> List[Dict]:
    """
    Retrieve all active alerts
    
    Returns:
        List of active alert configurations
    """
    try:
        response = alerts_table.scan(
            FilterExpression=Attr('status').eq('active')
        )
        return [dynamodb_to_python(item) for item in response.get('Items', [])]
    except Exception as e:
        print(f"Error getting active alerts: {e}")
        return []


def update_alert_status(alert_id: str, status: str) -> bool:
    """
    Update the status of an alert
    
    Args:
        alert_id: Alert identifier
        status: New status ('active', 'triggered', 'cancelled')
    
    Returns:
        True if successful
    """
    try:
        alerts_table.update_item(
            Key={'alertId': alert_id},
            UpdateExpression='SET #status = :status',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={':status': status}
        )
        return True
    except Exception as e:
        print(f"Error updating alert status: {e}")
        return False


def delete_alert(alert_id: str) -> bool:
    """
    Delete an alert
    
    Args:
        alert_id: Alert identifier
    
    Returns:
        True if successful
    """
    try:
        alerts_table.delete_item(Key={'alertId': alert_id})
        return True
    except Exception as e:
        print(f"Error deleting alert: {e}")
        return False


# ============= ALERT EVENTS TABLE =============

def save_alert_event(event: Dict) -> bool:
    """
    Save a triggered alert event
    
    Args:
        event: Alert event dictionary
    
    Returns:
        True if successful
    """
    try:
        event_db = python_to_dynamodb(event)
        events_table.put_item(Item=event_db)
        return True
    except Exception as e:
        print(f"Error saving alert event: {e}")
        return False


def get_recent_events(limit: int = 20) -> List[Dict]:
    """
    Get recent alert events (for dashboard display)
    
    Args:
        limit: Maximum number of events to return
    
    Returns:
        List of recent alert events
    """
    try:
        response = events_table.scan(Limit=limit)
        items = [dynamodb_to_python(item) for item in response.get('Items', [])]
        
        # Sort by triggeredAt timestamp (most recent first)
        items.sort(key=lambda x: x.get('triggeredAt', ''), reverse=True)
        return items[:limit]
    
    except Exception as e:
        print(f"Error getting recent events: {e}")
        return []


# ============= PRICES TABLE =============

def save_price(asset: str, price: float, metadata: Optional[Dict] = None) -> bool:
    """
    Save/update current price for an asset
    
    Args:
        asset: Asset name
        price: Current price
        metadata: Optional additional data (24h change, etc.)
    
    Returns:
        True if successful
    """
    try:
        item = {
            'asset': asset,
            'price': price,
            'lastUpdated': datetime.now(timezone.utc).isoformat()
        }
        
        if metadata:
            item.update(metadata)
        
        item_db = python_to_dynamodb(item)
        prices_table.put_item(Item=item_db)
        return True
    
    except Exception as e:
        print(f"Error saving price: {e}")
        return False


def get_price(asset: str) -> Optional[Dict]:
    """
    Get cached price for an asset
    
    Args:
        asset: Asset name
    
    Returns:
        Price data or None if not found
    """
    try:
        response = prices_table.get_item(Key={'asset': asset})
        if 'Item' in response:
            return dynamodb_to_python(response['Item'])
        return None
    except Exception as e:
        print(f"Error getting price: {e}")
        return None


def get_all_prices() -> List[Dict]:
    """
    Get all cached prices
    
    Returns:
        List of price data
    """
    try:
        response = prices_table.scan()
        return [dynamodb_to_python(item) for item in response.get('Items', [])]
    except Exception as e:
        print(f"Error getting all prices: {e}")
        return []


# Test functions
if __name__ == "__main__":
    print("Testing DynamoDB utilities...")
    
    # Test save alert
    test_alert = {
        'alertId': 'test_alert_123',
        'userId': 'demo_user',
        'createdAt': datetime.now(timezone.utc).isoformat(),
        'status': 'active',
        'type': 'price_absolute',
        'asset': 'bitcoin',
        'condition': {
            'operator': 'greater_than',
            'threshold': 40000
        },
        'message': 'Test alert'
    }
    
    print(f"Saving test alert... {save_alert(test_alert)}")
    print(f"Retrieving alert... {get_alert('test_alert_123')}")
    print(f"Deleting alert... {delete_alert('test_alert_123')}")

