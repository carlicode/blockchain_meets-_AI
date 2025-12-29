"""
Configuration settings for the Blockchain AI MVP
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# AWS Configuration
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')

# DynamoDB Tables
ALERTS_TABLE = os.getenv('ALERTS_TABLE', 'BlockchainAI-Alerts')
EVENTS_TABLE = os.getenv('EVENTS_TABLE', 'BlockchainAI-AlertEvents')
PRICES_TABLE = os.getenv('PRICES_TABLE', 'BlockchainAI-Prices')

# Bedrock Configuration
BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID', 'anthropic.claude-3-haiku-20240307-v1:0')

# API Configuration
COINGECKO_API_BASE = os.getenv('COINGECKO_API_BASE', 'https://api.coingecko.com/api/v3')

# Asset Mapping
ASSET_MAP = {
    "bitcoin": "bitcoin",
    "btc": "bitcoin",
    "ethereum": "ethereum",
    "eth": "ethereum",
    "solana": "solana",
    "sol": "solana"
}

# Display names
ASSET_DISPLAY_NAMES = {
    "bitcoin": "Bitcoin (BTC)",
    "ethereum": "Ethereum (ETH)",
    "solana": "Solana (SOL)"
}

