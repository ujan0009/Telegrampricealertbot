from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import requests

TOKEN = "8450299286:AAE5BdOvyPiTm66aDHhelCh6QYv4qz-uo2Y"

# Flask app for Replit uptime
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# User alerts storage
user_alerts = {}  # {chat_id: {symbol: {'target': target_price, 'direction': 'above'/'below'}}}

# Cryptocurrency shortform mapping
CRYPTO_MAPPING = {
    'btc': 'bitcoin',
    'eth': 'ethereum',
    'ada': 'cardano',
    'dot': 'polkadot',
    'sol': 'solana',
    'matic': 'polygon',
    'avax': 'avalanche-2',
    'link': 'chainlink',
    'uni': 'uniswap',
    'ltc': 'litecoin',
    'xrp': 'ripple',
    'doge': 'dogecoin',
    'bnb': 'binancecoin',
    'usdt': 'tether',
    'usdc': 'usd-coin',
    'atom': 'cosmos',
    'algo': 'algorand',
    'xlm': 'stellar',
    'fil': 'filecoin',
    'icp': 'internet-computer',
    'vet': 'vechain',
    'theta': 'theta-token',
    'trx': 'tron',
    'eos': 'eos',
    'neo': 'neo',
    'mkr': 'maker',
    'comp': 'compound-coin',
    'aave': 'aave',
    'sushi': 'sushi',
    'snx': 'havven'
}

def get_coingecko_id(symbol: str) -> str:
    """Convert shortform symbol to CoinGecko ID"""
    symbol = symbol.lower()
    return CRYPTO_MAPPING.get(symbol, symbol)

def get_price(symbol: str):
    original_symbol = symbol.lower()
    coingecko_id = get_coingecko_id(original_symbol)
    url = f'https://api.coingecko.com/api/v3/simple/price?ids={coingecko_id}&vs_currencies=usd'
    try:
        response = requests.get(url)
        data = response.json()
        return data.get(coingecko_id, {}).get('usd')
    except Exception as e:
        print(f"Error fetching price for {original_symbol} ({coingecko_id}): {e}")
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = """
🚀 **Welcome to CryptoPriceBot!** 

Your personal cryptocurrency price monitoring assistant. I'll help you track prices and set intelligent alerts for your favorite coins.

📊 **Available Commands:**

🔔 **Set Price Alerts**
`/setalert [coin] [price]`
• Example: `/setalert eth 4000`
• Example: `/setalert btc 50000`
• I'll automatically detect if you want alerts when price rises or drops!

💰 **Check Current Prices**
`/price [coin]`
• Example: `/price eth`
• Example: `/price bitcoin`

❓ **Get Help**
`/help` - View detailed instructions and supported coins

⚡ **Smart Features:**
• Supports 25+ popular crypto shortcuts (eth, btc, ada, sol, etc.)
• Automatic direction detection for alerts
• Real-time price monitoring every 60 seconds
• Instant notifications when your targets are hit

Ready to start? Try `/price btc` to see Bitcoin's current price!
"""
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def setalert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        symbol = context.args[0].lower()
        target_price = float(context.args[1])
    except (IndexError, ValueError):
        await update.message.reply_text(
            "❌ **Invalid Format**\n\n"
            "**Usage:** `/setalert [coin] [price]`\n\n"
            "**Examples:**\n"
            "• `/setalert eth 4000`\n"
            "• `/setalert btc 50000`\n"
            "• `/setalert ada 1.50`\n\n"
            "💡 Use `/help` for more information!",
            parse_mode='Markdown'
        )
        return

    # Get current price to determine alert direction
    current_price = get_price(symbol)
    if current_price is None:
        await update.message.reply_text(
            f"❌ **Coin Not Found**\n\n"
            f"I couldn't find price data for **{symbol.upper()}**.\n\n"
            f"**Please try:**\n"
            f"• Check the spelling\n"
            f"• Use popular shortcuts (eth, btc, ada, etc.)\n"
            f"• Use full names (ethereum, bitcoin, cardano)\n"
            f"• Type `/help` to see supported coins",
            parse_mode='Markdown'
        )
        return

    # Determine if this is an "above" or "below" alert
    if target_price > current_price:
        direction = "above"
        direction_text = f"rises to ${target_price}"
    else:
        direction = "below"
        direction_text = f"drops to ${target_price}"

    if chat_id not in user_alerts:
        user_alerts[chat_id] = {}

    user_alerts[chat_id][symbol] = {
        'target': target_price,
        'direction': direction
    }
    
    await update.message.reply_text(
        f"✅ **Alert Created Successfully!**\n\n"
        f"🎯 **Target:** {symbol.upper()} {direction_text}\n"
        f"💰 **Current Price:** ${current_price:,.2f}\n"
        f"⏰ **Monitoring:** Every 60 seconds\n\n"
        f"I'll notify you immediately when your target is reached!",
        parse_mode='Markdown'
    )

async def check_prices(context: ContextTypes.DEFAULT_TYPE):
    for chat_id, alerts in list(user_alerts.items()):
        for symbol, alert_data in list(alerts.items()):
            # Handle both old format (just number) and new format (dict)
            if isinstance(alert_data, dict):
                target = alert_data['target']
                direction = alert_data['direction']
            else:
                # Old format compatibility - assume "above" direction
                target = alert_data
                direction = "above"
            
            price = get_price(symbol)
            if price is None:
                print(f"Failed to get price for {symbol}")
                continue
                
            print(f"Checking {symbol} for chat {chat_id}: current={price}, target={target}, direction={direction}")
            
            # Check if alert should trigger based on direction
            should_trigger = False
            if direction == "above" and price >= target:
                should_trigger = True
                action = "rose to"
            elif direction == "below" and price <= target:
                should_trigger = True
                action = "dropped to"
            
            if should_trigger:
                await context.bot.send_message(chat_id=chat_id,
                    text=f"🚨 **PRICE ALERT TRIGGERED!**\n\n"
                         f"🎯 **{symbol.upper()}** has {action} **${price:,.2f}**\n"
                         f"📊 **Your Target:** ${target:,.2f}\n"
                         f"⏰ **Time:** Just now\n\n"
                         f"Want to set another alert? Use `/setalert {symbol} [price]`",
                    parse_mode='Markdown')
                # Remove alert after triggering
                del user_alerts[chat_id][symbol]
                if not user_alerts[chat_id]:
                    del user_alerts[chat_id]

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
📖 **CryptoPriceBot - Complete Guide**

🔔 **Setting Price Alerts**
`/setalert [coin] [price]`

**How it works:**
• I automatically detect if you want alerts when price rises or drops
• If target > current price → Alert when price rises to target
• If target < current price → Alert when price drops to target

**Examples:**
• `/setalert eth 4500` - Alert when ETH reaches $4,500
• `/setalert btc 45000` - Alert when BTC hits $45,000
• `/setalert ada 1.20` - Alert when ADA reaches $1.20

💰 **Checking Prices**
`/price [coin]` - Get current price with formatting

**Examples:**
• `/price eth` - Ethereum price
• `/price btc` - Bitcoin price
• `/price sol` - Solana price

🪙 **Supported Cryptocurrencies**
**Popular Shortcuts:**
• `btc` - Bitcoin
• `eth` - Ethereum
• `ada` - Cardano
• `sol` - Solana
• `dot` - Polkadot
• `matic` - Polygon
• `avax` - Avalanche
• `link` - Chainlink
• `uni` - Uniswap
• `ltc` - Litecoin
• `xrp` - Ripple
• `doge` - Dogecoin
• `bnb` - Binance Coin
• `atom` - Cosmos
• `algo` - Algorand
• Plus many more!

**Or use full names:** ethereum, bitcoin, cardano, etc.

⚡ **Features**
• Real-time monitoring every 60 seconds
• Intelligent direction detection
• Professional formatted messages
• Instant notifications
• No manual setup required

Need help? Just type `/start` to return to the main menu!
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        symbol = context.args[0].lower()
    except IndexError:
        await update.message.reply_text(
            "❌ **Missing Coin Symbol**\n\n"
            "**Usage:** `/price [coin]`\n\n"
            "**Examples:**\n"
            "• `/price eth` - Ethereum\n"
            "• `/price btc` - Bitcoin\n"
            "• `/price ada` - Cardano\n\n"
            "💡 Use `/help` for more information!",
            parse_mode='Markdown'
        )
        return

    price_info = get_price(symbol)
    if price_info is not None:
        await update.message.reply_text(
            f"💰 **{symbol.upper()} Price**\n\n"
            f"**Current:** ${price_info:,.2f} USD\n"
            f"⏰ **Updated:** Just now\n\n"
            f"Want to set an alert? Use `/setalert {symbol} [price]`",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            f"❌ **Coin Not Found**\n\n"
            f"I couldn't find price data for **{symbol.upper()}**.\n\n"
            f"**Please try:**\n"
            f"• Check the spelling\n"
            f"• Use popular shortcuts (eth, btc, ada, etc.)\n"
            f"• Use full names (ethereum, bitcoin, cardano)\n"
            f"• Type `/help` to see supported coins",
            parse_mode='Markdown'
        )

def main():
    keep_alive()
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setalert", setalert))
    app.add_handler(CommandHandler("price", price))
    app.add_handler(CommandHandler("help", help_command))

    # Add job queue for checking prices every 60 seconds
    if app.job_queue:
        app.job_queue.run_repeating(check_prices, interval=60, first=10)
    else:
        print("Warning: Job queue not available. Price alerts won't work automatically.")

    print("Bot started and Flask server running.")
    app.run_polling()

if __name__ == "__main__":
    main()