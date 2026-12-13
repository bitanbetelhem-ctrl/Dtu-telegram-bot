import os
import threading
from flask import Flask
import telebot
from google import genai

# 1. Environment Variables ከ Render ማንበብ
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# 2. Bot እና Gemini ማስጀመር
bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = genai.Client(api_key=GEMINI_API_KEY)

# 3. Render እንዳይዘጋው የሚረዳ Flask ሰርቨር
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

# /start ሲነካ የሚመልሰው
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "ሰላም! የ Gemini AI ቦት ነኝ። የፈለግከውን ጥያቄ ጠይቀኝ!")

# ማንኛውም ጽሑፍ ሲላክ ለ Gemini ልኮ መልስ የሚሰጥ
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=message.text,
        )
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, f"ይቅርታ ችግር ተፈጥሯል: {e}")

# ቦቱን በሌላ Thread ማስኬድ
def run_bot():
    bot.infinity_polling()

if __name__ == "__main__":
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
