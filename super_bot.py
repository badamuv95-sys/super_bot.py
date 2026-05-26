import telebot
from telebot import types

import requests
import matplotlib.pyplot as plt
from datetime import datetime
import os
import time
import threading

# =========================
# НАСТРОЙКИ
# =========================

BOT_TOKEN = "8734875647:AAFoX3eVqfI4oPRwYtoW-z1GfaRwDv2uWpg"
WEATHER_API = "83beb359483e1c47ebff196e75a2036c"

bot = telebot.TeleBot(BOT_TOKEN)

# =========================
# ГОРОДА
# =========================

cities = {
    "Москва": (55.7558, 37.6173),
    "Тверь": (56.8587, 35.9176),
    "Торжок": (57.0413, 34.9621),
    "Вышний Волочёк": (57.5913, 34.5606)
}

# =========================
# AI СОВЕТЫ
# =========================

def ai_advice(temp, weather, wind):

    text = ""

    if temp < 0:
        text += "🧥 Очень холодно.\n"
    elif temp < 10:
        text += "🧥 Холодно.\n"
    elif temp < 20:
        text += "👕 Нормальная погода.\n"
    else:
        text += "☀ Тепло.\n"

    if "дожд" in weather:
        text += "☔ Возьми зонтик.\n"
    else:
        text += "😎 Без зонта.\n"

    if wind > 15:
        text += "⚠ Сильный ветер!\n"

    return text

# =========================
# КАК ОДЕТЬСЯ
# =========================

def clothes_advice(temp, weather, wind):

    clothes = ""

    if temp <= -20:

        clothes += (
            "🥶 Очень холодно\n\n"
            "🧥 Тёплый пуховик\n"
            "🧤 Зимние перчатки\n"
            "🧣 Шарф\n"
            "🧢 Шапка\n"
            "👢 Зимние ботинки\n"
            "🧦 Тёплые носки\n"
            "👖 Термоштаны\n"
        )

    elif temp <= -10:

        clothes += (
            "❄ Холодно\n\n"
            "🧥 Зимняя куртка\n"
            "🧤 Перчатки\n"
            "🧣 Шарф\n"
            "🧢 Шапка\n"
            "👢 Тёплая обувь\n"
        )

    elif temp <= 0:

        clothes += (
            "🌨 Прохладно\n\n"
            "🧥 Куртка\n"
            "👖 Джинсы\n"
            "👟 Закрытая обувь\n"
            "🧣 Лёгкий шарф\n"
        )

    elif temp <= 10:

        clothes += (
            "🍃 Свежо\n\n"
            "🧥 Лёгкая куртка\n"
            "👕 Худи или кофта\n"
            "👖 Джинсы\n"
            "👟 Кроссовки\n"
        )

    elif temp <= 18:

        clothes += (
            "🙂 Комфортно\n\n"
            "👕 Футболка\n"
            "🧥 Ветровка\n"
            "👖 Джинсы\n"
            "👟 Кроссовки\n"
        )

    elif temp <= 25:

        clothes += (
            "☀ Тепло\n\n"
            "👕 Футболка\n"
            "🩳 Шорты\n"
            "👟 Кеды\n"
            "🕶 Очки\n"
        )

    else:

        clothes += (
            "🔥 Жарко\n\n"
            "👕 Лёгкая футболка\n"
            "🩳 Шорты\n"
            "🧢 Кепка\n"
            "🕶 Очки\n"
            "💧 Возьми воду\n"
        )

    # ДОЖДЬ

    if "дожд" in weather:

        clothes += (
            "\n☔ Возможен дождь\n"
            "☂ Возьми зонтик\n"
            "🧥 Непромокаемая куртка\n"
        )

    # СНЕГ

    if "снег" in weather:

        clothes += (
            "\n❄ Идёт снег\n"
            "👢 Лучше тёплую обувь\n"
        )

    # ВЕТЕР

    if wind >= 15:

        clothes += (
            "\n🌬 Очень сильный ветер\n"
            "🧥 Надень ветровку\n"
        )

    elif wind >= 8:

        clothes += (
            "\n💨 На улице ветрено\n"
            "🧥 Лёгкая куртка не помешает\n"
        )

    # СОЛНЦЕ

    if "ясно" in weather:

        clothes += (
            "\n☀ Солнечно\n"
            "🕶 Можно взять очки\n"
        )

    return clothes

# =========================
# ПОЛУЧЕНИЕ ПОГОДЫ
# =========================

def get_weather(city_ru, lat, lon):

    try:

        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={lat}&lon={lon}"
            f"&appid={WEATHER_API}"
            f"&units=metric&lang=ru"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        temp = data["main"]["temp"]
        feels = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        weather = data["weather"][0]["description"]
        wind = data["wind"]["speed"]
        icon = data["weather"][0]["icon"]

        advice = ai_advice(temp, weather, wind)

        clothes = clothes_advice(temp, weather, wind)

        text = (
            f"🏙 {city_ru}\n\n"
            f"🌡 Температура: {temp}°C\n"
            f"🤔 Ощущается: {feels}°C\n"
            f"💧 Влажность: {humidity}%\n"
            f"🌬 Ветер: {wind} м/с\n"
            f"☁ Погода: {weather}\n\n"
            f"🤖 AI советы:\n{advice}\n"
            f"👕 Как одеться:\n{clothes}"
        )

        image_url = f"https://openweathermap.org/img/wn/{icon}@4x.png"

        return text, image_url

    except Exception as e:

        print("WEATHER ERROR:", e)

        return None

# =========================
# ГРАФИК ТЕМПЕРАТУРЫ
# =========================

def create_temp_graph(lat, lon, city_name):

    try:

        url = (
            f"https://api.openweathermap.org/data/2.5/forecast"
            f"?lat={lat}&lon={lon}"
            f"&appid={WEATHER_API}"
            f"&units=metric"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        if "list" not in data:
            return None

        temps = []
        times = []

        for item in data["list"][:8]:

            temps.append(item["main"]["temp"])
            times.append(item["dt_txt"][11:16])

        plt.figure(figsize=(8, 4))

        plt.plot(times, temps, marker='o')

        plt.title(city_name)

        plt.xlabel("Время")
        plt.ylabel("Температура °C")

        plt.grid()

        filename = f"{city_name}.png"

        plt.savefig(filename)

        plt.close()

        return filename

    except Exception as e:

        print("GRAPH ERROR:", e)

        return None

# =========================
# КНОПКИ
# =========================

def city_keyboard():

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    for city in cities:
        markup.add(city)

    return markup

# =========================
# START
# =========================

@bot.message_handler(commands=['start'])
def start(message):

    bot.send_message(
        message.chat.id,
        "🌤 Выбери город:",
        reply_markup=city_keyboard()
    )

# =========================
# ГОРОДА
# =========================

@bot.message_handler(func=lambda m: True)
def city_weather(message):

    try:

        print("Получено сообщение:", message.text)

        city_input = message.text.lower().replace("ё", "е").strip()

        city = None

        for c in cities:

            if c.lower().replace("ё", "е") == city_input:

                city = c
                break

        if city is None:

            bot.send_message(
                message.chat.id,
                "❌ Такого города нет"
            )

            return

        lat, lon = cities[city]

        result = get_weather(city, lat, lon)

        if not result:

            bot.send_message(
                message.chat.id,
                "⚠ Ошибка получения погоды"
            )

            return

        text, image_url = result

        bot.send_photo(
            message.chat.id,
            image_url
        )

        bot.send_message(
            message.chat.id,
            text
        )

        graph = create_temp_graph(lat, lon, city)

        if graph and os.path.exists(graph):

            with open(graph, "rb") as photo:

                bot.send_photo(
                    message.chat.id,
                    photo,
                    caption="📊 График температуры"
                )

            os.remove(graph)

    except Exception as e:

        print("CITY ERROR:", e)

        bot.send_message(
            message.chat.id,
            "⚠ Произошла ошибка"
        )

# =========================
# ПОДПИСКА
# =========================

subscribers = set()

@bot.message_handler(commands=['subscribe'])
def subscribe(message):

    subscribers.add(message.chat.id)

    bot.send_message(
        message.chat.id,
        "🔔 Подписка включена"
    )

# =========================
# ДОЖДЬ
# =========================

def rain_notifications():

    while True:

        try:

            for user in subscribers:

                for city, (lat, lon) in cities.items():

                    try:

                        url = (
                            f"https://api.openweathermap.org/data/2.5/weather"
                            f"?lat={lat}&lon={lon}"
                            f"&appid={WEATHER_API}"
                            f"&units=metric&lang=ru"
                        )

                        response = requests.get(url, timeout=10)

                        data = response.json()

                        weather = data["weather"][0]["description"]

                        if "дожд" in weather:

                            bot.send_message(
                                user,
                                f"☔ Дождь в городе {city}"
                            )

                    except Exception as e:

                        print("RAIN ERROR:", e)

            time.sleep(3600)

        except Exception as e:

            print("THREAD ERROR:", e)

            time.sleep(60)

# =========================
# УТРЕННИЙ ПРОГНОЗ
# =========================

def morning_report():

    while True:

        try:

            now = datetime.now()

            if now.hour == 8 and now.minute == 0:

                for user in subscribers:

                    text = "🌅 Утренний прогноз:\n\n"

                    for city, (lat, lon) in cities.items():

                        result = get_weather(city, lat, lon)

                        if result:

                            text += result[0] + "\n\n"

                    bot.send_message(user, text)

                time.sleep(60)

            time.sleep(20)

        except Exception as e:

            print("MORNING ERROR:", e)

            time.sleep(60)

# =========================
# ПОТОКИ
# =========================

threading.Thread(
    target=rain_notifications,
    daemon=True
).start()

threading.Thread(
    target=morning_report,
    daemon=True
).start()

# =========================
# ЗАПУСК
# =========================

print("Бот запущен...")

while True:

    try:

        bot.infinity_polling(
            skip_pending=True,
            timeout=20,
            long_polling_timeout=20
        )

    except Exception as e:

        print("POLLING ERROR:", e)

        time.sleep(5)