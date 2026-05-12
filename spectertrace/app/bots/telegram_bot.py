import telepot

bot = telepot.Bot("YOUR_TELEGRAM_BOT_TOKEN")

def send_report(chat_id, message):
    bot.sendMessage(chat_id, message)