import telebot
from telebot import types
import requests
import time
import threading

# --- 1. CONFIGURATION (የአንተ መረጃዎች) ---
API_TOKEN = '8391902463:AAEdDIOk8wknxhzsT6lK-ZVRScf_zPA2eFQ' # ከBotFather ያገኘኸው
CHAPA_AUTH_KEY = 'CHASECK_TEST-RXB1XrByfzYA98xJLFBDcisRQQaviTxN' # ከChapa ዳሽቦርድ ያገኘኸው

bot = telebot.TeleBot(API_TOKEN)

# --- 2. CHAPA PAYMENT FUNCTION (የክፍያ ሊንክ መፍጠሪያ) ---
def create_chapa_link(amount, tx_ref, channel_link):
    url = "https://api.chapa.co/v1/transaction/initialize"
    headers = {
        'Authorization': f'Bearer {CHAPA_AUTH_KEY}',
        'Content-Type': 'application/json'
    }
    payload = {
        'amount': str(amount),
        'currency': 'ETB',
        'email': 'customer@email.com',
        'first_name': 'Musa',
        'last_name': 'Client',
        'tx_ref': tx_ref,
        'callback_url': 'https://webhook.site/test', # እውነተኛ ሲስተም ሲሆን የዌብሳይትህ ሊንክ ይገባል
        'customization[title]': 'YouTube Subscriber Pack',
        'meta[channel_link]': channel_link
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        res_data = response.json()
        if res_data['status'] == 'success':
            return res_data['data']['checkout_url']
    except Exception as e:
        print(f"Chapa Error: {e}")
    return None

# --- 3. AI AUTOMATION ENGINE (ሰብስክራይብ የሚያደርገው ክፍል) ---
def start_subscribing_process(channel_url, count):
    print(f"AI ስራ ጀምሯል: {count} ሰብስክራይበሮች ወደ {channel_url}...")
    # እዚህ ጋር ቀደም ብለን የሰራነው የ Selenium ኮድ ይገባል
    # ለጊዜው በሲስተሙ ላይ ስራው መጀመሩን ፕሪንት ያደርጋል
    time.sleep(5)
    print("AI ስራውን አጠናቋል!")

# --- 4. TELEGRAM BOT HANDLERS ---
@bot.message_handler(commands=['start'])
def welcome(message):
    welcome_msg = (
        "እንኳን ወደ REDAT YouTube Booster በደህና መጡ! 🚀\n\n"
        "የቻናልዎን ሰብስክራይበር በአጭር ደቂቃ ለመጨመር የቻናልዎን ሊንክ አሁኑኑ ይላኩ።"
    )
    bot.reply_to(message, welcome_msg)

@bot.message_handler(func=lambda m: "youtube.com" in m.text or "youtu.be" in m.text)
def handle_youtube_link(message):
    channel_link = message.text
    markup = types.InlineKeyboardMarkup(row_width=1)
    
    # የጥቅል ምርጫዎች
    btn1 = types.InlineKeyboardButton("100 ሰብስክራይበር - 70 ብር", callback_data=f"pay_70_100_{channel_link}")
    btn2 = types.InlineKeyboardButton("500 ሰብስክራይበር - 300 ብር", callback_data=f"pay_300_500_{channel_link}")
    btn3 = types.InlineKeyboardButton("1000 ሰብስክራይበር - 500 ብር", callback_data=f"pay_500_1000_{channel_link}")
    
    markup.add(btn1, btn2, btn3)
    bot.send_message(message.chat.id, "ጥሩ! አሁን የሚፈልጉትን የሰብስክራይብ መጠን ይምረጡ:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("pay_"))
def process_order(call):
    data = call.data.split("_")
    amount = data[1]
    count = data[2]
    link = data[3]
    
    tx_ref = f"tx-musa-{int(time.time())}"
    checkout_url = create_chapa_link(amount, tx_ref, link)
    
    if checkout_url:
        markup = types.InlineKeyboardMarkup()
        btn_pay = types.InlineKeyboardButton("ክፍያ ለመፈጸም እዚህ ይጫኑ", url=checkout_url)
        markup.add(btn_pay)
        
        bot.send_message(call.message.chat.id, 
                         f"ለ {count} ሰብስክራይበር ክፍያ ተዘጋጅቷል።\nጠቅላላ ዋጋ: {amount} ብር\n\nክፍያውን እንደጨረሱ AIው ስራውን ይጀምራል።", 
                         reply_markup=markup)
        
        # ማሳሰቢያ፡ እዚህ ጋር ክፍያው መፈጸሙን Chapa እስኪያረጋግጥ መጠበቅ አለበት
        # ለጊዜው ክፍያው እንደተፈጸመ አስቦ AIውን ያስነሳል
        threading.Thread(target=start_subscribing_process, args=(link, count)).start()
    else:
        bot.send_message(call.message.chat.id, "ይቅርታ፣ የክፍያ ሊንክ መፍጠር አልተቻለም።")

# --- 5. RUN SYSTEM ---
if __name__ == "__main__":
    print("REDAT Full AI System is Live...")
    bot.polling(none_stop=True, interval=0, timeout=20)