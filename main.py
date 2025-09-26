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
user_alerts = {}  # {chat_id: {symbol: target_price}}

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
    await update.message.reply_text(
        "Welcome! Set custom alert with /setalert COIN_NAME PRICE\n"
        "Example: /setalert eth 4000 or /setalert ethereum 4000\n"
        "Check price with /price COIN_NAME (e.g. /price eth or /price bitcoin)"
    )

async def setalert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        symbol = context.args[0].lower()
        target_price = float(context.args[1])
    except (IndexError, ValueError):
        await update.message.reply_text("Usage: /setalert SYMBOL PRICE\nExample: /setalert eth 4000")
        return

    if chat_id not in user_alerts:
        user_alerts[chat_id] = {}

    user_alerts[chat_id][symbol] = target_price
    await update.message.reply_text(f"Alert set! You'll be notified when {symbol.upper()} price crosses ${target_price}.")

async def check_prices(context: ContextTypes.DEFAULT_TYPE):
    for chat_id, alerts in list(user_alerts.items()):
        for symbol, target in list(alerts.items()):
            price = get_price(symbol)
            if price is None:
                print(f"Failed to get price for {symbol}")
                continue
            print(f"Checking {symbol} for chat {chat_id}: current={price}, target={target}")
            if price >= target:
                await context.bot.send_message(chat_id=chat_id,
                    text=f"🚨 Alert! {symbol.upper()} reached ${price} (target was ${target})")
                # Remove alert after triggering
                del user_alerts[chat_id][symbol]
                if not user_alerts[chat_id]:
                    del user_alerts[chat_id]

async def price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        symbol = context.args[0].lower()
    except IndexError:
        await update.message.reply_text("Usage: /price SYMBOL\nExample: /price eth")
        return

    price_info = get_price(symbol)
    if price_info is not None:
        await update.message.reply_text(f"The current price of {symbol.upper()} is ${price_info}")
    else:
        await update.message.reply_text("Sorry, I couldn't find that symbol.")

def main():
    keep_alive()
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setalert", setalert))
    app.add_handler(CommandHandler("price", price))

    # Add job queue for checking prices every 60 seconds
    if app.job_queue:
        app.job_queue.run_repeating(check_prices, interval=60, first=10)
    else:
        print("Warning: Job queue not available. Price alerts won't work automatically.")

    print("Bot started and Flask server running.")
    app.run_polling()

if __name__ == "__main__":
    main()