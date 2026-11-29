import os
import logging
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram.constants import ParseMode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
TRUST_WALLET_USDT_ADDRESS = os.getenv("TRUST_WALLET_USDT_ADDRESS")
USDT_MONTHLY_PRICE = os.getenv("USDT_MONTHLY_PRICE", "10.0")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

async def start(update, context):
    welcome_text = (
        f"<b>Welcome to Premium Bot!</b>\n\n"
        f"To get access, please send {USDT_MONTHLY_PRICE} USDT (TRC20) to:\n"
        f"<code>{TRUST_WALLET_USDT_ADDRESS}</code>\n\n"
        f"After sending, use /status to check activation."
    )
    await update.message.reply_text(welcome_text, parse_mode=ParseMode.HTML)

async def status(update, context):
    await update.message.reply_text("Checking your payment status... Please wait.")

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

    logger.info("Bot started successfully...")
    application.run_polling()

if __name__ == "__main__":
    main()