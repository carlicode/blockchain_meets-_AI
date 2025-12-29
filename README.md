# 🔗 Blockchain meets AI: Vibe Coding + Web3

> **Natural language crypto alerts powered by Amazon Bedrock and Web3 APIs**

A complete MVP demonstrating how AI agents can bridge the gap between natural language and blockchain data. Built for the **Bolivia Blockchain Conference 2025**.

---

## 🎯 What Is This?

Imagine being able to create crypto price alerts just by saying what you want:

- 💬 "Alert me when Bitcoin hits $50,000"
- 💬 "Tell me if Ethereum moves 10% in 1 hour"
- 💬 "Notify me when Solana drops below $100"

No complex UIs, no technical jargon - just **vibe coding**. This project shows how AI (Amazon Bedrock/Claude) can parse natural language into structured configurations that real infrastructure can act on.

### ✨ Features

- 🤖 **Natural Language Processing**: Powered by Amazon Bedrock (Claude 3 Haiku)
- 📊 **Real-Time Crypto Prices**: Live data from CoinGecko API with retry logic and caching
- 🔔 **Smart Alerts**: Price thresholds and percentage move monitoring
- 🔊 **Audio Notifications**: Sound alerts when triggers fire (perfect for demos!)
- 💬 **Bilingual Chat**: Full Spanish interface with AI that understands and responds in Spanish
- ⚡ **Serverless Architecture**: Auto-scaling with AWS Lambda + DynamoDB
- 🎨 **Clean UI**: Modern React dashboard with chat widget (auto-refresh every 15s)
- 🔄 **Automated Monitoring**: Lambda checks alerts every 5 minutes
- 💰 **Cost-Effective**: Runs on AWS free tier (~$0-10/month)
- 📊 **Q&A Capability**: Chat can answer questions about existing alerts and events

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      USER'S BROWSER                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  React Frontend (S3 + CloudFront)                    │   │
│  │  • Chat Widget                                       │   │
│  │  • Dashboard (prices + alerts)                      │   │
│  └───────────┬──────────────────────┬───────────────────┘   │
└──────────────┼──────────────────────┼──────────────────────┘
               │                      │
               │ HTTPS                │ HTTPS
               ▼                      ▼
      ┌────────────────┐     ┌────────────────┐
      │  API Gateway   │     │  API Gateway   │
      │  /chat         │     │  /dashboard    │
      └───────┬────────┘     └───────┬────────┘
              │                      │
              ▼                      ▼
      ┌────────────────┐     ┌─────────────────┐
      │  Lambda:       │     │  Lambda:        │
      │  ChatHandler   │     │  DashboardAPI   │
      │  ↓             │     │  ↓              │
      │  Bedrock       │     │  DynamoDB       │
      └───────┬────────┘     └─────────────────┘
              │
              ▼
      ┌─────────────────────────────────────┐
      │      Amazon Bedrock                 │
      │  (Claude for NLP)                   │
      └─────────────────────────────────────┘
              │
              ▼
      ┌─────────────────────────────────────┐
      │         DynamoDB                    │
      │  • Alerts                           │
      │  • AlertEvents                      │
      │  • Prices (cached)                  │
      └──────┬──────────────────────────────┘
             ▲
             │
      ┌──────┴───────┐
      │  Lambda:     │ ◄─── EventBridge (Every 5 min)
      │  Monitor     │
      │  ↓           │
      │  CoinGecko   │
      └──────────────┘
```

### How It Works

1. **User types vibe** → Frontend → Chat API → Bedrock
2. **Bedrock returns structured JSON** → Lambda saves to DynamoDB
3. **Every 5 minutes**: Monitor Lambda fetches prices → checks alerts → logs events
4. **Dashboard shows** latest prices + active alerts + recent triggers

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+ and pip
- Node.js 16+ and npm
- AWS Account with CLI configured
- ~30 minutes

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/blockchain_meets_AI.git
cd blockchain_meets_AI
```

### 2. Set Up AWS

Follow the detailed guide: **[docs/AWS_SETUP_GUIDE.md](docs/AWS_SETUP_GUIDE.md)**

Quick version:
```bash
# Run the automated setup script
./scripts/setup_aws.sh
```

This creates:
- 3 DynamoDB tables
- Lambda execution role
- Verifies Bedrock access

### 3. Configure Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp env.template .env
# Edit .env with your AWS credentials
```

Your `.env` should look like:
```bash
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
AWS_REGION=us-east-1
ALERTS_TABLE=BlockchainAI-Alerts
EVENTS_TABLE=BlockchainAI-AlertEvents
PRICES_TABLE=BlockchainAI-Prices
```

### 4. Run Backend Locally

```bash
python main.py
```

You should see:
```
🚀 Starting Blockchain AI MVP Backend...
📡 API will be available at: http://localhost:8000
```

Test it:
```bash
curl http://localhost:8000/health
```

### 5. Set Up Frontend

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will open at `http://localhost:3000`

### 6. Test the System

1. Open `http://localhost:3000`
2. Click the chat widget (💬 button, bottom-right)
3. Type in Spanish: "Avísame cuando Bitcoin supere 98,350" or "Crea una alerta si ETH se mueve 0.5% en 15 minutos"
4. See the alert appear in the dashboard!
5. Ask questions: "¿Cuántas alertas tengo activas?" or "¿Qué alertas se dispararon recientemente?"

---

## 🧪 Testing

### Test Backend Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Create alert via chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Alert me when BTC hits 50000"}'

# Get dashboard data
curl http://localhost:8000/dashboard
```

### Test Individual Modules

```bash
cd backend

# Test crypto API
python crypto_api.py

# Test DynamoDB utils
python db_utils.py

# Test Bedrock client
python bedrock_client.py
```

### Test Lambda Locally

```bash
cd backend
python lambda_alert_monitor.py
```

---

## 📦 Deployment to AWS

### Deploy Lambda Function

```bash
./scripts/deploy_lambda.sh
```

This will:
- Package Lambda with dependencies
- Create/update Lambda function
- Set up EventBridge schedule (every 5 minutes)

### Deploy Frontend to S3

```bash
cd frontend
npm run build

# Create S3 bucket (replace with unique name)
aws s3 mb s3://blockchain-ai-mvp-frontend-YOUR-UNIQUE-ID

# Enable static website hosting
aws s3 website s3://blockchain-ai-mvp-frontend-YOUR-UNIQUE-ID \
  --index-document index.html

# Upload files
aws s3 sync build/ s3://blockchain-ai-mvp-frontend-YOUR-UNIQUE-ID --acl public-read
```

Your site will be live at:
```
http://blockchain-ai-mvp-frontend-YOUR-UNIQUE-ID.s3-website-us-east-1.amazonaws.com
```

---

## 📚 Documentation

- **[AWS Setup Guide](docs/AWS_SETUP_GUIDE.md)** - Detailed AWS configuration walkthrough
- **[Demo Script](docs/DEMO_SCRIPT.md)** - Conference presentation guide with example flows
- **[Presentation](presentation/)** - Quarto slides for the conference talk
- **[API Documentation](http://localhost:8000/docs)** - Interactive API docs (when backend is running)

---

## 💡 Example Use Cases

### Simple Price Alert (Spanish)
```
Usuario: "Avísame cuando Bitcoin supere 98,350"
AI: ✅ ¡Alerta creada! Te notificaré cuando Bitcoin (BTC) cruce por encima de $98,350.00
```

### Percentage Move Alert (Spanish)
```
Usuario: "Crea una alerta si ETH se mueve 0.5% en 15 minutos"
AI: ✅ ¡Alerta creada! Te notificaré si Ethereum (ETH) se mueve 0.5% dentro de 15 minutos
```

### Drop Below Alert (Spanish)
```
Usuario: "Notifícame si Solana cae por debajo de 144.80"
AI: ✅ ¡Alerta creada! Te notificaré cuando Solana (SOL) cruce por debajo de $144.80
```

### Q&A Examples (Spanish)
```
Usuario: "¿Cuántas alertas tengo activas?"
AI: Tienes 3 alertas activas: una para Bitcoin, una para Ethereum y una para Solana.

Usuario: "¿Qué alertas se dispararon recientemente?"
AI: Se dispararon 2 alertas en la última hora: Bitcoin superó $98,350 y ETH cayó 0.6%.
```

---

## 🛠️ Tech Stack

### Frontend
- **React 18** - UI framework
- **Axios** - HTTP client
- **CSS3** - Modern styling with gradients
- **Audio API** - Sound notifications for triggered alerts

### Backend
- **FastAPI** - Python web framework
- **Boto3** - AWS SDK for Python
- **Requests** - HTTP library for API calls

### AWS Services
- **Amazon Bedrock** - Managed AI/LLM service (Claude 3 Haiku)
- **DynamoDB** - Serverless NoSQL database
- **Lambda** - Serverless compute
- **EventBridge** - Scheduled event triggers
- **API Gateway** - API management (optional)
- **S3 + CloudFront** - Static website hosting

### External APIs
- **CoinGecko API** - Free crypto price data (no API key required)

---

## 📊 Cost Breakdown

With AWS Free Tier, this project costs **~$0-10/month**:

| Service | Free Tier | Beyond Free Tier | MVP Usage | Cost |
|---------|-----------|------------------|-----------|------|
| Bedrock (Claude Haiku) | N/A | $0.00025/1K input tokens | ~10K tokens/day | ~$0.10/month |
| DynamoDB | 25 GB storage, 25 WCU, 25 RCU | $0.25/GB-month | < 1 GB | $0 |
| Lambda | 1M requests/month | $0.20/1M requests | ~8,640/month | $0 |
| S3 | 5 GB storage | $0.023/GB | < 1 GB | $0 |
| CoinGecko | 50 calls/min | Paid tiers available | ~288/day | $0 |

**Estimated total: $0.10 - $5/month** (mostly Bedrock usage)

---

## 🔒 Security Best Practices

### ⚠️ IMPORTANT

- **Never commit `.env` files** to Git (already in `.gitignore`)
- **Use IAM roles** instead of access keys when running on AWS
- **Enable MFA** on your AWS account
- **Limit IAM permissions** to least privilege needed
- **Monitor CloudWatch logs** for suspicious activity
- **This is educational only** - not for production trading

### For Production

If you want to deploy this for real users:
1. Add user authentication (Cognito)
2. Implement rate limiting
3. Add input validation and sanitization
4. Use AWS Secrets Manager for credentials
5. Set up CloudWatch alarms
6. Enable AWS WAF for API Gateway
7. Add proper error handling and logging

---

## 🎤 Conference Demo Tips

See **[docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)** for a complete presentation guide including:
- Pre-demo checklist
- Example prompts to show
- Anticipated Q&A
- Emergency backup plans
- Timing breakdown

### Quick Demo Flow

1. **Show the problem** - Complex trading UIs
2. **Live demo** - Create 3 alerts via chat
3. **Show architecture** - Explain the stack
4. **Code walkthrough** - Bedrock integration
5. **Real-world applications** - Future possibilities
6. **Q&A** - Engage the audience

---

## 🤝 Contributing

This is an educational demo project. Contributions welcome!

### Ideas for Improvements

- [x] Multi-language support (Spanish interface ✅)
- [x] Audio notifications for alerts ✅
- [x] Q&A capability in chat ✅
- [ ] Add more blockchains (Polygon, Avalanche, etc.)
- [ ] Historical price charts with Chart.js/Recharts
- [ ] SMS/Email notifications via SNS/SES
- [ ] User authentication and personal dashboards
- [ ] Multi-agent orchestration (one agent monitors, another analyzes trends)
- [ ] Gas fee monitoring for Ethereum
- [ ] DeFi protocol monitoring (Uniswap pools, Aave rates)
- [ ] Voice input (Alexa/Google Home integration)

### How to Contribute

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check AWS credentials
aws sts get-caller-identity
```

### "Access Denied" errors

- Verify IAM permissions in AWS Console
- Check that Bedrock model access is granted
- Ensure DynamoDB tables exist in correct region

### Frontend can't reach backend

- Check backend is running: `curl http://localhost:8000/health`
- Verify CORS is enabled in `main.py`
- Check browser console for errors
- Update `frontend/src/config.js` with correct API URL

### Bedrock errors

- Confirm model access is granted in AWS Console
- Check region is `us-east-1`
- Verify IAM user has `BedrockInvokePolicy` attached

### CoinGecko rate limiting (429 errors)

- The system automatically retries with exponential backoff (up to 4 attempts)
- Falls back to cached prices in DynamoDB if API is unavailable
- Reduce dashboard refresh frequency if hitting limits
- Wait a few minutes between manual API tests

### Lambda not triggering

- Check EventBridge rule is enabled
- View CloudWatch logs: 
  ```bash
  aws logs tail /aws/lambda/BlockchainAI-AlertMonitor --follow
  ```
- Verify Lambda has DynamoDB permissions

---

## 📖 Learning Resources

### AWS
- [Amazon Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [DynamoDB Developer Guide](https://docs.aws.amazon.com/dynamodb/)
- [Lambda Developer Guide](https://docs.aws.amazon.com/lambda/)

### Web3
- [CoinGecko API Docs](https://www.coingecko.com/en/api)
- [Blockchain Basics](https://www.blockchain.com/learning-portal)

### AI/ML
- [Anthropic Claude Documentation](https://docs.anthropic.com/)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)

---

## 📜 License

MIT License - See [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Bolivia Blockchain Conference 2025** for the opportunity
- **Amazon Web Services** for Bedrock and serverless infrastructure
- **Anthropic** for Claude AI
- **CoinGecko** for free crypto data API
- The open-source community

---

## 📧 Contact

**Carli** - Conference Speaker

- Conference: Bolivia Blockchain Conference 2025
- Talk: "Blockchain meets AI: Vibe Coding + Web3"
- GitHub: [@yourusername](https://github.com/yourusername)

---

## ⚠️ Disclaimer

**This project is for educational purposes only.**

- Not financial advice
- Not for production trading
- No warranties or guarantees
- Use at your own risk
- Always do your own research (DYOR)

Cryptocurrency investments are risky. This tool helps you monitor prices but does not make trading decisions for you.

---

## 🚀 Ready to Get Started?

1. ⭐ Star this repo
2. 📖 Read the [AWS Setup Guide](docs/AWS_SETUP_GUIDE.md)
3. 💻 Clone and run locally
4. 🎤 Give an awesome conference talk!

**Let's bridge AI and Web3 together!** 🔗🤖

---

*Built with ❤️ for the blockchain and AI communities*
