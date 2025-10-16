import telebot
from telebot import types

# 🔧 Sozlamalar
TOKEN = "7786303757:AAE-vrzxkVF7n0cTpYi__-yMxIE8hph7NE0"
OWNER_ID = 6968399046  # faqat siz uchun menyu

bot = telebot.TeleBot(TOKEN)

# 🛍️ Mahsulotlar saqlanadigan joy
products = []  # {"id": 1, "name": "Nom", "price": "Narx", "photo": "URL"}
carts = {}

# 🔘 Asosiy menyu
def main_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🛒 Mahsulotlar", "🛍 Savat")
    kb.row("➕ Mahsulot qo‘shish", "⚙️ Sozlamalar")
    kb.row("📞 Murojaat")
    return kb


# 🏠 /start buyrug‘i
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "🛍 Salom! Bu shopping bot.\nMahsulotlarni ko‘rish yoki qo‘shish mumkin 👇",
        reply_markup=main_menu()
    )


# 🔘 Tugmalar orqali boshqarish
@bot.message_handler(func=lambda m: True)
def menu_handler(message):
    uid = message.chat.id
    text = message.text

    # 🛒 Mahsulotlar
    if text == "🛒 Mahsulotlar":
        if not products:
            bot.send_message(uid, "Hozircha mahsulotlar yo‘q.")
        else:
            for p in products:
                caption = f"📦 {p['name']}\n💵 Narx: {p['price']}"
                bot.send_photo(uid, p['photo'], caption=caption)
                kb = types.InlineKeyboardMarkup()
                kb.add(types.InlineKeyboardButton("🛍 Savatga qo‘shish", callback_data=f"add_{p['id']}"))
                bot.send_message(uid, "Tanlang:", reply_markup=kb)

    # 🛍 Savat
    elif text == "🛍 Savat":
        user_cart = carts.get(uid, [])
        if not user_cart:
            bot.send_message(uid, "👜 Savatingiz bo‘sh.")
        else:
            msg = "🛍 Sizning savatingiz:\n\n"
            for item in user_cart:
                msg += f"📦 {item['name']} — 💵 {item['price']}\n"
            bot.send_message(uid, msg)

    # ➕ Mahsulot qo‘shish (faqat egaga)
    elif text == "➕ Mahsulot qo‘shish":
        if uid == OWNER_ID:
            bot.send_message(uid, "Mahsulot nomini yuboring:")
            bot.register_next_step_handler(message, add_name)
        else:
            bot.send_message(uid, "Bu bo‘lim faqat egasi uchun.")

    # ⚙️ Sozlamalar (faqat egaga)
    elif text == "⚙️ Sozlamalar":
        if uid == OWNER_ID:
            bot.send_message(uid, "🔧 Egaga maxsus bo‘lim:\n- Mahsulotlarni o‘chirishingiz mumkin.\n- Yangi qo‘shishingiz mumkin.")
        else:
            bot.send_message(uid, "Bu bo‘lim faqat egasi uchun.")

    # 📞 Murojaat
    elif text == "📞 Murojaat":
        bot.send_message(uid, "Savollaringiz bo‘lsa: @FREESTYLECPM ga yozing.")


# 🔹 Mahsulot qo‘shish bosqichlari
def add_name(message):
    name = message.text
    bot.send_message(message.chat.id, "Mahsulot narxini yozing:")
    bot.register_next_step_handler(message, add_price, name)

def add_price(message, name):
    price = message.text
    bot.send_message(message.chat.id, "Mahsulot rasmini yuboring (rasm URL yoki fayl sifatida).")
    bot.register_next_step_handler(message, add_photo, name, price)

def add_photo(message, name, price):
    if message.photo:
        file_info = bot.get_file(message.photo[-1].file_id)
        photo_url = f"https://api.telegram.org/file/bot{TOKEN}/{file_info.file_path}"
    else:
        photo_url = message.text

    pid = len(products) + 1
    products.append({"id": pid, "name": name, "price": price, "photo": photo_url})
    bot.send_message(message.chat.id, f"✅ Mahsulot qo‘shildi: {name}")

# 🔹 Inline tugma ishlashi
@bot.callback_query_handler(func=lambda c: c.data.startswith("add_"))
def add_to_cart(call):
    uid = call.message.chat.id
    pid = int(call.data.split("_")[1])
    prod = next((p for p in products if p["id"] == pid), None)
    if not prod:
        bot.answer_callback_query(call.id, "Mahsulot topilmadi.")
        return

    carts.setdefault(uid, []).append(prod)
    bot.answer_callback_query(call.id, "🛍 Savatga qo‘shildi!")


# 🔁 Botni ishga tushirish
print("🤖 Shopping bot ishga tushdi...")
bot.infinity_polling() 
