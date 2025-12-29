#!/bin/bash

# AWS Setup Helper Script for Blockchain AI MVP
# This script helps automate some AWS setup tasks

set -e  # Exit on error

echo "🚀 Blockchain AI MVP - AWS Setup Helper"
echo "========================================"
echo ""

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed."
    echo "Please install it first:"
    echo "  Mac: brew install awscli"
    echo "  Linux: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
    exit 1
fi

echo "✅ AWS CLI found: $(aws --version)"
echo ""

# Check if AWS is configured
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS CLI is not configured."
    echo "Please run: aws configure"
    echo "You'll need your Access Key ID and Secret Access Key."
    exit 1
fi

echo "✅ AWS CLI configured"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION=$(aws configure get region || echo "us-east-1")
echo "   Account: $ACCOUNT_ID"
echo "   Region: $REGION"
echo ""

# Function to create DynamoDB table
create_dynamodb_table() {
    local TABLE_NAME=$1
    local KEY_NAME=$2
    
    echo "Creating DynamoDB table: $TABLE_NAME..."
    
    if aws dynamodb describe-table --table-name "$TABLE_NAME" --region "$REGION" &> /dev/null; then
        echo "  ⚠️  Table already exists, skipping."
    else
        aws dynamodb create-table \
            --table-name "$TABLE_NAME" \
            --attribute-definitions AttributeName="$KEY_NAME",AttributeType=S \
            --key-schema AttributeName="$KEY_NAME",KeyType=HASH \
            --billing-mode PAY_PER_REQUEST \
            --region "$REGION" \
            &> /dev/null
        echo "  ✅ Table created: $TABLE_NAME"
    fi
}

# Create DynamoDB tables
echo "📊 Creating DynamoDB Tables..."
echo "------------------------------"
create_dynamodb_table "BlockchainAI-Alerts" "alertId"
create_dynamodb_table "BlockchainAI-AlertEvents" "eventId"
create_dynamodb_table "BlockchainAI-Prices" "asset"
echo ""

# Wait for tables to become active
echo "⏳ Waiting for tables to become active..."
aws dynamodb wait table-exists --table-name "BlockchainAI-Alerts" --region "$REGION"
aws dynamodb wait table-exists --table-name "BlockchainAI-AlertEvents" --region "$REGION"
aws dynamodb wait table-exists --table-name "BlockchainAI-Prices" --region "$REGION"
echo "✅ All tables are active"
echo ""

# Check if Lambda execution role exists
echo "🔐 Checking IAM Role for Lambda..."
echo "----------------------------------"
ROLE_NAME="BlockchainAI-LambdaExecutionRole"

if aws iam get-role --role-name "$ROLE_NAME" &> /dev/null; then
    echo "✅ Lambda execution role exists: $ROLE_NAME"
else
    echo "⚠️  Lambda execution role not found."
    echo "   Creating role: $ROLE_NAME"
    
    # Create trust policy
    cat > /tmp/trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF
    
    # Create role
    aws iam create-role \
        --role-name "$ROLE_NAME" \
        --assume-role-policy-document file:///tmp/trust-policy.json \
        &> /dev/null
    
    # Attach policies
    aws iam attach-role-policy \
        --role-name "$ROLE_NAME" \
        --policy-arn "arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess"
    
    aws iam attach-role-policy \
        --role-name "$ROLE_NAME" \
        --policy-arn "arn:aws:iam::aws:policy/CloudWatchLogsFullAccess"
    
    echo "✅ Role created and policies attached"
    rm /tmp/trust-policy.json
fi
echo ""

# Get role ARN
ROLE_ARN=$(aws iam get-role --role-name "$ROLE_NAME" --query 'Role.Arn' --output text)
echo "📝 Lambda Execution Role ARN:"
echo "   $ROLE_ARN"
echo ""

# Check Bedrock access
echo "🤖 Checking Amazon Bedrock Access..."
echo "-------------------------------------"
if aws bedrock list-foundation-models --region "$REGION" &> /dev/null; then
    echo "✅ Bedrock access confirmed"
    
    # Check for Claude models
    CLAUDE_MODELS=$(aws bedrock list-foundation-models --region "$REGION" \
        --query 'modelSummaries[?contains(modelId, `claude`)].modelId' \
        --output text | wc -w)
    echo "   Found $CLAUDE_MODELS Claude models available"
else
    echo "❌ Cannot access Bedrock"
    echo "   Please enable Bedrock model access in the AWS Console:"
    echo "   1. Go to Amazon Bedrock console"
    echo "   2. Click 'Model access' in sidebar"
    echo "   3. Request access to Claude models"
fi
echo ""

# Summary
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "✅ DynamoDB tables created"
echo "✅ Lambda execution role ready"
echo "✅ AWS configuration verified"
echo ""
echo "📋 Next Steps:"
echo "1. Copy backend/env.template to backend/.env"
echo "2. Add your AWS credentials to .env"
echo "3. Install Python dependencies: pip install -r backend/requirements.txt"
echo "4. Run the backend: cd backend && python main.py"
echo "5. Install frontend dependencies: cd frontend && npm install"
echo "6. Run the frontend: npm start"
echo ""
echo "📖 For detailed instructions, see docs/AWS_SETUP_GUIDE.md"
echo ""
echo "🚀 Ready to deploy Lambda? See scripts/deploy_lambda.sh"

