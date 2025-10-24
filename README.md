# 📊 StockPulse India

AI-powered automation tool that delivers personalized Indian stock market news to your inbox every morning.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Features

- 📰 Aggregates news from top Indian financial sources (Economic Times, MoneyControl, LiveMint)
- 📊 Tracks NSE/BSE stocks in your portfolio
- 🤖 AI-powered categorization (Earnings, Deals, Market Movement, Regulatory)
- 📧 Beautiful HTML email digests
- ⏰ Automated daily delivery before market opens
- ⚙️ Easy portfolio management via CLI

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Gmail account (for sending emails)
- API Keys (free):
  - [NewsAPI](https://newsapi.org/) (100 requests/day free)
  - [Alpha Vantage](https://www.alphavantage.co/) (500 requests/day free)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/stockpulse-india.git
cd stockpulse-india
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run first time to create config:
```bash
python stockpulse.py list
```

4. Edit `config.json` with your API keys and preferences

5. Test it:
```bash
python stockpulse.py run
```

## 📖 Usage

### Basic Commands
```bash
# View your portfolio
python stockpulse.py list

# Add a stock
python stockpulse.py add TATAMOTORS NSE

# Remove a stock
python stockpulse.py remove WIPRO

# Change delivery time
python stockpulse.py time 08:00

# Run once immediately
python stockpulse.py run

# Start daily automation
python stockpulse.py start
```

### Configuration

Edit `config.json`:
```json
{
  "api_keys": {
    "newsapi": "your_newsapi_key",
    "alphavantage": "your_alphavantage_key"
  },
  "portfolio": [
    {"symbol": "RELIANCE", "exchange": "NSE"},
    {"symbol": "TCS", "exchange": "NSE"}
  ],
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your_email@gmail.com",
    "sender_password": "your_app_password",
    "recipient_email": "recipient@gmail.com"
  },
  "delivery_time": "07:00"
}
```

## 🎨 Sample Output

You'll receive a beautiful HTML email digest with:
- Company-wise news breakdown
- Top 3 headlines per stock
- Categorized insights (Earnings, Deals, etc.)
- Direct links to full articles
- Clean, mobile-responsive design

## 🛠️ Tech Stack

- **Python 3.8+**
- **requests** - HTTP library for API calls
- **schedule** - Task scheduling
- **smtplib** - Email delivery
- **NewsAPI** - News aggregation
- **Alpha Vantage** - Stock data (optional)

## 📈 Roadmap

- [ ] Add sentiment analysis
- [ ] Include buy/sell recommendations
- [ ] WhatsApp integration
- [ ] Multi-user platform version
- [ ] Real-time price alerts
- [ ] Mobile app

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for informational purposes only. It does not provide investment advice. Always do your own research before making investment decisions.

## 👨‍💻 Author

Built with ❤️ by [Your Name]

## 🙏 Acknowledgments

- NewsAPI for news data
- Alpha Vantage for stock data
- Indian financial news sources

---

⭐ If you find this useful, please star the repository!
```

---

### **File 2: requirements.txt** (Dependencies)

Create `requirements.txt`:
```
requests>=2.31.0
schedule>=1.2.0
```

---

### **File 3: .gitignore** (Files to NOT upload)

Create `.gitignore`:
```
# Configuration files with secrets
config.json

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log