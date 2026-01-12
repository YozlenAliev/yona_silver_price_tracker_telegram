from dotenv import load_dotenv
load_dotenv()
import requests
import os
import telebot
import matplotlib.pyplot as plt
from datetime import datetime
from telebot import types

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GOLD_API_KEY = os.getenv("GOLD_API_KEY")

if not BOT_TOKEN or not GOLD_API_KEY:
    print("ГРЕШКА: Липсват API ключове в конфигурацията!")
    exit()


def get_silver_price():
    try:
        # proxy_dict = {
        #     "http": "http://proxy.server:3128",
        #     "https": "http://proxy.server:3128",
        #     }
        url = 'https://www.goldapi.io/api/XAG/USD'
        headers = {'x-access-token': GOLD_API_KEY}
        response = requests.get(url, headers=headers)  # , proxies=proxy_dict)
        data = response.json()
        silver_price = data['price']
        return silver_price
    except Exception as e:
        print(f"Грешка при взимане на цена: {e}")
        return None


bot = telebot.TeleBot(BOT_TOKEN)
target_silver_price = 86.0000


@bot.message_handler(commands=['price'])
def send_price(message):
    price = get_silver_price()
    if price is None:
        bot.reply_to(message, "Съжалявам, сървърът с цените не отговаря. Опитай пак след малко.")
        return

    txt = f'Цената на среброто е ${price}!'
    with open('silver_price_telebot.csv', 'a') as file:
        now = datetime.strftime(datetime.now(), '%Y/%m/%d %H:%M:%S')
        file.write(f"{now}, {price}\n")
    bot.reply_to(message, txt)


def generate_chart():
    dates = []
    prices = []

    try:
        with open('silver_price_telebot.csv', 'r') as file:
            for line in file:
                parts = line.split(',')
                if len(parts) == 2:
                    dates.append(parts[0].strip())
                    prices.append(float(parts[1].strip()))

        plt.figure(figsize=(10, 6))
        plt.plot(dates, prices, marker='o', color='b', linestyle='-')
        plt.title('Движение на цената на среброто (XAG/USD) YONA_Silver')
        plt.xlabel('Дата и час')
        plt.ylabel('Цена (USD)')
        plt.xticks(rotation=90)
        plt.grid(True)
        plt.tight_layout()

        plt.savefig('silver_chart.png')
        plt.close()
        return True
    except Exception as e:
        print(f"Грешка при графиката: {e}")
        return False


@bot.message_handler(commands=['chart'])
def send_chart(message):
    bot.reply_to(message, "Генерирам графиката, моля изчакай...")
    if generate_chart():
        with open('silver_chart.png', 'rb') as photo:
            bot.send_photo(message.chat.id, photo)
    else:
        bot.reply_to(message, "Няма достатъчно данни за графика.")


@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    btn_price = types.KeyboardButton("💰 Текуща цена")
    btn_chart = types.KeyboardButton("📊 Графика на тренда")

    markup.add(btn_price, btn_chart)

    bot.send_message(message.chat.id, "Добре дошли в YONA_Silver! Изберете опция:", reply_markup=markup)


@bot.message_handler(func=lambda message: message.text == "💰 Текуща цена")
def btn_price_handler(message):
    send_price(message)


@bot.message_handler(func=lambda message: message.text == "📊 Графика на тренда")
def btn_chart_handler(message):
    send_chart(message)


bot.infinity_polling()
