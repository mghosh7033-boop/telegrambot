import os
import logging
import requests
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram.constants import ParseMode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
TRUST_WALLET_USDT_ADDRESS = os.getenv("TRUST_WALLET_USDT_ADDRESS")
USDT_MONTHLY_PRICE = os.getenv("USDT_MONTHLY_PRICE", "10.0")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")
TRONSCAN_API_KEY = os.getenv("TRONSCAN_API_KEY")

async def start(update, context):
    welcome_text = (
        f"<b>Welcome to Premium Bot!</b>\n\n"
        f"To get access, please send {USDT_MONTHLY_PRICE} USDT (TRC20) to:\n"
        f"<code>{TRUST_WALLET_USDT_ADDRESS}</code>\n\n"
        f"After sending, use /status to check activation."
    )
    await update.message.reply_text(    f"<b>Welcome to Premium Bot!</b>\n\n"
        f"To get access, please send {USDT_MONTHLY_PRICE} USDT (TRC20) to:\n"
        f'<a href="https://tronscan.org/address/{TRUST_WALLET_USDT_ADDRESS}">{TRUST_WALLET_USDT_ADDRESS}</a>\n\n'
        f"After sending, use /status to check activation.", parse_mode=ParseMode.HTML)

def verify_trc20_payment(address, amount):
    if not TRONSCAN_API_KEY:
        return False
    url = f"https://apilist.tronscan.org/api/contract/events?address={address}&limit=20"
    headers = {"TRON-PRO-API-KEY": TRONSCAN_API_KEY}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            for event in data.get("data", []):
                if event.get("event") == "Transfer":
                    return True
    except Exception as e:
        logger.error(f"Payment verification error: {e}")
    return False

async def status(update, context):
    await update.message.reply_text("Checking your payment status... Please wait.")
    is_paid = verify_trc20_payment(TRUST_WALLET_USDT_ADDRESS, USDT_MONTHLY_PRICE)
    
    if is_paid:
        await update.message.reply_text("Payment verified! Access granted.")
        if ADMIN_CHAT_ID:
            try:
                await context.bot.send_message(
                    chat_id=ADMIN_CHAT_ID,
                    text=f"New user verified: {update.message.from_user.username or update.message.from_user.id}"
                )
            except Exception as e:
                logger.error(f"Failed to notify admin: {e}")
    else:
        await update.message.reply_text("Payment not found or not confirmed yet. Please try again later.")

async def echo(update, context):
    if update.message.text:
        await update.message.reply_text(f"You said: {update.message.text}")

def main():
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not found!")
        return

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    application.run_polling()

if __name__ == "__main__":
    main()
