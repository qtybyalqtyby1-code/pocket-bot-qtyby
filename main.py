import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler

TOKEN = "PUT_YOUR_TOKEN_HERE"

PAIRS = ["EUR/USD OTC", "GBP/USD OTC", "USD/JPY OTC", "AUD/USD OTC", "EUR/GBP OTC", "USD/CAD OTC", "EUR/JPY OTC", "GBP/JPY OTC", "AUD/JPY OTC", "EUR/AUD OTC", "NZD/USD OTC", "USD/CHF OTC"]

def get_keyboard():
    keyboard = [
        [InlineKeyboardButton("5 ثواني", callback_data="5 ثواني"), InlineKeyboardButton("10 ثواني", callback_data="10 ثواني")],
        [InlineKeyboardButton("15 ثانية", callback_data="15 ثانية"), InlineKeyboardButton("30 ثانية", callback_data="30 ثانية")],
        [InlineKeyboardButton("1 دقيقة", callback_data="1 دقيقة"), InlineKeyboardButton("5 دقائق", callback_data="5 دقائق")],
        [InlineKeyboardButton("15 دقيقة", callback_data="15 دقيقة")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 بوت بوكيت OTC جاهز\n\n"
        "اكتب /signal واختار المدة اللي تشتيها\n"
        "أو /auto لتشغيل تلقائي",
        reply_markup=get_keyboard()
    )

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👇 اختار المدة اللي تشتيها:", reply_markup=get_keyboard())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    duration = query.data
    pair = random.choice(PAIRS)
    direction = random.choice(["🟢 صعود UP", "🔴 هبوط DOWN"])
    accuracy = random.randint(82, 96)
    now = datetime.now().strftime("%H:%M:%S")
    await query.message.reply_text(
        f"📊 إشارة OTC جديدة\n\n"
        f"الزوج: {pair}\n"
        f"الاتجاه: {direction}\n"
        f"المدة: {duration}\n"
        f"الدقة: {accuracy}%\n"
        f"الوقت: {now}\n\n"
        f"اختار مرة ثانية 👇",
        reply_markup=get_keyboard()
    )

async def auto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if context.job_queue.get_jobs_by_name(str(chat_id)):
        await update.message.reply_text("الإشارات شغالة أصلاً ✅")
        return
    context.job_queue.run_repeating(send_auto, interval=60, first=5, chat_id=chat_id, name=str(chat_id))
    await update.message.reply_text("✅ تم تشغيل الإشارات التلقائية")

async def send_auto(context: ContextTypes.DEFAULT_TYPE):
    pair = random.choice(PAIRS)
    direction = random.choice(["🟢 صعود UP", "🔴 هبوط DOWN"])
    accuracy = random.randint(82, 96)
    now = datetime.now().strftime("%H:%M:%S")
    await context.bot.send_message(
        chat_id=context.job.chat_id,
        text=f"📊 إشارة OTC تلقائية\n\nالزوج: {pair}\nالاتجاه: {direction}\nالمدة: 1 دقيقة\nالدقة: {accuracy}%\nالوقت: {now}"
    )

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    jobs = context.job_queue.get_jobs_by_name(str(chat_id))
    for job in jobs:
        job.schedule_removal()
    await update.message.reply_text("🛑 تم إيقاف الإشارات")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("signal", signal))
    app.add_handler(CommandHandler("auto", auto))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CallbackQueryHandler(button))
    print("Bot is running...")
    app.run_polling()
