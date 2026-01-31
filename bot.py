import os
from collections import defaultdict
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
import yt_dlp

TOKEN = "8529249830:AAHMGIzLJLGbp6hMOSV8eLb-wq74I94QlMY" 

GROUP_USERNAME = "@Guidance0o0"
CHANNEL_USERNAME = "@fyrhaballah"

download_count = defaultdict(int)

VIDEO_SITES = [
    "youtube.com", "youtu.be",
    "facebook.com", "fb.watch",
    "instagram.com",
    "tiktok.com",
    "twitter.com", "x.com"
]

def is_video_link(text: str) -> bool:
    return any(site in text for site in VIDEO_SITES)

async def check_subscription(bot, user_id):
    try:
        group = await bot.get_chat_member(GROUP_USERNAME, user_id)
        channel = await bot.get_chat_member(CHANNEL_USERNAME, user_id)

        return group.status in ["member","administrator","creator"] and \
               channel.status in ["member","administrator","creator"]
    except:
        return False

def subscribe_buttons():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👥 اشترك في الجروب", url="https://t.me/Guidance0o0")],
        [InlineKeyboardButton("📢 اشترك في القناة", url="https://t.me/fyrhaballah")],
        [InlineKeyboardButton("✅ اشتركت", callback_data="check")]
    ])

def choose_buttons(link):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎬 فيديو", callback_data=f"video|{link}"),
            InlineKeyboardButton("🎵 صوت", callback_data=f"audio|{link}")
        ]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 أهلاً بيك في بوت تحميل الفيديوهات\n\n"
        "اشترك في الجروب وبعدين القناة\n"
        "وبعدها ابعت رابط الفيديو 👇",
        reply_markup=subscribe_buttons()
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    link = update.message.text

    if not await check_subscription(context.bot, user_id):
        await update.message.reply_text(
            "❌ لازم تشترك الأول",
            reply_markup=subscribe_buttons()
        )
        return

    if not is_video_link(link):
        await update.message.reply_text("❌ الرابط ده مش فيديو")
        return

    await update.message.reply_text(
        "اختار تحمل إيه؟",
        reply_markup=choose_buttons(link)
    )

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "check":
        if await check_subscription(context.bot, query.from_user.id):
            await query.message.edit_text("✅ تمام، ابعت رابط الفيديو")
        return

    mode, link = query.data.split("|")
    await query.message.edit_text("⏳ جاري التحميل...")

    if mode == "video":
        opts = {"format":"best","outtmpl":"video.%(ext)s","quiet":True}
    else:
        opts = {
            "format":"bestaudio",
            "outtmpl":"audio.%(ext)s",
            "postprocessors":[{
                "key":"FFmpegExtractAudio",
                "preferredcodec":"mp3"
            }],
            "quiet":True
        }

    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([link])

    for f in os.listdir():
        if f.startswith(("video","audio")):
            if mode=="video":
                await query.message.reply_video(open(f,"rb"))
            else:
                await query.message.reply_audio(open(f,"rb"))
            os.remove(f)

    download_count[query.from_user.id] += 1
    await query.message.reply_text(
        f"✅ تم التحميل\nعدد تحميلاتك: {download_count[query.from_user.id]}"
    )

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.run_polling()

if __name__ == "__main__":
    main()
