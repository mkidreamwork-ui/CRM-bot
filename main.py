import asyncio
import os
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

db = sqlite3.connect("crm.db")
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)
""")
db.commit()

def add_student(name):
    cursor.execute("INSERT INTO students (name) VALUES (?)", (name,))
    db.commit()

def get_students():
    cursor.execute("SELECT * FROM students")
    return cursor.fetchall()

@dp.message(F.text == "/start")
async def start(msg: Message):
    if msg.from_user.id == ADMIN_ID:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Добавить ученика", callback_data="add")],
            [InlineKeyboardButton(text="📋 Список учеников", callback_data="list")]
        ])
        await msg.answer("CRM-панель", reply_markup=kb)
    else:
        await msg.answer("Ты ученик. Ожидай сообщений от преподавателя.")

@dp.callback_query(F.data == "add")
async def add(call):
    await call.message.answer("Напиши имя ученика:")
    dp.message.register(save_student)

async def save_student(msg: Message):
    add_student(msg.text)
    await msg.answer("✅ Ученик добавлен")
    dp.message.handlers.pop()

@dp.callback_query(F.data == "list")
async def list_students(call):
    students = get_students()
    if not students:
        await call.message.answer("Учеников пока нет")
        return
    text = "👥 Ученики:\n\n"
    for s in students:
        text += f"{s[0]}. {s[1]}\n"
    await call.message.answer(text)

async def main():
    await dp.start_polling(bot)

asyncio.run(main())
