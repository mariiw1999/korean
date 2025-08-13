import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# 📘 بارگذاری درس‌ها از فایل
def load_lessons(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "فایل درس پیدا نشد."

# 📚 بارگذاری واژه‌ها
def load_words(filename="words.txt"):
    words = []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                parts = [p.strip() for p in line.strip().split("-")]
                if len(parts) == 3:
                    words.append({"kr": parts[0], "fa": parts[1], "en": parts[2]})
    except FileNotFoundError:
        pass
    return words

# 📝 بارگذاری آزمون
def load_quiz(filename="quiz.txt"):
    quizzes = []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) == 6:
                    quizzes.append({
                        "question": parts[0],
                        "options": parts[1:5],
                        "answer": parts[5]
                    })
    except FileNotFoundError:
        pass
    return quizzes

# 🎬 شروع ربات
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🟢 آموزش ساده", callback_data="easy")],
        [InlineKeyboardButton("🟡 آموزش متوسط", callback_data="medium")],
        [InlineKeyboardButton("🔴 آموزش پیشرفته", callback_data="advanced")],
        [InlineKeyboardButton("📚 واژه تصادفی", callback_data="word")],
        [InlineKeyboardButton("📝 آزمون", callback_data="quiz")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("سلام! سطح مورد نظرت رو انتخاب کن:", reply_markup=reply_markup)

# 🎯 هندلر دکمه‌ها
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data in ["easy", "medium", "advanced"]:
        filename = f"lessons_{query.data}.txt"
        lesson = load_lessons(filename)
        await query.message.reply_text(f"📘 آموزش سطح {query.data}:\n\n{lesson}")

    elif query.data == "word":
        words = load_words()
        if words:
            word = random.choice(words)
            message = f"{word['kr']} 🇰🇷\nمعنی: {word['fa']} 🇮🇷\nتلفظ: {word['en']} 🔤"
            await query.message.reply_text(message)
        else:
            await query.message.reply_text("هیچ واژه‌ای پیدا نشد.")

    elif query.data == "quiz":
        quiz = random.choice(load_quiz())
        keyboard = [
            [InlineKeyboardButton(opt, callback_data=f"answer|{opt}|{quiz['answer']}")] for opt in quiz["options"]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.reply_text(f"📝 سوال:\n{quiz['question']}", reply_markup=reply_markup)

    elif query.data.startswith("answer"):
        _, selected, correct = query.data.split("|")
        if selected == correct:
            await query.message.reply_text("✅ درست گفتی! آفرین 👏")
        else:
            await query.message.reply_text(f"❌ اشتباه بود. پاسخ درست: {correct}")

# 🚀 اجرای ربات
app = ApplicationBuilder().token("8343323835:AAG0aRi7DHua0tiBvPxTMizqFl19oaYHgw4").build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button_handler))
app.run_polling()