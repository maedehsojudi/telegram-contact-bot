import asyncio
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import aiosqlite
import os

BOT_TOKEN = os.getenv("8541965640:AAEFf2ebxRnG-V_oMD-erezrCS1Sb812tT8")
CONTENT_LINK = os.getenv("CONTENT_LINK")
DB_PATH = "contacts.db"


async def create_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                full_name TEXT,
                phone TEXT
            )
        """)
        await db.commit()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    btn = KeyboardButton("ارسال شماره من", request_contact=True)
    keyboard = ReplyKeyboardMarkup([[btn]], resize_keyboard=True)

    await update.message.reply_text(
        "سلام، خوش اومدی! لطفا شماره تلگرامتو ارسال کن:",
        reply_markup=keyboard
    )


async def save_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    user_id = contact.user_id
    phone = contact.phone_number
    full_name = contact.first_name

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO contacts (user_id, full_name, phone) VALUES (?, ?, ?)",
            (user_id, full_name, phone)
        )
        await db.commit()

    await update.message.reply_text("شماره با موفقیت ذخیره شد ✔️")

    await update.message.reply_text(f"این هم لینک مخصوص شما:\n{CONTENT_LINK}")


async def main():
    await create_db()

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, save_contact))

    print("Bot is running...")
    await app.run_polling()


if __name__ == "__main__":
    asyncio.run(main())
