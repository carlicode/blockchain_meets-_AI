# AWS Setup Guide - Step by Step

This guide will walk you through setting up AWS from scratch for the Blockchain AI MVP project.

## 📋 Prerequisites

- AWS Account (if you don't have one, create at aws.amazon.com)
- Credit card for AWS verification (we'll use free tier services)
- Terminal/Command line access
- About 30-45 minutes

---

## Part 1: AWS Account & IAM Setup

### Step 1.1: Sign in to AWS Console

1. Go to https://console.aws.amazon.com
2. Sign in with your root account
3. **IMPORTANT**: Select region **US East (N. Virginia) us-east-1** in the top-right dropdown
   - Why? Bedrock has best model availability here

### Step 1.2: Create IAM User for Development

**Why?** Never use your root account for development - it's a security risk.

1. In the AWS Console search bar (top), type **IAM** and press Enter
2. Click **Users** in the left sidebar
3. Click **Create user** (orange button)
4. **User name**: `blockchain-ai-dev`
5. Check ✅ **"Provide user access to the AWS Management Console"** (optional but useful)
6. Choose **"I want to create an IAM user"**
7. Click **Next**

### Step 1.3: Attach Permissions

1. Select **"Attach policies directly"**
2. Search and check these managed policies:
   - ✅ `AmazonDynamoDBFullAccess`
   - ✅ `AWSLambda_FullAccess`
   - ✅ `AmazonAPIGatewayAdministrator`
   - ✅ `AmazonS3FullAccess`
   - ✅ `CloudWatchLogsFullAccess`
   - ✅ `AmazonEventBridgeFullAccess`
   - ✅ `IAMFullAccess` (needed to create Lambda execution roles)

3. Click **Next**
4. Review and click **Create user**

### Step 1.4: Create Access Keys

1. Click on the user you just created (`blockchain-ai-dev`)
2. Go to **"Security credentials"** tab
3. Scroll down to **"Access keys"** section
4. Click **"Create access key"**
5. Select **"Local code"** as the use case
6. Check the confirmation checkbox
7. Click **Next**, then **Create access key**
8. **⚠️ CRITICAL**: 
   - **Download the CSV** or copy both keys to a safe place
   - `Access Key ID`: starts with `AKIA...`
   - `Secret Access Key`: long random string
   - **You won't be able to see the secret again!**

### Step 1.5: Add Bedrock Permissions (Custom Policy)

Bedrock needs special permissions not included in standard policies.

1. Still in IAM, go to **Policies** in the left sidebar
2. Click **Create policy**
3. Click the **JSON** tab
4. Paste this policy:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "BedrockInvoke",
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream",
                "bedrock:ListFoundationModels",
                "bedrock:GetFoundationModel"
            ],
            "Resource": "*"
        }
    ]
}
```

5. Click **Next**
6. **Policy name**: `BedrockInvokePolicy`
7. **Description**: "Allows invoking Bedrock foundation models"
8. Click **Create policy**

9. Go back to **Users** → **blockchain-ai-dev**
10. Click **Add permissions** → **Attach policies directly**
11. Search for `BedrockInvokePolicy`
12. Check it and click **Add permissions**

---

## Part 2: Enable Amazon Bedrock

### Step 2.1: Access Bedrock Console

1. In the AWS Console search bar, type **Bedrock**
2. Click **Amazon Bedrock**
3. Make sure you're still in **us-east-1** region (top-right)

### Step 2.2: Request Model Access

1. In the left sidebar, click **Model access**
2. Click **Manage model access** (orange button, top-right)
3. Find and check these models:
   - ✅ **Claude 3 Haiku** (by Anthropic)
   - ✅ **Claude 3.5 Sonnet** (optional, for better quality)
4. Scroll to the bottom
5. Click **Request model access**
6. Wait 1-2 minutes (usually instant)
7. Refresh the page - status should show **"Access granted"** with green checkmarks

### Step 2.3: Test Model Access

```bash
aws bedrock list-foundation-models --region us-east-1
```

You should see a JSON list of available models. If you get an error, go back and check the IAM permissions.

---

## Part 3: Configure AWS CLI Locally

### Step 3.1: Install AWS CLI

**On Mac:**
```bash
brew install awscli
```

**On Linux:**
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

**Verify installation:**
```bash
aws --version
```

### Step 3.2: Configure Credentials

```bash
aws configure
```

Enter your credentials:
```
AWS Access Key ID [None]: <paste your Access Key ID>
AWS Secret Access Key [None]: <paste your Secret Access Key>
Default region name [None]: us-east-1
Default output format [None]: json
```

### Step 3.3: Verify Setup

```bash
aws sts get-caller-identity
```

You should see output like:
```json
{
    "UserId": "AIDAI...",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/blockchain-ai-dev"
}
```

✅ **Success!** Your AWS CLI is configured.

---

## Part 4: Create DynamoDB Tables

### Step 4.1: Create Tables via Console

1. In AWS Console, search for **DynamoDB**
2. Click **Create table**

**Table 1: Alerts**
- **Table name**: `BlockchainAI-Alerts`
- **Partition key**: `alertId` (String)
- **Table settings**: Default settings (DynamoDB Standard)
- Click **Create table**

**Table 2: AlertEvents**
- Click **Create table** again
- **Table name**: `BlockchainAI-AlertEvents`
- **Partition key**: `eventId` (String)
- Click **Create table**

**Table 3: Prices**
- Click **Create table** again
- **Table name**: `BlockchainAI-Prices`
- **Partition key**: `asset` (String)
- Click **Create table**

Wait ~30 seconds for all tables to become **Active**.

### Step 4.2: Verify Tables

```bash
aws dynamodb list-tables --region us-east-1
```

You should see all three tables listed.

---

## Part 5: Create Lambda Execution Role

Lambdas need permission to access DynamoDB and CloudWatch Logs.

### Step 5.1: Create IAM Role

1. Go to **IAM** → **Roles** → **Create role**
2. **Trusted entity type**: AWS service
3. **Use case**: Lambda
4. Click **Next**
5. Attach these policies:
   - ✅ `AmazonDynamoDBFullAccess`
   - ✅ `CloudWatchLogsFullAccess`
   - Add the `BedrockInvokePolicy` we created earlier
6. Click **Next**
7. **Role name**: `BlockchainAI-LambdaExecutionRole`
8. Click **Create role**

Copy the **Role ARN** (looks like: `arn:aws:iam::123456789012:role/BlockchainAI-LambdaExecutionRole`)
You'll need this when deploying Lambdas.

---

## Part 6: Deploy Lambda Functions

### Step 6.1: Package Lambda Dependencies

From the `backend/` directory:

```bash
cd backend

# Create deployment package for Alert Monitor
mkdir -p lambda_package
pip install -r requirements.txt -t lambda_package/
cp lambda_alert_monitor.py lambda_package/
cp crypto_api.py lambda_package/
cp db_utils.py lambda_package/
cp config.py lambda_package/

cd lambda_package
zip -r ../alert_monitor.zip .
cd ..
```

### Step 6.2: Create Alert Monitor Lambda

1. Go to **AWS Lambda** console
2. Click **Create function**
3. **Function name**: `BlockchainAI-AlertMonitor`
4. **Runtime**: Python 3.11
5. **Architecture**: x86_64
6. **Permissions**: 
   - Change default execution role
   - Use existing role: `BlockchainAI-LambdaExecutionRole`
7. Click **Create function**

### Step 6.3: Upload Lambda Code

1. In the Lambda function page, go to **Code** tab
2. Click **Upload from** → **.zip file**
3. Upload `alert_monitor.zip`
4. Click **Save**

### Step 6.4: Configure Lambda Environment

1. Go to **Configuration** tab → **Environment variables**
2. Click **Edit** → **Add environment variable**
3. Add these variables:
   - `AWS_REGION`: `us-east-1`
   - `ALERTS_TABLE`: `BlockchainAI-Alerts`
   - `EVENTS_TABLE`: `BlockchainAI-AlertEvents`
   - `PRICES_TABLE`: `BlockchainAI-Prices`
4. Click **Save**

### Step 6.5: Configure Lambda Settings

1. Go to **Configuration** → **General configuration**
2. Click **Edit**
3. **Timeout**: `1 min`
4. **Memory**: `512 MB`
5. Click **Save**

### Step 6.6: Test Lambda

1. Go to **Test** tab
2. **Event name**: `TestEvent`
3. Keep default test event template (empty `{}`)
4. Click **Save**
5. Click **Test**
6. Check logs - you should see "No active alerts to check" or similar

✅ **Lambda is working!**

---

## Part 7: Create EventBridge Schedule

This makes the Lambda run every 5 minutes automatically.

### Step 7.1: Create EventBridge Rule

1. Go to **EventBridge** console
2. Click **Rules** → **Create rule**
3. **Name**: `BlockchainAI-AlertCheck-Every5Minutes`
4. **Event bus**: default
5. **Rule type**: Schedule
6. Click **Next**

### Step 7.2: Define Schedule

1. **Schedule pattern**: Rate-based schedule
2. **Rate expression**: `5` minutes
3. Click **Next**

### Step 7.3: Select Target

1. **Target type**: AWS service
2. **Select a target**: Lambda function
3. **Function**: `BlockchainAI-AlertMonitor`
4. Click **Next**
5. Click **Next** again (skip optional settings)
6. Click **Create rule**

✅ **Your Lambda will now run every 5 minutes!**

---

## Part 8: Deploy Backend API (Lambda + API Gateway)

There are two main options for deploying the FastAPI backend:

### Option A: Local Development (Easiest for MVP)

Keep the backend running locally and use ngrok or similar for public access during the demo.

```bash
# In backend/ directory
source venv/bin/activate
python main.py
```

Then use ngrok:
```bash
ngrok http 8000
```

Copy the ngrok URL and use it in your frontend config.

### Option B: AWS Lambda + API Gateway (Production)

Use AWS SAM or Serverless Framework to deploy FastAPI as Lambda. This is more complex but proper for production.

**We recommend Option A for the conference demo!**

---

## Part 9: Deploy Frontend to S3 + CloudFront

### Step 9.1: Build Frontend

```bash
cd frontend
npm install
npm run build
```

### Step 9.2: Create S3 Bucket

1. Go to **S3** console
2. Click **Create bucket**
3. **Bucket name**: `blockchain-ai-mvp-frontend` (must be globally unique - add random numbers if taken)
4. **Region**: us-east-1
5. **Block all public access**: ❌ UNCHECK this (we want public website)
6. Check "I acknowledge that the current settings might result in this bucket and the objects within becoming public"
7. Click **Create bucket**

### Step 9.3: Upload Build Files

```bash
cd frontend/build
aws s3 sync . s3://blockchain-ai-mvp-frontend --acl public-read
```

### Step 9.4: Enable Static Website Hosting

1. Go to your bucket in S3 console
2. Click **Properties** tab
3. Scroll to **Static website hosting**
4. Click **Edit**
5. Select **Enable**
6. **Index document**: `index.html`
7. **Error document**: `index.html`
8. Click **Save changes**
9. Copy the **Bucket website endpoint** URL

✅ **Your frontend is live!**

---

## Part 10: Final Configuration

### Step 10.1: Update Frontend API URL

If using ngrok or deployed API:

1. Create `frontend/.env`:
```
REACT_APP_API_URL=https://your-api-url-here
```

2. Rebuild and redeploy:
```bash
npm run build
aws s3 sync build/ s3://blockchain-ai-mvp-frontend --acl public-read
```

---

## 🎉 You're Done!

Your complete system is now deployed:
- ✅ Bedrock configured for AI parsing
- ✅ DynamoDB tables for storage
- ✅ Lambda monitoring alerts every 5 minutes
- ✅ Frontend hosted on S3
- ✅ Backend API running

## 🧪 Testing the System

1. Open your S3 website URL
2. Type in chat: "Alert me when Bitcoin hits 40000"
3. Check DynamoDB → BlockchainAI-Alerts table - your alert should be there
4. Wait 5 minutes - the Lambda will check it
5. If BTC price is above 40k, you'll see a triggered event in the dashboard

## 🚨 Troubleshooting

**Issue**: "Access Denied" errors
- Check IAM permissions
- Verify Lambda execution role has DynamoDB access

**Issue**: Bedrock not working
- Verify model access is granted
- Check region is us-east-1

**Issue**: Lambda not triggering
- Check EventBridge rule is enabled
- Check Lambda CloudWatch logs for errors

**Issue**: Frontend can't reach backend
- Check API URL in frontend config
- Verify CORS is enabled in backend
- Check network tab in browser DevTools

---

## 💰 Cost Estimate

With free tier, this project should cost nearly **$0** for demo purposes:
- Bedrock: ~$0.01 per demo (very cheap for Haiku)
- DynamoDB: Free tier covers demo usage
- Lambda: First 1M requests free
- S3: Free tier covers frontend hosting
- CoinGecko API: Free tier (50 calls/minute)

**Estimated monthly cost if running continuously**: ~$5-10

**Pro tip**: Delete resources after the conference to avoid any charges!

---

## 🧹 Cleanup (After Conference)

To avoid any charges, delete these resources:

1. **DynamoDB**: Delete all 3 tables
2. **Lambda**: Delete function
3. **EventBridge**: Delete rule
4. **S3**: Empty bucket, then delete it
5. **IAM**: Delete user and role
6. **Bedrock**: Model access remains, no cost when not used

```bash
# Quick cleanup commands
aws dynamodb delete-table --table-name BlockchainAI-Alerts
aws dynamodb delete-table --table-name BlockchainAI-AlertEvents
aws dynamodb delete-table --table-name BlockchainAI-Prices
aws lambda delete-function --function-name BlockchainAI-AlertMonitor
aws events remove-targets --rule BlockchainAI-AlertCheck-Every5Minutes --ids "1"
aws events delete-rule --name BlockchainAI-AlertCheck-Every5Minutes
```

