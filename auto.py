import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# TESTLAR RO'YXATI (ko'paysa ham ishlaydi)
tests = [
    ("Svetoforning qizil chirog‘i nimani bildiradi?", ["To‘xta", "Yur", "E'tibor ber"], 0),
    ("Agar yo‘lda svetofor bo‘lmasa, kimga bo‘ysuniladi?", ["Svetoforga", "Yo‘l belgilariga", "Qo‘l ishorasiga"], 2),
    ("Avtobus bekati qayerda bo‘ladi?", ["Yo‘lning o‘rtasida", "Belgisi bo‘lgan joyda", "O‘zboshimchalik bilan"], 1),
    ("Piyodalar qayerdan o'tishi kerak?", ["Yo'lning istagan joyidan", "Maxsus o'tish joyidan", "Chiroq o‘chganida"], 1),
    ("Sariq chiroq nimani bildiradi?", ["To‘xta", "Tayyorlan", "Tez yur"], 1),
    # Xohlasang YANA 100 ta qo‘shib beraman
]

user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # 20 ta random test
    selected = random.sample(tests, 20) if len(tests) >= 20 else random.sample(tests, len(tests))

    # Har bir testning variant tartibini random qilish
    randomized_tests = []
    for q, opts, correct_idx in selected:
        indices = list(range(len(opts)))
        random.shuffle(indices)

        new_opts = [opts[i] for i in indices]
        new_correct = indices.index(correct_idx)

        randomized_tests.append((q, new_opts, new_correct))

    user_data[user_id] = {
        "score": 0,
        "current": 0,
        "questions": randomized_tests
    }

    await ask_question(update, context)

async def ask_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = user_data[user_id]

    if data["current"] >= len(data["questions"]):
        await update.message.reply_text(
            f"🏁 *TEST TUGADI!*\n\nNatijangiz: *{data['score']}/{len(data['questions'])}*\n\nYana boshlash uchun /start",
            parse_mode="Markdown"
        )
        return

    q, options, correct = data["questions"][data["current"]]

    buttons = [
        [InlineKeyboardButton(text=o, callback_data=str(i))]
        for i, o in enumerate(options)
    ]

    await update.message.reply_text(
        text=f"❓ Savol {data['current']+1}/{len(data['questions'])}:\n\n{q}",
        reply_markup=InlineKeyboardMarkup(buttons)
    )

async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    data = user_data[user_id]

    _, _, correct = data["questions"][data["current"]]

    if int(query.data) == correct:
        data["score"] += 1
        await query.edit_message_text("✔ To‘g‘ri!")
    else:
        await query.edit_message_text("❌ Noto‘g‘ri!")

    data["current"] += 1

    await ask_question(query, context)

def main():
    app = Application.builder().token("8410496856:AAHl8YoKX7Qkrt1xqcURPqhPCHN61kNTYbE").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(answer))

    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
