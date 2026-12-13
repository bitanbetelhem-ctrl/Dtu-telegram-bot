import os
import threading
import requests
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes


BOT_TOKEN = os.environ["BOT_TOKEN"]
HF_TOKEN = os.environ["HF_TOKEN"]
API_URL = "https://router.huggingface.co/hf-inference/models/facebook/nllb-200-distilled-600M"

HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

web_app = Flask(__name__)

@web_app.route("/")
def home():
    return "DTU Amharic-English Translation Bot is Running 24/7!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port)

def query_model(text):
    payload = {
        "inputs": text,
        "parameters": {"src_lang": "amh_Ethi", "tgt_lang": "eng_Latn"},
        "options": {"wait_for_model": True}
    }
    try:
        response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=60)
        if response.status_code != 200:
            return f"⚠️ ስህተት (Status {response.status_code}): ሞዴሉ እየተነሳ ሊሆን ይችላል፣ ከ20 ሰከንድ በኋላ ይሞክሩ።"
        result = response.json()
        if isinstance(result, list) and len(result) > 0 and "translation_text" in result[0]:
            return result[0]["translation_text"]
        return "ይቅርታ፣ ሞዴሉ እየተነሳ ስለሆነ እባክዎ ከ15 ሰከንድ በኋላ እንደገና ይሞክሩ።"
    except Exception as e:
        return f"⚠️ የግንኙነት ችግር ተፈጥሯል፤ እባክዎ ትንሽ ቆይተው ይሞክሩ። ({str(e)})"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ሰላም! እንኳን ወደ ደብረ ታቦር ዩኒቨርሲቲ (DTU) የማስታወቂያ መተርጎሚያ ቦት በደህና መጡ።\n\n"
        "የአማርኛ ማስታወቂያ ይላኩልኝና ወዲያውኑ ወደ እንግሊዝኛ ልተርጉምልዎ!"
    )

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    amharic_text = update.message.text
    wait_msg = await update.message.reply_text("⏳ እየተረጎመ ነው...")
    english_text = query_model(amharic_text)
    await wait_msg.edit_text(f"📌 English Translation:\n\n{english_text}")

if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    bot_app = ApplicationBuilder().token(BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate))
    bot_app.run_polling()
