from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import yt_dlp
import os

TOKEN = os.getenv("TOKEN")

user_links = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ارسل رابط فيديو.")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    user_links[update.message.from_user.id] = url

    keyboard = [[
        InlineKeyboardButton("تحميل فيديو", callback_data="video"),
        InlineKeyboardButton("تحميل MP3", callback_data="audio")
    ]]

    await update.message.reply_text(
        "اختر:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    url = user_links.get(query.from_user.id)

    if query.data == "video":
        opts = {'format': 'best', 'outtmpl': 'video.%(ext)s'}
        filename = "video.mp4"
    else:
        opts = {
            'format': 'bestaudio',
            'outtmpl': 'audio.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3'
            }]
        }
        filename = "audio.mp3"

    try:
        await query.message.reply_text("جاري التحميل...")
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])

        if query.data == "video":
            await query.message.reply_video(video=open(filename, "rb"))
        else:
            await query.message.reply_audio(audio=open(filename, "rb"))

        os.remove(filename)
    except:
        await query.message.reply_text("حدث خطأ.")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
app.add_handler(CallbackQueryHandler(download))

app.run_polling()
