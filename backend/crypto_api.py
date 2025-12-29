"""
CoinGecko API Integration
Fetches real-time cryptocurrency prices
"""
import time
import requests
from typing import Dict, List
from config import COINGECKO_API_BASE, ASSET_MAP


class CryptoAPIError(Exception):
    """Custom exception for crypto API errors"""
    pass


MAX_RETRIES = 4
RETRY_BACKOFF_SECONDS = [3, 6, 10, 15]


def normalize_asset_name(asset: str) -> str:
    """Convert user-friendly name to CoinGecko ID"""
    return ASSET_MAP.get(asset.lower(), asset.lower())


def _request_with_retry(url: str, params: Dict) -> requests.Response:
    """Perform HTTP GET with simple retry/backoff to handle rate limits."""
    last_exception = None
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, params=params, timeout=10)

            # CoinGecko free tier can return 429 if we hit the rate limit
            if response.status_code == 429 and attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_BACKOFF_SECONDS[min(attempt, len(RETRY_BACKOFF_SECONDS) - 1)])
                continue

            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as exc:
            last_exception = exc
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_BACKOFF_SECONDS[min(attempt, len(RETRY_BACKOFF_SECONDS) - 1)])

    if last_exception:
        raise last_exception
    raise RuntimeError("Unexpected error performing CoinGecko request")


def get_current_price(asset: str) -> float:
    """
    Fetch current USD price for a single asset from CoinGecko
    
    Args:
        asset: Asset name (e.g., 'bitcoin', 'btc', 'ethereum')
    
    Returns:
        Current price in USD
    
    Raises:
        CryptoAPIError: If the API call fails
    """
    asset_id = normalize_asset_name(asset)
    url = f"{COINGECKO_API_BASE}/simple/price"
    params = {
        "ids": asset_id,
        "vs_currencies": "usd"
    }
    
    try:
        response = _request_with_retry(url, params)
        data = response.json()
        
        if asset_id not in data:
            raise CryptoAPIError(f"Asset '{asset}' not found in CoinGecko")
        
        return float(data[asset_id]["usd"])
    
    except requests.exceptions.RequestException as e:
        raise CryptoAPIError(f"Failed to fetch price for {asset}: {str(e)}")


def get_multiple_prices(assets: List[str]) -> Dict[str, float]:
    """
    Fetch current USD prices for multiple assets at once
    
    Args:
        assets: List of asset names
    
    Returns:
        Dictionary mapping asset names to prices
    
   lsof -i :8000    Raises:
        CryptoAPIError: If the API call fails
    """
    # Normalize all asset names
    asset_ids = [normalize_asset_name(asset) for asset in assets]
    unique_ids = list(set(asset_ids))  # Remove duplicates
    
    url = f"{COINGECKO_API_BASE}/simple/price"
    params = {
        "ids": ",".join(unique_ids),
        "vs_currencies": "usd"
    }
    
    try:
        response = _request_with_retry(url, params)
        data = response.json()
        
        # Map back to original asset names
        result = {}
        for asset in assets:
            asset_id = normalize_asset_name(asset)
            if asset_id in data:
                result[asset] = float(data[asset_id]["usd"])
        
        return result
    
    except requests.exceptions.RequestException as e:
        raise CryptoAPIError(f"Failed to fetch prices: {str(e)}")


def get_price_with_metadata(asset: str) -> Dict:
    """
    Fetch price with additional metadata (24h change, market cap, etc.)
    
    Args:
        asset: Asset name
    
    Returns:
        Dictionary with price and metadata
    """
    asset_id = normalize_asset_name(asset)
    url = f"{COINGECKO_API_BASE}/simple/price"
    params = {
        "ids": asset_id,
        "vs_currencies": "usd",
        "include_24hr_change": "true",
        "include_24hr_vol": "true",
        "include_market_cap": "true"
    }
    
    try:
        response = _request_with_retry(url, params)
        data = response.json()
        
        if asset_id not in data:
            raise CryptoAPIError(f"Asset '{asset}' not found")
        
        asset_data = data[asset_id]
        return {
            "asset": asset,
            "price": float(asset_data["usd"]),
            "change_24h": float(asset_data.get("usd_24h_change", 0)),
            "volume_24h": float(asset_data.get("usd_24h_vol", 0)),
            "market_cap": float(asset_data.get("usd_market_cap", 0))
        }
    
    except requests.exceptions.RequestException as e:
        raise CryptoAPIError(f"Failed to fetch data for {asset}: {str(e)}")


# Test function
if __name__ == "__main__":
    print("Testing CoinGecko API...")
    
    # Test single price
    btc_price = get_current_price("bitcoin")
    print(f"Bitcoin: ${btc_price:,.2f}")
    
    # Test multiple prices
    prices = get_multiple_prices(["bitcoin", "ethereum", "solana"])
    print(f"\nMultiple prices:")
    for asset, price in prices.items():
        print(f"  {asset}: ${price:,.2f}")
    
    # Test with metadata
    eth_data = get_price_with_metadata("ethereum")
    print(f"\nEthereum metadata:")
    print(f"  Price: ${eth_data['price']:,.2f}")
    print(f"  24h Change: {eth_data['change_24h']:.2f}%")

