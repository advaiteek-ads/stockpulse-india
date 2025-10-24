"""
StockPulse - Indian Stock News Automation
Delivers morning email digest of portfolio stocks before market opens
"""

import requests
import json
from datetime import datetime, timedelta
import schedule
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from pathlib import Path

class StockPulseIndia:
    def __init__(self, config_file='config.json'):
        """Initialize StockPulse with configuration"""
        self.config = self.load_config(config_file)
        self.portfolio = self.config.get('portfolio', [])
        self.delivery_time = self.config.get('delivery_time', '07:00')
        
        # Indian business news sources
        self.indian_sources = [
            'economictimes.indiatimes.com',
            'livemint.com',
            'moneycontrol.com',
            'business-standard.com',
            'financialexpress.com',
            'thehindubusinessline.com'
        ]
        
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        if Path(config_file).exists():
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            # Create default config
            default_config = {
                "api_keys": {
                    "newsapi": "YOUR_NEWSAPI_KEY",
                    "alphavantage": "YOUR_ALPHAVANTAGE_KEY"
                },
                "portfolio": [
                    {"symbol": "RELIANCE", "exchange": "NSE"},
                    {"symbol": "TCS", "exchange": "NSE"},
                    {"symbol": "INFY", "exchange": "NSE"},
                    {"symbol": "HDFCBANK", "exchange": "NSE"}
                ],
                "email": {
                    "smtp_server": "smtp.gmail.com",
                    "smtp_port": 587,
                    "sender_email": "your_email@gmail.com",
                    "sender_password": "your_app_password",
                    "recipient_email": "recipient@example.com"
                },
                "delivery_time": "07:00",
                "timezone": "Asia/Kolkata"
            }
            
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=4)
            
            print(f"⚙️ Created default config file: {config_file}")
            print("📝 Please update with your API keys and preferences")
            return default_config
    
    def save_config(self, config_file='config.json'):
        """Save current configuration"""
        with open(config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
        print(f"✅ Configuration saved to {config_file}")
    
    def add_stock(self, symbol, exchange='NSE'):
        """Add a stock to portfolio"""
        stock = {"symbol": symbol.upper(), "exchange": exchange.upper()}
        if stock not in self.portfolio:
            self.portfolio.append(stock)
            self.config['portfolio'] = self.portfolio
            self.save_config()
            print(f"✅ Added {symbol} ({exchange}) to portfolio")
        else:
            print(f"ℹ️ {symbol} already in portfolio")
    
    def remove_stock(self, symbol):
        """Remove a stock from portfolio"""
        symbol = symbol.upper()
        self.portfolio = [s for s in self.portfolio if s['symbol'] != symbol]
        self.config['portfolio'] = self.portfolio
        self.save_config()
        print(f"✅ Removed {symbol} from portfolio")
    
    def list_portfolio(self):
        """Display current portfolio"""
        print("\n📊 Current Portfolio:")
        print("="*50)
        for stock in self.portfolio:
            print(f"  • {stock['symbol']} ({stock['exchange']})")
        print("="*50)
    
    def update_delivery_time(self, new_time):
        """Update email delivery time"""
        self.delivery_time = new_time
        self.config['delivery_time'] = new_time
        self.save_config()
        print(f"✅ Delivery time updated to {new_time} IST")
    
    def get_company_name(self, symbol):
        """Map NSE/BSE symbols to company names"""
        companies = {
            'RELIANCE': 'Reliance Industries Ltd',
            'TCS': 'Tata Consultancy Services',
            'INFY': 'Infosys Ltd',
            'HDFCBANK': 'HDFC Bank Ltd',
            'ICICIBANK': 'ICICI Bank Ltd',
            'BHARTIARTL': 'Bharti Airtel Ltd',
            'ITC': 'ITC Ltd',
            'SBIN': 'State Bank of India',
            'LT': 'Larsen & Toubro Ltd',
            'HINDUNILVR': 'Hindustan Unilever Ltd',
            'KOTAKBANK': 'Kotak Mahindra Bank',
            'BAJFINANCE': 'Bajaj Finance Ltd',
            'MARUTI': 'Maruti Suzuki India Ltd',
            'WIPRO': 'Wipro Ltd',
            'ADANIENT': 'Adani Enterprises Ltd',
            'ONGC': 'Oil & Natural Gas Corp',
            'TATAMOTORS': 'Tata Motors Ltd',
            'SUNPHARMA': 'Sun Pharmaceutical Ind',
            'NTPC': 'NTPC Ltd',
            'POWERGRID': 'Power Grid Corp of India',
            'ULTRACEMCO': 'UltraTech Cement Ltd',
            'NESTLEIND': 'Nestle India Ltd',
            'TITAN': 'Titan Company Ltd',
            'TECHM': 'Tech Mahindra Ltd',
            'HCLTECH': 'HCL Technologies Ltd'
        }
        return companies.get(symbol, symbol)
    
    def fetch_stock_news(self, symbol, company_name):
        """Fetch news for a specific stock from Indian sources"""
        api_key = self.config['api_keys'].get('newsapi', '')
        
        url = "https://newsapi.org/v2/everything"
        params = {
            'q': f'"{symbol}" OR "{company_name}"',
            'language': 'en',
            'domains': ','.join(self.indian_sources),
            'sortBy': 'publishedAt',
            'from': (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'),
            'pageSize': 10,
            'apiKey': api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            articles = []
            for article in data.get('articles', []):
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', ''),
                    'published': article.get('publishedAt', '')
                })
            
            return articles
        except Exception as e:
            print(f"❌ Error fetching news for {symbol}: {e}")
            return []
    
    def extract_key_points(self, articles):
        """Extract key points from articles (earnings, deals, movements)"""
        keywords = {
            'earnings': ['earnings', 'profit', 'revenue', 'results', 'quarterly', 
                        'q1', 'q2', 'q3', 'q4', 'net profit', 'ebitda'],
            'deals': ['merger', 'acquisition', 'deal', 'mou', 'partnership', 
                     'joint venture', 'collaboration', 'agreement'],
            'movement': ['rises', 'falls', 'gains', 'drops', 'surge', 'plunge',
                        'rally', 'decline', 'hits', 'touches', 'breaks'],
            'regulation': ['sebi', 'rbi', 'regulation', 'compliance', 'penalty',
                          'investigation', 'norms', 'policy', 'government']
        }
        
        key_points = {
            'earnings': [],
            'deals': [],
            'movement': [],
            'regulation': [],
            'other': []
        }
        
        for article in articles[:5]:  # Analyze top 5 articles
            text = (article['title'] + ' ' + article.get('description', '')).lower()
            
            categorized = False
            for category, terms in keywords.items():
                if any(term in text for term in terms):
                    key_points[category].append({
                        'title': article['title'],
                        'source': article['source']
                    })
                    categorized = True
                    break
            
            if not categorized and article['title']:
                key_points['other'].append({
                    'title': article['title'],
                    'source': article['source']
                })
        
        return key_points
    
    def generate_stock_summary(self, symbol, exchange, articles):
        """Generate concise summary for a stock"""
        company_name = self.get_company_name(symbol)
        
        if not articles:
            return {
                'symbol': symbol,
                'company': company_name,
                'exchange': exchange,
                'headlines': [],
                'key_points': {},
                'article_count': 0
            }
        
        # Get top 3 headlines
        top_headlines = [
            {
                'title': a['title'],
                'source': a['source'],
                'url': a['url']
            }
            for a in articles[:3]
        ]
        
        # Extract key points
        key_points = self.extract_key_points(articles)
        
        return {
            'symbol': symbol,
            'company': company_name,
            'exchange': exchange,
            'headlines': top_headlines,
            'key_points': key_points,
            'article_count': len(articles)
        }
    
    def generate_email_html(self, summaries):
        """Generate beautiful HTML email digest"""
        now = datetime.now()
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 
                                'Helvetica Neue', Arial, sans-serif;
                    line-height: 1.6;
                    color: #1a1a1a;
                    max-width: 800px;
                    margin: 0 auto;
                    background: #f5f5f5;
                    padding: 20px;
                }}
                .container {{
                    background: white;
                    border-radius: 12px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    overflow: hidden;
                }}
                .header {{
                    background: linear-gradient(135deg, #FF6B35 0%, #F7931E 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 28px;
                    font-weight: 700;
                }}
                .header p {{
                    margin: 10px 0 0 0;
                    opacity: 0.95;
                    font-size: 14px;
                }}
                .market-info {{
                    background: #FFF3E0;
                    padding: 15px 30px;
                    border-left: 4px solid #FF6B35;
                    margin: 0;
                }}
                .stock-card {{
                    padding: 30px;
                    border-bottom: 1px solid #e0e0e0;
                }}
                .stock-card:last-child {{
                    border-bottom: none;
                }}
                .stock-header {{
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 20px;
                }}
                .stock-title {{
                    font-size: 22px;
                    font-weight: 700;
                    color: #1a1a1a;
                    margin: 0;
                }}
                .stock-symbol {{
                    background: #E3F2FD;
                    color: #1976D2;
                    padding: 4px 12px;
                    border-radius: 20px;
                    font-size: 12px;
                    font-weight: 600;
                }}
                .headlines {{
                    margin: 20px 0;
                }}
                .headline-item {{
                    background: #fafafa;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 8px;
                    border-left: 3px solid #FF6B35;
                }}
                .headline-item h3 {{
                    margin: 0 0 5px 0;
                    font-size: 16px;
                    font-weight: 600;
                    color: #2c3e50;
                }}
                .headline-source {{
                    color: #7f8c8d;
                    font-size: 13px;
                    margin-top: 5px;
                }}
                .headline-link {{
                    color: #FF6B35;
                    text-decoration: none;
                    font-size: 13px;
                    font-weight: 500;
                }}
                .headline-link:hover {{
                    text-decoration: underline;
                }}
                .key-points {{
                    background: #F5F5F5;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 20px 0;
                }}
                .key-points h4 {{
                    margin: 0 0 10px 0;
                    color: #FF6B35;
                    font-size: 14px;
                    font-weight: 600;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}
                .key-point {{
                    margin: 8px 0;
                    padding-left: 15px;
                    position: relative;
                    font-size: 14px;
                }}
                .key-point:before {{
                    content: "▸";
                    position: absolute;
                    left: 0;
                    color: #FF6B35;
                    font-weight: bold;
                }}
                .no-news {{
                    color: #95a5a6;
                    font-style: italic;
                    text-align: center;
                    padding: 20px;
                }}
                .footer {{
                    background: #2c3e50;
                    color: white;
                    padding: 25px 30px;
                    text-align: center;
                }}
                .footer p {{
                    margin: 5px 0;
                    font-size: 13px;
                    opacity: 0.9;
                }}
                .badge {{
                    display: inline-block;
                    padding: 3px 10px;
                    border-radius: 12px;
                    font-size: 11px;
                    font-weight: 600;
                    margin-right: 8px;
                }}
                .badge-earnings {{ background: #E8F5E9; color: #2E7D32; }}
                .badge-deals {{ background: #E1F5FE; color: #0277BD; }}
                .badge-movement {{ background: #FFF3E0; color: #E65100; }}
                .badge-regulation {{ background: #FCE4EC; color: #C2185B; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 StockPulse India</h1>
                    <p>{now.strftime('%A, %B %d, %Y')} • Morning Digest</p>
                </div>
                
                <div class="market-info">
                    <p style="margin: 0; font-size: 14px;">
                        <strong>🕐 Market Opens:</strong> 9:15 AM IST | 
                        <strong>📈 Stocks Tracked:</strong> {len(summaries)}
                    </p>
                </div>
        """
        
        # Add stock summaries
        for summary in summaries:
            symbol = summary['symbol']
            company = summary['company']
            exchange = summary['exchange']
            headlines = summary['headlines']
            key_points = summary['key_points']
            count = summary['article_count']
            
            html += f"""
                <div class="stock-card">
                    <div class="stock-header">
                        <h2 class="stock-title">{company}</h2>
                        <span class="stock-symbol">{symbol} • {exchange}</span>
                    </div>
            """
            
            if count == 0:
                html += '<p class="no-news">No recent news found</p>'
            else:
                # Top Headlines
                html += '<div class="headlines">'
                for i, headline in enumerate(headlines, 1):
                    html += f"""
                        <div class="headline-item">
                            <h3>{headline['title']}</h3>
                            <div class="headline-source">{headline['source']}</div>
                            <a href="{headline['url']}" class="headline-link" target="_blank">
                                Read full article →
                            </a>
                        </div>
                    """
                html += '</div>'
                
                # Key Points
                has_key_points = any(key_points[cat] for cat in key_points if cat != 'other')
                
                if has_key_points:
                    html += '<div class="key-points">'
                    
                    if key_points['earnings']:
                        html += '<h4><span class="badge badge-earnings">📊 Earnings</span></h4>'
                        for point in key_points['earnings'][:2]:
                            html += f'<div class="key-point">{point["title"]}</div>'
                    
                    if key_points['deals']:
                        html += '<h4><span class="badge badge-deals">🤝 Deals</span></h4>'
                        for point in key_points['deals'][:2]:
                            html += f'<div class="key-point">{point["title"]}</div>'
                    
                    if key_points['movement']:
                        html += '<h4><span class="badge badge-movement">📈 Market Movement</span></h4>'
                        for point in key_points['movement'][:2]:
                            html += f'<div class="key-point">{point["title"]}</div>'
                    
                    if key_points['regulation']:
                        html += '<h4><span class="badge badge-regulation">⚖️ Regulatory</span></h4>'
                        for point in key_points['regulation'][:2]:
                            html += f'<div class="key-point">{point["title"]}</div>'
                    
                    html += '</div>'
            
            html += '</div>'
        
        # Footer
        html += f"""
                <div class="footer">
                    <p><strong>🤖 StockPulse India</strong></p>
                    <p>Automated Indian Stock Market News Digest</p>
                    <p style="font-size: 11px; opacity: 0.7; margin-top: 10px;">
                        Sources: Economic Times, LiveMint, MoneyControl, Business Standard, 
                        Financial Express, The Hindu Business Line
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def send_email(self, html_content):
        """Send email via SMTP"""
        email_config = self.config['email']
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"📊 StockPulse India - {datetime.now().strftime('%b %d, %Y')}"
            msg['From'] = email_config['sender_email']
            msg['To'] = email_config['recipient_email']
            
            msg.attach(MIMEText(html_content, 'html'))
            
            with smtplib.SMTP(email_config['smtp_server'], 
                            email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['sender_email'], 
                           email_config['sender_password'])
                server.send_message(msg)
            
            print(f"✅ Email sent successfully to {email_config['recipient_email']}")
            return True
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    def run_daily_pulse(self):
        """Main function - fetch news and send digest"""
        print(f"\n{'='*70}")
        print(f"🚀 StockPulse India - Daily Run")
        print(f"⏰ Time: {datetime.now().strftime('%I:%M %p IST')}")
        print(f"📊 Portfolio: {len(self.portfolio)} stocks")
        print(f"{'='*70}\n")
        
        summaries = []
        
        for stock in self.portfolio:
            symbol = stock['symbol']
            exchange = stock.get('exchange', 'NSE')
            company_name = self.get_company_name(symbol)
            
            print(f"📡 Fetching news for {symbol} ({company_name})...")
            
            # Fetch news
            articles = self.fetch_stock_news(symbol, company_name)
            
            # Generate summary
            summary = self.generate_stock_summary(symbol, exchange, articles)
            summaries.append(summary)
            
            print(f"  ✓ Found {len(articles)} articles")
            
            # Rate limiting
            time.sleep(1)
        
        # Generate email
        print("\n📧 Generating email digest...")
        html_content = self.generate_email_html(summaries)
        
        # Send email
        self.send_email(html_content)
        
        print(f"\n{'='*70}")
        print(f"✅ Daily pulse completed at {datetime.now().strftime('%I:%M %p')}")
        print(f"{'='*70}\n")
    
    def start_scheduler(self):
        """Start the scheduler"""
        print(f"\n{'='*70}")
        print(f"⚡ StockPulse India - Starting Scheduler")
        print(f"{'='*70}")
        print(f"⏰ Delivery Time: {self.delivery_time} IST")
        print(f"📊 Portfolio: {len(self.portfolio)} stocks")
        self.list_portfolio()
        print(f"\n🔄 Scheduler is running. Press Ctrl+C to stop.")
        print(f"⏭️  Next run: Today at {self.delivery_time} IST")
        print(f"{'='*70}\n")
        
        schedule.every().day.at(self.delivery_time).do(self.run_daily_pulse)
        
        while True:
            schedule.run_pending()
            time.sleep(60)


# ============================================================================
# CLI Interface
# ============================================================================

def main():
    """Command-line interface"""
    import sys
    
    pulse = StockPulseIndia()
    
    if len(sys.argv) < 2:
        print("\n📊 StockPulse India - Command Line Interface\n")
        print("Usage:")
        print("  python script.py start              - Start scheduler")
        print("  python script.py run                - Run once now")
        print("  python script.py list               - Show portfolio")
        print("  python script.py add SYMBOL [NSE|BSE] - Add stock")
        print("  python script.py remove SYMBOL      - Remove stock")
        print("  python script.py time HH:MM         - Set delivery time")
        print("\nExamples:")
        print("  python script.py add TATAMOTORS NSE")
        print("  python script.py remove WIPRO")
        print("  python script.py time 08:00")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'start':
        pulse.start_scheduler()
    
    elif command == 'run':
        pulse.run_daily_pulse()
    
    elif command == 'list':
        pulse.list_portfolio()
    
    elif command == 'add' and len(sys.argv) >= 3:
        symbol = sys.argv[2]
        exchange = sys.argv[3] if len(sys.argv) > 3 else 'NSE'
        pulse.add_stock(symbol, exchange)
    
    elif command == 'remove' and len(sys.argv) >= 3:
        pulse.remove_stock(sys.argv[2])
    
    elif command == 'time' and len(sys.argv) >= 3:
        pulse.update_delivery_time(sys.argv[2])
    
    else:
        print("❌ Invalid command. Run without arguments for help.")


if __name__ == "__main__":
    main()
