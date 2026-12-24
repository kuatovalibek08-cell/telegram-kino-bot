import telebot
import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

bot = telebot.TeleBot("...")

CHANNEL_ID = -1005919495394
CHANNEL_LINK = "https://t.me/+zlf22ZosPucxZGQy"


import json
import os

MOVIES_FILE = "movies.json"
waiting_users = set()


# Kinolar bazasini yuklash
def load_movies():
    if os.path.exists(MOVIES_FILE):
        with open(MOVIES_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    return {}


movies = load_movies()


# Obuna oynasi
def show_subscription(chat_id):
    markup = InlineKeyboardMarkup()

    markup.add(InlineKeyboardButton(
        "📢 Kanalga obuna bo'lish",
        url=CHANNEL_LINK
    ))

    markup.add(InlineKeyboardButton(
        "✅ Obunani tekshirish",
        callback_data="check"
    ))

    bot.send_message(
        chat_id,
        "🎬 Botdan foydalanish uchun kanalimizga obuna bo'ling!",
        reply_markup=markup
    )


# START
@bot.message_handler(commands=['start'])
def start(message):
    waiting_users.discard(message.from_user.id)
    show_subscription(message.chat.id)


# Obunani tekshirish
@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    try:
        status = bot.get_chat_member(
            CHANNEL_ID,
            call.from_user.id
        ).status
        if status in ["member", "administrator", "creator"]:
            bot.answer_callback_query(
                call.id,
                "Obuna tasdiqlandi!"
            )

            waiting_users.add(call.from_user.id)

            bot.send_message(
                call.message.chat.id,
                "✅ Obuna tasdiqlandi!\n\n"
                "🎬 Endi kino kodini yuboring:"
            )

        else:
            bot.answer_callback_query(
                call.id,
                "Avval kanalga obuna bo'ling!",
                show_alert=True
            )

    except Exception as e:
        print("Obuna xatosi:", e)
        bot.answer_callback_query(
            call.id,
            "Obunani tekshirib bo'lmadi.",
            show_alert=True
        )


# Kanalga kino joylanganda kodini saqlash
@bot.channel_post_handler(content_types=['video'])
def save_movie(message):
    if message.chat.id != CHANNEL_ID:
        return

    caption = (message.caption or "").strip()

    if caption.lower().startswith("kino kodi:"):
        code = caption.split(":", 1)[1].strip()
    else:
        code = caption    

    if not code:
        return

    movies[code] = message.video.file_id

    with open(MOVIES_FILE, "w", encoding="utf-8") as file:
        json.dump(movies, file, ensure_ascii=False)

    print("Kino saqlandi:", code)


# Kino kodini qabul qilish
@bot.message_handler(
    func=lambda message:
    message.from_user.id in waiting_users
    and message.text is not None
)
def send_movie(message):
    code = message.text.strip()
    
    if code in movies:
        bot.send_video(
            message.chat.id,
            movies[code],
            caption="🎬 Marhamat, kinongiz!"
        )

        waiting_users.discard(message.from_user.id)

    else:
        bot.send_message(
           message.chat.id,
           "❌ Bunday kino kodi topilmadi. "
           "Kodni qayta yuboring."
        )


print("BOT ISHGA TUSHDI!")

bot.infinity_polling()
