
import os
import logging
import threading

from fastapi import FastAPI
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")

app = FastAPI()


@app.get("/")
def home():
    return {"status": "KarmazoBot is running"}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("EUR/USD", callback_data="EUR/USD")],
        [InlineKeyboardButton("GBP/USD", callback_data="GBP/USD")],
        [InlineKeyboardButton("USD/JPY", callback_data="USD/JPY")],
        [InlineKeyboardButton("EUR/JPY", callback_data="EUR/JPY")],
    ]

    await update.message.reply_text(
        "🤖 KarmazoBot\nВыбери валютную пару:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def pair(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data["pair"] = query.data

    keyboard = [
        [InlineKeyboardButton("🟢 BUY", callback_data="BUY")],
        [InlineKeyboardButton("🔴 SELL", callback_data="SELL")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="BACK")],
    ]

    await query.edit_message_text(
        f"Выбрана пара: {query.data}\nВыбери действие:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "BACK":
        await start(update, context)
        return

    selected_pair = context.user_data.get("pair", "не выбрана")

    await query.edit_message_text(
        f"Пара: {selected_pair}\n"
        f"Выбор: {query.data}\n\n"
        "Это пока ручной выбор, не торговый сигнал. "
        "Рыночные данные и индикаторы ещё не подключены."
    )


def run_bot():
    if not TOKEN:
        logging.error("BOT_TOKEN не задан!")
        return

    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))

    application.add_handler(
        CallbackQueryHandler(
            pair,
            pattern=r"^(EUR/USD|GBP/USD|USD/JPY|EUR/JPY)$",
        )
    )

    application.add_handler(CallbackQueryHandler(action))

    application.run_polling()


threading.Thread(target=run_bot, daemon=True).start()
