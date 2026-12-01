import json
import logging
import os
import random
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)

SCORES_FILE = Path("scores.json")

JOKES = [
    "ننه‌جون میگه: هرکی گفت من فقط پنج دقیقه گوشی دستم بود، بدون شارژرش گم شده! 😂",
    "یکی گفت رژیمم رو شروع کردم؛ یخچال گفت منم از فردا درو قفل می‌کنم! 🤣",
    "میگن پول خوشبختی نمیاره؛ ولی بی‌پولی هم ظاهراً بدبختی رو با پیک رایگان میاره! 😄",
]
TRUTHS = [
    "آخرین باری که از خنده روده‌بُر شدی کی بود؟",
    "تا حالا شده پیام کسی رو ببینی و وانمود کنی ندیدی؟",
    "خنده‌دارترین سوتی‌ای که دادی چی بوده؟",
]
DARES = [
    "تا یک دقیقه فقط با ایموجی جواب بده!",
    "از یکی توی گروه با یک جمله بامزه تعریف کن!",
    "یک خاطره خنده‌دار کوتاه تعریف کن!",
]
RIDDLES = [
    ("آن چیست که هرچه از آن برداری بزرگ‌تر می‌شود؟", "چاله"),
    ("چه چیزی دندان دارد ولی غذا نمی‌خورد؟", "شانه"),
    ("چه چیزی همیشه جلو می‌رود ولی پا ندارد؟", "زمان"),
]
QUIZZES = [
    ("پایتخت ژاپن کجاست؟", "توکیو"),
    ("بزرگ‌ترین سیاره منظومه شمسی چیست؟", "مشتری"),
    ("کدام حیوان به سلطان جنگل معروف است؟", "شیر"),
]

def load_scores():
    try:
        return json.loads(SCORES_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_scores(scores):
    SCORES_FILE.write_text(
        json.dumps(scores, ensure_ascii=False, indent=2), encoding="utf-8"
    )

def add_points(user, points=2):
    scores = load_scores()
    key = str(user.id)
    entry = scores.setdefault(key, {"name": user.full_name, "points": 0})
    entry["name"] = user.full_name
    entry["points"] += points
    save_scores(scores)
    return entry["points"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام عزیزای دلم! من ننه‌جونم 😍\n"
        "اینجا قراره بخندیم، بازی کنیم و به هم خوش بگذره.\n"
        "برای دیدن بازی‌ها /help رو بزن."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "فرمان‌های ننه‌جون:\n"
        "/joke جوک بگو\n/truth حقیقت\n/dare جرئت\n"
        "/riddle معما\n/quiz مسابقه اطلاعات عمومی\n"
        "/score امتیاز تو\n/leaderboard جدول امتیازها\n"
        "/mafia راهنمای بازی مافیا"
    )

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(JOKES))

async def truth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("حقیقت یا فرار؟ 😏 " + random.choice(TRUTHS))

async def dare(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("جرئت داری؟ 😈 " + random.choice(DARES))

async def ask_question(update: Update, context: ContextTypes.DEFAULT_TYPE, pool, kind):
    question, answer = random.choice(pool)
    context.chat_data["current_game"] = {
        "answer": answer.casefold(), "kind": kind
    }
    await update.message.reply_text(
        f"{kind}: {question}\nهرکی جواب رو می‌دونه همین‌جا بنویسه! (۲ امتیاز)"
    )

async def riddle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_question(update, context, RIDDLES, "🧩 معمای ننه‌جون")

async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_question(update, context, QUIZZES, "🧠 مسابقه اطلاعات عمومی")

async def score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    points = load_scores().get(str(update.effective_user.id), {}).get("points", 0)
    await update.message.reply_text(f"امتیازت تا الان: {points} 🌟")

async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    scores = sorted(load_scores().values(), key=lambda x: x["points"], reverse=True)[:10]
    if not scores:
        await update.message.reply_text("هنوز امتیازی ثبت نشده؛ بزن بریم بازی کنیم! 🎲")
        return
    lines = ["🏆 قهرمان‌های ننه‌جون:"]
    lines += [f"{i}. {item['name']} — {item['points']} امتیاز" for i, item in enumerate(scores, 1)]
    await update.message.reply_text("\n".join(lines))

async def mafia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🕵️ دورهم جمع بشید و یک نفر گرداننده انتخاب کنید. "
        "گرداننده نقش‌ها رو مخفیانه تقسیم کنه؛ شب همه چشم‌ها بسته، "
        "روز هم با گفت‌وگو و رأی‌گیری مافیا رو پیدا کنید! "
        "نسخه فعلی من راهنمای بازیه؛ گرداندن خودکار بازی هنوز اضافه نشده."
    )

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        if member.is_bot:
            continue
        await update.message.reply_text(
            f"به گروه خوش اومدی {member.mention_html()} جان! ❤️ "
            "من ننه‌جونم؛ اینجا بهت خوش می‌گذره، قول می‌دم! 😘",
            parse_mode="HTML",
        )

async def chat_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    if not message or not message.text:
        return
    text = message.text.strip()
    low = text.casefold()

    game = context.chat_data.get("current_game")
    if game and low == game["answer"]:
        points = add_points(update.effective_user, 2)
        context.chat_data.pop("current_game", None)
        await message.reply_text(
            f"آفرین {update.effective_user.first_name}! درست گفتی! 🎉 "
            f"۲ امتیاز گرفتی؛ امتیازت شد {points}."
        )
        return

    if any(word in low for word in ("سلام", "درود", "صبحتون بخیر", "عصر بخیر")):
        await message.reply_text("سلام به روی ماهت عزیزم! 😍 چطوری؟")
    elif "ننه" in low and "جون" in low:
        await message.reply_text("جانِ ننه‌جون؟ 😄 بگو ببینم چه خبره!")
    elif any(word in low for word in ("خوبی", "چه خبر")):
        await message.reply_text("من که قربون محبتتون برم، شما خوبین؟ ❤️")
    elif "جوک" in low:
        await joke(update, context)

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "متغیر TELEGRAM_BOT_TOKEN تنظیم نشده؛ توکن را در بخش Secrets هاست وارد کنید."
        )
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("joke", joke))
    app.add_handler(CommandHandler("truth", truth))
    app.add_handler(CommandHandler("dare", dare))
    app.add_handler(CommandHandler("riddle", riddle))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(CommandHandler("score", score))
    app.add_handler(CommandHandler("leaderboard", leaderboard))
    app.add_handler(CommandHandler("mafia", mafia))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_reply))
    log.info("Naneh Joon bot is starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
