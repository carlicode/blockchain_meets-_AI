# Conference Demo Script

## 🎤 Presentation Flow for "Blockchain meets AI: Vibe Coding + Web3"

### Pre-Demo Checklist ✅

**15 minutes before talk:**
- [ ] Backend running locally: `cd backend && python main.py`
- [ ] Frontend open in browser (localhost:3000 or S3 URL)
- [ ] AWS Console open (DynamoDB table view for live updates)
- [ ] CoinGecko API working (check prices are loading)
- [ ] Chat widget is visible and responsive

**Optional:**
- [ ] Have a second screen showing CloudWatch logs (live Lambda execution)
- [ ] Pre-create 1-2 alerts so the dashboard isn't empty

---

## 🎬 Act 1: The Problem (2 minutes)

**You Say:**
> "Traders and crypto enthusiasts face a constant challenge: monitoring prices 24/7. Traditional alert systems require clicking through complex UIs, setting up technical indicators, and configuring obscure parameters. What if you could just... *vibe* your way to alerts? What if you could say 'Hey, tell me when Bitcoin hits 50k' and it just *works*?"

**Show on screen:** 
- A screenshot of a complex trading platform (optional)
- Then switch to your clean, simple app

---

## 🎬 Act 2: The Magic - Live Demo (8-10 minutes)

### Demo Flow 1: Simple Price Alert

**You Say:**
> "Watch this. I'll talk to my AI assistant like a normal person."

**Type in chat:**
```
Alert me when Bitcoin hits 45000
```

**What happens:**
1. AI responds: ✅ "Alert created! I'll notify you when Bitcoin (BTC) goes above $45,000"
2. Show the dashboard refreshes
3. New alert appears in "Active Alerts" section
4. Point out the clean UI

**You Say:**
> "Behind the scenes, here's what just happened:"
> 1. My message went to Amazon Bedrock - AWS's managed AI service
> 2. Claude (the AI) understood my intent and structured it
> 3. Saved to DynamoDB - a serverless database
> 4. A Lambda function will check this every 5 minutes automatically

**Show (optional):**
- Switch to DynamoDB console
- Show the alert record in the table
- Point out the JSON structure

### Demo Flow 2: Percentage Move Alert

**You Say:**
> "Let's try something more complex - percentage moves."

**Type in chat:**
```
Tell me if Ethereum moves 10% in 1 hour
```

**What happens:**
1. AI responds with confirmation
2. Show that it captured the baseline price
3. Explain: "The system just grabbed ETH's current price and will compare it every 5 minutes"

### Demo Flow 3: Another Asset

**You Say:**
> "One more - let's monitor Solana."

**Type in chat:**
```
Notify me if SOL drops below 100
```

**Point out:**
- AI understood "SOL" = Solana
- Different type of alert (below vs above)
- Show all 3 alerts now active in the dashboard

### Demo Flow 4: Show Triggered Alert (If Possible)

**If you have a pre-created alert that should trigger:**

**You Say:**
> "Look at the 'Recent Triggers' section. This alert triggered 10 minutes ago when Bitcoin moved past my threshold. This is what you'd see in real-time."

**Point out:**
- The red alert card
- Current price shown
- Time stamp

### Demo Flow 5: Delete an Alert

**You Say:**
> "Changed your mind? Just delete it."

- Click the trash icon on one alert
- Show it disappears
- Mention: "All managed through simple interactions"

---

## 🎬 Act 3: The Architecture (5 minutes)

**Show architecture diagram** (you can draw this or use the text diagram from README)

**You Say:**
> "Here's what makes this possible - a modern AI + Web3 stack:"

**Walk through each component:**

1. **Frontend**: "React app - clean, simple, mobile-friendly"
2. **Amazon Bedrock**: "Managed AI service. No training required, just prompt engineering"
3. **DynamoDB**: "Serverless database - scales automatically, pay only for what you use"
4. **Lambda + EventBridge**: "This Lambda function wakes up every 5 minutes, checks all alerts, and calls CoinGecko's API"
5. **CoinGecko API**: "Free crypto data API - real prices, real-time"

**Key Points to Emphasize:**
- ✅ **No servers to manage** - everything is serverless
- ✅ **Educational only** - not giving financial advice
- ✅ **Natural language** - no technical jargon needed
- ✅ **Open source** - entire codebase available
- ✅ **Cheap to run** - under $10/month

---

## 🎬 Act 4: The Code (3 minutes)

**You Say:**
> "Let me show you how simple the code is."

**Open your editor** (have these files pre-opened in tabs):

### Show 1: Bedrock Integration (`bedrock_client.py`)

```python
# Point to this section
def parse_alert_intent(self, user_message: str) -> Dict:
    prompt = f"""Extract structured alert config from: "{user_message}"
    
    Return JSON with: type, asset, condition...
    """
    
    response = self.client.invoke_model(
        modelId='anthropic.claude-3-haiku-20240307-v1:0',
        body=json.dumps(request_body)
    )
```

**You Say:**
> "That's it. One API call to Bedrock, Claude does the heavy lifting."

### Show 2: Lambda Monitor (`lambda_alert_monitor.py`)

```python
# Point to this section
def lambda_handler(event, context):
    # Get all active alerts
    alerts = get_all_active_alerts()
    
    # Check each one
    for alert in alerts:
        current_price = get_current_price(alert['asset'])
        if should_trigger(alert, current_price):
            save_alert_event(...)
```

**You Say:**
> "The monitor is also simple: fetch alerts, fetch prices, compare, save events. That's it."

---

## 🎬 Act 5: Real-World Applications (2 minutes)

**You Say:**
> "This is a demo, but imagine expanding this:"

1. **Trading Teams**: "Natural language risk alerts"
2. **DeFi Protocols**: "Monitor gas fees, liquidity pools"
3. **NFT Projects**: "Track floor prices, volume spikes"
4. **DAO Governance**: "Alert when proposals need votes"
5. **Multi-Agent Systems**: "One agent monitors, another executes, another reports"

**Show enthusiasm:**
> "The bridge between AI and Web3 is just getting started. We're moving from 'coding' to 'vibing' - describing what we want in natural language and letting AI handle the complexity."

---

## 🎬 Act 6: Q&A Prep (2 minutes)

**You Say:**
> "I'm open to questions! I also have the full codebase and deployment guide on GitHub if you want to build your own version."

**Show GitHub repo** (or mention it's coming)

---

## 🤔 Anticipated Questions & Answers

### Q: "Is this giving financial advice?"
**A:** "Absolutely not. This is educational only. It's a monitoring tool, not a trading bot. It doesn't execute trades or make recommendations."

### Q: "What if Bedrock goes down?"
**A:** "Great question! In production, I'd add a fallback to a local model or a simple rule-based parser. For this demo, Bedrock has 99.9% uptime SLA."

### Q: "How much does this cost?"
**A:** "With free tiers, basically nothing for demo use. If running continuously, maybe $5-10/month. Bedrock Claude Haiku is incredibly cheap - fractions of a cent per call."

### Q: "Can it handle thousands of users?"
**A:** "In this form, no - it's a MVP. But DynamoDB and Lambda scale automatically, so with some tweaks (user auth, rate limiting, caching), absolutely yes."

### Q: "Why not use ChatGPT API?"
**A:** "Good question! Bedrock is AWS-native, so it integrates seamlessly with IAM, VPC, compliance requirements. Plus, you get access to multiple models (Claude, Titan, Llama). For enterprises, this matters."

### Q: "Can you add more blockchains?"
**A:** "Yes! Just add more API integrations. CoinGecko supports 10,000+ coins. I focused on BTC/ETH/SOL for simplicity, but expanding is trivial."

### Q: "What about real-time notifications?"
**A:** "Great extension! I'd add SNS (SMS) or SES (email) to the Lambda. Or integrate with Telegram/Discord bots. The trigger logic is already there."

### Q: "Is the code open source?"
**A:** "Yes! Everything is on GitHub with a full deployment guide. You can have this running in about an hour."

---

## 🎁 Bonus: Live Coding (If Time Permits)

**If you have extra time:**

**You Say:**
> "Want to see how easy it is to add a new feature? Let me add support for another coin."

**Live edit `config.py`:**
```python
ASSET_MAP = {
    # ... existing ...
    "cardano": "cardano",
    "ada": "cardano"
}
```

**Restart backend**

**Type in chat:**
```
Alert me when Cardano hits $1
```

**Show it works!**

---

## 📸 Screenshot Opportunities

Make sure to capture:
1. Chat interaction with AI response
2. Dashboard with multiple alerts
3. Triggered alert in "Recent Triggers"
4. DynamoDB console showing data
5. CloudWatch logs showing Lambda execution (optional)

These make great slides/social media content post-talk!

---

## 🎊 Closing Lines

**You Say:**
> "So that's it - blockchain meets AI. Natural language vibes turn into real infrastructure. No PhDs required, no complex setup. Just describe what you want, and let AI bridge the gap."
>
> "The future of Web3 isn't more complexity - it's more accessibility. And AI is the key."
>
> "Thank you! Let's chat more at the break, and feel free to grab the code on GitHub."

**Show final slide with:**
- Your contact info
- GitHub repo URL
- "Built with: AWS Bedrock, DynamoDB, Lambda, React"
- Conference hashtag

---

## 🚨 Emergency Backup Plans

### If Backend Fails:
- Have a screen recording ready
- Or use pre-populated screenshots
- Walk through the code instead

### If Live Demo Glitches:
- Have DynamoDB console open as proof of data
- Show CloudWatch logs as evidence of Lambda runs
- Emphasize "it worked 5 minutes ago" and show logs

### If Internet Dies:
- Frontend can run locally (localhost:3000)
- Backend can run locally
- Just won't have live price data (use cached)

---

## ⏱️ Timing Breakdown

- **Problem introduction**: 2 min
- **Live demo**: 10 min
- **Architecture walkthrough**: 5 min
- **Code deep dive**: 3 min
- **Real-world applications**: 2 min
- **Q&A**: 8 min
- **Total**: 30 minutes

Adjust based on your slot!

---

## 🔥 Pro Tips

1. **Smile and have fun** - enthusiasm is contagious
2. **Pause after each demo** - let the audience appreciate the magic
3. **Make eye contact** - don't just stare at your screen
4. **Explain acronyms** - not everyone knows DynamoDB, Lambda, etc.
5. **Show personality** - this is your vibe project, let your vibe show!

**Most importantly:** You got this! This project is genuinely cool, and the audience will love seeing AI + Web3 working together so seamlessly.

¡Buena suerte en Bolivia! 🇧🇴🚀

