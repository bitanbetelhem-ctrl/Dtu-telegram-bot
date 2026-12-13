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
    return "DTU Notice Translator Bot is running!"

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "ሰላም! የ DTU ማስታወቂያ መተርጎሚያ ቦት ነኝ። ማንኛውንም የአማርኛ ጽሑፍ ይላኩልኝና ወደ እንግሊዝኛ እተረጉምልዎታለሁ።")

# ማንኛውም ጽሑፍ ሲላክ ወደ እንግሊዝኛ የሚተረጉም
@bot.message_handler(func=lambda message: True)
def translate_message(message):
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        prompt = f"Translate the following Amharic notice or text into clear, natural English. Provide only the English translation:\n\n{message.text}"
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        bot.reply_to(message, f"📌 **English Translation:**\n\n{response.text}", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"⚠️ ስህተት ተፈጥሯል: {e}")

def run_bot():
    bot.infinity_polling()

if __name__ == "__main__":
    threading.Thread(target=run_bot).start()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
