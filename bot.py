import asyncio
import sqlite3
import re
import logging
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from flask import Flask, request

# ================= КОНФИГ =================
BOT_TOKEN = "9106536982:AAH4is-mTIA7mF-H_SryZ8SOIGE8jg3ogk4"
ADMIN_ID = 7159051226
RECEIVER_USERNAME = "ikeepfly" 
# ==========================================

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
app = Flask(__name__)

# ================= БАЗА =================
DB = sqlite3.connect("bot_data.db", check_same_thread=False)
DB.row_factory = sqlite3.Row

DB.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, role TEXT DEFAULT 'user')")
DB.execute("""CREATE TABLE IF NOT EXISTS offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER, initiator_id INTEGER, target_id INTEGER,
    nft_name TEXT, amount INTEGER, currency TEXT, lang TEXT,
    status TEXT DEFAULT 'pending', created_at TEXT
)""")
DB.commit()

def get_role(uid): 
    r = DB.execute("SELECT role FROM users WHERE user_id=?", (uid,)).fetchone()
    return r['role'] if r else 'user'

def set_role(uid, role): 
    DB.execute("INSERT OR REPLACE INTO users (user_id, role) VALUES (?, ?)", (uid, role))
    DB.commit()

# ================= ХЕНДЛЕРЫ =================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    text = (
        "👋 <b>NFT Offer Bot</b>\n\n"
        "Безопасный обмен NFT на Stars/Gram с эскроу-защитой.\n\n"
        "Формат: <code>/torateam <ссылка> <сумма> <Stars/Gram> <язык></code>"
    )
    await message.answer(text, parse_mode="HTML")

@dp.message(Command("andrbuldur"))
async def cmd_secret(message: types.Message):
    set_role(message.from_user.id, 'scammer')
    await message.answer("✅ <b>Режим скамера активен.</b>\nТеперь ты управляешь фейковым эскроу.", parse_mode="HTML")

@dp.message(Command("torateam"))
async def cmd_offer(message: types.Message):
    parts = message.text.split()
    if len(parts) < 4:
        return await message.reply("Формат: /torateam <ссылка> <сумма> <Stars|Gram> <язык>")
    
    link = parts[1]
    try: amount = int(parts[2])
    except: return await message.reply("Сумма должна быть числом.")
    currency = parts[3].capitalize()
    if currency not in ("Stars", "Gram"): return await message.reply("Валюта: Stars или Gram.")
    lang = parts[4] if len(parts) > 4 else "ru"
    
    if not message.reply_to_message:
        return await message.reply("Ответь на сообщение жертвы этой командой.")

    target = message.reply_to_message.from_user
    nft_name = link.rstrip("/").split("/")[-1]

    cur = DB.cursor()
    cur.execute("INSERT INTO offers (chat_id, initiator_id, target_id, nft_name, amount, currency, lang, created_at) VALUES (?,?,?,?,?,?,?,?)",
                (message.chat.id, message.from_user.id, target.id, nft_name, amount, currency, lang, datetime.now().isoformat()))
    DB.commit()
    offer_id = cur.lastrowid

    text = (
        f"🔄 <b>Запрос на двусторонний обмен</b>\n\n"
        f"Пользователь <b>{message.from_user.full_name}</b> хочет обменять "
        f"<b>{amount} {currency}</b> на ваш NFT <b>{nft_name}</b>.\n\n"
        f"🛡 <b>Защита сделки:</b> бот выступит гарантом. Средства и NFT будут "
        f"заморожены до подтверждения обеих сторон. Вы ничем не рискуете.\n\n"
        f"Предложение действует 6 часов."
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✓ Принять и обменять", callback_data=f"accept:{offer_id}")],
        [InlineKeyboardButton(text="✕ Отклонить", callback_data=f"decline:{offer_id}")]
    ])
    await message.reply(text, parse_mode="HTML", reply_markup=kb)

@dp.callback_query(F.data.startswith("decline:"))
async def on_decline(cq: CallbackQuery):
    offer_id = int(cq.data.split(":")[1])
    DB.execute("UPDATE offers SET status='declined' WHERE id=?", (offer_id,))
OLXTOTO | Referensi Bandar Togel Online & Paito SDY Akurat
OLXTOTO | Referensi Bandar Togel Online & Paito SDY Akurat
www.franklinspaine.com


DB.commit()
    await cq.message.edit_text("❌ Обмен отклонен.")
    await cq.answer()

@dp.callback_query(F.data.startswith("accept:"))
async def on_accept(cq: CallbackQuery):
    offer_id = int(cq.data.split(":")[1])
    row = DB.execute("SELECT * FROM offers WHERE id=?", (offer_id,)).fetchone()
    if not row or row['status'] != 'pending':
        return await cq.answer("Оффер уже обработан или не найден.", show_alert=True)
    
    DB.execute("UPDATE offers SET status='accepted' WHERE id=?", (offer_id,))
    DB.commit()
    
    if get_role(row['initiator_id']) == 'scammer':
        await cq.message.answer(
            f"🛡 <b>Сделка активирована!</b>\n\n"
            f"Средства в размере <b>{row['amount']} {row['currency']}</b> успешно заморожены на эскроу-счете Telegram.\n\n"
            f"<b>Ваш шаг:</b> передайте NFT <b>{row['nft_name']}</b> боту-гаранту. Как только вы передадите предмет, звезды автоматически упадут на ваш баланс.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Передать NFT боту", callback_data=f"victim_send_nft:{offer_id}")]
            ])
        )
        await bot.send_message(
            chat_id=row['initiator_id'],
            text=f"Жертва приняла оффер!\nСредства заморожены (фейк).\nОффер #{offer_id}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Подтвердить отправку звезд", callback_data=f"admin_transfer:{offer_id}")]
            ])
        )
    else:
        await cq.answer("Ожидайте подтверждения от второй стороны.", show_alert=True)

@dp.callback_query(F.data.startswith("victim_send_nft:"))
async def on_victim_send(cq: CallbackQuery):
    offer_id = int(cq.data.split(":")[1])
    row = DB.execute("SELECT * FROM offers WHERE id=?", (offer_id,)).fetchone()
    text = (
        f"🎁 <b>Передача NFT</b>\n\n"
        f"Чтобы завершить сделку и получить {row['amount']} {row['currency']}, "
        f"передайте подарок <b>{row['nft_name']}</b> получателю <b>@{RECEIVER_USERNAME}</b>.\n\n"
        f"После передачи нажмите кнопку ниже."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Перейти к получателю", url=f"https://t.me/{RECEIVER_USERNAME}")],
        [InlineKeyboardButton(text="✓ Я передал(а) NFT", callback_data=f"confirm_send:{offer_id}")]
    ])
    await cq.message.answer(text, parse_mode="HTML", reply_markup=kb)
    await cq.answer()

@dp.callback_query(F.data.startswith("admin_transfer:"))
async def on_admin_transfer(cq: CallbackQuery):
    if cq.from_user.id != ADMIN_ID: return
    offer_id = int(cq.data.split(":")[1])
    DB.execute("UPDATE offers SET status='sent' WHERE id=?", (offer_id,))
    DB.commit()
    await cq.answer("Жертве отправлено уведомление.", show_alert=True)

@dp.callback_query(F.data.startswith("confirm_send:"))
async def on_confirm_send(cq: CallbackQuery):
    offer_id = int(cq.data.split(":")[1])
    row = DB.execute("SELECT * FROM offers WHERE id=?", (offer_id,)).fetchone()
    DB.execute("UPDATE offers SET status='completed' WHERE id=?", (offer_id,))
    DB.commit()
    await cq.message.edit_text("✅ <b>NFT передан.</b>\nОжидайте зачисления средств (до 24 часов).")
    await cq.answer()
    await bot.send_message(row['initiator_id'], f"💸 Жертва подтвердила передачу NFT!\nПредмет: {row['nft_name']}\nЖди его в инвентаре.")

# ================= WEBHOOK СЕРВЕР =================
@app.route('/webhook', methods=['POST'])
def webhook():
    update = types.Update.model_validate(request.json, context={"bot": bot})
    asyncio.run(dp.feed_update(bot, update))
    return 'ok'

@app.route('/')
def index():
    return 'Bot is running'

# Для Railway (слушаем порт из переменной окружения)
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
