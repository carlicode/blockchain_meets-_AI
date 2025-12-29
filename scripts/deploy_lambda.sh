#!/bin/bash

# Lambda Deployment Script for Alert Monitor
# This script packages and deploys the Lambda function

set -e  # Exit on error

echo "🚀 Deploying Alert Monitor Lambda"
echo "==================================="
echo ""

# Check prerequisites
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI not found. Please install it first."
    exit 1
fi

if ! command -v zip &> /dev/null; then
    echo "❌ zip command not found. Please install zip."
    exit 1
fi

# Configuration
FUNCTION_NAME="BlockchainAI-AlertMonitor"
RUNTIME="python3.11"
HANDLER="lambda_alert_monitor.lambda_handler"
ROLE_NAME="BlockchainAI-LambdaExecutionRole"
REGION=$(aws configure get region || echo "us-east-1")
TIMEOUT=60
MEMORY=512

echo "📋 Configuration:"
echo "   Function: $FUNCTION_NAME"
echo "   Runtime: $RUNTIME"
echo "   Region: $REGION"
echo ""

# Get role ARN
echo "🔐 Getting IAM role..."
ROLE_ARN=$(aws iam get-role --role-name "$ROLE_NAME" --query 'Role.Arn' --output text 2>/dev/null || echo "")

if [ -z "$ROLE_ARN" ]; then
    echo "❌ Lambda execution role not found: $ROLE_NAME"
    echo "   Please run scripts/setup_aws.sh first"
    exit 1
fi

echo "✅ Role found: $ROLE_ARN"
echo ""

# Change to backend directory
cd "$(dirname "$0")/../backend" || exit 1
echo "📂 Working directory: $(pwd)"
echo ""

# Create clean package directory
echo "📦 Creating deployment package..."
rm -rf lambda_package
mkdir -p lambda_package

# Install dependencies
echo "   Installing dependencies..."
pip install -q -r requirements.txt -t lambda_package/

# Copy Lambda function and dependencies
echo "   Copying Lambda code..."
cp lambda_alert_monitor.py lambda_package/
cp crypto_api.py lambda_package/
cp db_utils.py lambda_package/
cp config.py lambda_package/

# Create ZIP
echo "   Creating ZIP file..."
cd lambda_package
zip -q -r ../alert_monitor.zip .
cd ..

PACKAGE_SIZE=$(du -h alert_monitor.zip | cut -f1)
echo "✅ Package created: alert_monitor.zip ($PACKAGE_SIZE)"
echo ""

# Check if Lambda function exists
echo "🔍 Checking if Lambda function exists..."
if aws lambda get-function --function-name "$FUNCTION_NAME" --region "$REGION" &> /dev/null; then
    echo "📤 Function exists, updating code..."
    
    aws lambda update-function-code \
        --function-name "$FUNCTION_NAME" \
        --zip-file fileb://alert_monitor.zip \
        --region "$REGION" \
        &> /dev/null
    
    echo "✅ Lambda code updated"
    
    # Update configuration
    echo "⚙️  Updating configuration..."
    aws lambda update-function-configuration \
        --function-name "$FUNCTION_NAME" \
        --timeout "$TIMEOUT" \
        --memory-size "$MEMORY" \
        --environment "Variables={AWS_REGION=$REGION,ALERTS_TABLE=BlockchainAI-Alerts,EVENTS_TABLE=BlockchainAI-AlertEvents,PRICES_TABLE=BlockchainAI-Prices}" \
        --region "$REGION" \
        &> /dev/null
    
    echo "✅ Configuration updated"
else
    echo "🆕 Function doesn't exist, creating..."
    
    aws lambda create-function \
        --function-name "$FUNCTION_NAME" \
        --runtime "$RUNTIME" \
        --role "$ROLE_ARN" \
        --handler "$HANDLER" \
        --timeout "$TIMEOUT" \
        --memory-size "$MEMORY" \
        --zip-file fileb://alert_monitor.zip \
        --environment "Variables={AWS_REGION=$REGION,ALERTS_TABLE=BlockchainAI-Alerts,EVENTS_TABLE=BlockchainAI-AlertEvents,PRICES_TABLE=BlockchainAI-Prices}" \
        --region "$REGION" \
        &> /dev/null
    
    echo "✅ Lambda function created"
fi
echo ""

# Wait for Lambda to be ready
echo "⏳ Waiting for Lambda to be ready..."
aws lambda wait function-active --function-name "$FUNCTION_NAME" --region "$REGION"
echo "✅ Lambda is active"
echo ""

# Test Lambda
echo "🧪 Testing Lambda function..."
TEST_RESULT=$(aws lambda invoke \
    --function-name "$FUNCTION_NAME" \
    --region "$REGION" \
    /tmp/lambda-test-output.json \
    --log-type Tail \
    --query 'LogResult' \
    --output text | base64 -d 2>/dev/null || echo "")

if [ -f /tmp/lambda-test-output.json ]; then
    echo "✅ Lambda invoked successfully"
    echo ""
    echo "📄 Response:"
    cat /tmp/lambda-test-output.json | python3 -m json.tool 2>/dev/null || cat /tmp/lambda-test-output.json
    echo ""
    rm /tmp/lambda-test-output.json
else
    echo "⚠️  Lambda invoked but no output file"
fi
echo ""

# Create EventBridge rule if it doesn't exist
echo "⏰ Setting up EventBridge schedule..."
RULE_NAME="BlockchainAI-AlertCheck-Every5Minutes"

if aws events describe-rule --name "$RULE_NAME" --region "$REGION" &> /dev/null; then
    echo "✅ EventBridge rule already exists"
else
    echo "🆕 Creating EventBridge rule..."
    
    aws events put-rule \
        --name "$RULE_NAME" \
        --schedule-expression "rate(5 minutes)" \
        --state ENABLED \
        --region "$REGION" \
        &> /dev/null
    
    # Add Lambda as target
    LAMBDA_ARN=$(aws lambda get-function --function-name "$FUNCTION_NAME" --region "$REGION" --query 'Configuration.FunctionArn' --output text)
    
    aws events put-targets \
        --rule "$RULE_NAME" \
        --targets "Id=1,Arn=$LAMBDA_ARN" \
        --region "$REGION" \
        &> /dev/null
    
    # Grant EventBridge permission to invoke Lambda
    aws lambda add-permission \
        --function-name "$FUNCTION_NAME" \
        --statement-id "$RULE_NAME" \
        --action lambda:InvokeFunction \
        --principal events.amazonaws.com \
        --source-arn "arn:aws:events:$REGION:$(aws sts get-caller-identity --query Account --output text):rule/$RULE_NAME" \
        --region "$REGION" \
        &> /dev/null 2>&1 || true
    
    echo "✅ EventBridge rule created and configured"
fi
echo ""

# Cleanup
echo "🧹 Cleaning up..."
rm -rf lambda_package
rm alert_monitor.zip
echo "✅ Cleanup complete"
echo ""

# Summary
echo "🎉 Deployment Complete!"
echo "======================="
echo ""
echo "✅ Lambda function deployed: $FUNCTION_NAME"
echo "✅ EventBridge rule active: $RULE_NAME"
echo "✅ Schedule: Every 5 minutes"
echo ""
echo "📊 View logs:"
echo "   aws logs tail /aws/lambda/$FUNCTION_NAME --follow --region $REGION"
echo ""
echo "🔍 Check function details:"
echo "   https://console.aws.amazon.com/lambda/home?region=$REGION#/functions/$FUNCTION_NAME"
echo ""
echo "Your Lambda will now run every 5 minutes to check alerts! 🚀"

