import asyncio
import os
import sqlite3
import zipfile
from pathlib import Path
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
SUPPORT = os.getenv("SUPPORT_URL", "https://t.me/your_username")
ARCHIVE = Path(os.getenv("COURSE_ARCHIVE", "course_materials.zip"))
router = Router()
DB = "groza_it.sqlite3"


def buttons(items):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=a, callback_data=b)] for a, b in items
        ]
    )


def menu():
    return buttons(
        [
            ("📚 Курсы", "courses"),
            ("👤 Профиль", "profile"),
            ("💬 Поддержка", "support"),
            ("🎁 Бонус и промокоды", "bonus"),
        ]
    )


def db():
    c = sqlite3.connect(DB)
    c.execute(
        "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, paid INTEGER DEFAULT 0, bonus INTEGER DEFAULT 0)"
    )
    c.commit()
    return c


def ensure(uid):
    c = db()
    c.execute("INSERT OR IGNORE INTO users(id) VALUES(?)", (uid,))
    c.commit()
    return c


@router.message(CommandStart())
async def start(m: Message):
    ensure(m.from_user.id)
    await m.answer(
        "⚡ GROZA IT\n\nПривет! Выберите нужный раздел:", reply_markup=menu()
    )


@router.callback_query(F.data == "support")
async def support(c: CallbackQuery):
    await c.message.answer("💬 Поддержка: " + SUPPORT)
    await c.answer()


@router.callback_query(F.data == "courses")
async def courses(c: CallbackQuery):
    text = """🐍 Python Developer\n\nПолный практический курс Python с нуля.\n\nЧто внутри:\n• основы Python и синтаксис;\n• переменные, условия, циклы и функции;\n• списки, словари, строки и файлы;\n• обработка ошибок и структура проектов;\n• практические задания после уроков;\n• 3 промежуточных проекта;\n• итоговый проект Task Manager.\n\nПосле курса вы сможете создавать программы, автоматизировать задачи, работать с данными и собирать собственные Python-проекты.\n\nСтоимость: 5 560 ₽\n\n🎁 После активации скидки вы получите HTML + CSS бесплатно."""
    await c.message.edit_text(
        text,
        reply_markup=buttons(
            [("🎁 Активировать скидку 50%", "activate"), ("⬅️ В меню", "home")]
        ),
    )
    await c.answer()


@router.callback_query(F.data == "activate")
async def activate(c: CallbackQuery):
    x = ensure(c.from_user.id)
    x.execute("UPDATE users SET bonus=1 WHERE id=?", (c.from_user.id,))
    x.commit()
    text = """🎁 Скидка 50% активирована!\n\nВ комплект входит:\n\n🐍 Python Developer — 30 уроков, практика, 3 проекта и итоговый Task Manager.\n\n🌐 HTML + CSS — полностью бесплатный бонусный курс по созданию сайтов: структура страниц, стили, блоки, формы и адаптивная вёрстка.\n\nПосле обучения вы сможете создавать Python-программы, автоматизировать задачи, собирать собственные проекты и делать сайты.\n\nИтоговая стоимость: 2 780 ₽"""
    await c.message.edit_text(
        text,
        reply_markup=buttons([("💳 Перейти к оплате", "pay"), ("⬅️ В меню", "home")]),
    )
    await c.answer()


@router.callback_query(F.data == "bonus")
async def bonus(c: CallbackQuery):
    await c.message.edit_text(
        "🎁 Бонус и промокоды\n\nВыберите действие:",
        reply_markup=buttons(
            [
                ("🎁 Бонус", "bonus_info"),
                ("🔑 Промокод", "promo"),
                ("⬅️ В меню", "home"),
            ]
        ),
    )
    await c.answer()


@router.callback_query(F.data == "bonus_info")
async def bonus_info(c: CallbackQuery):
    await c.message.edit_text(
        "🎁 Бесплатный бонус\n\nHTML + CSS: создание страниц, стилизация элементов, формы и адаптивная вёрстка. Бонус доступен вместе с Python Developer.",
        reply_markup=buttons(
            [("🎁 Активировать скидку", "activate"), ("⬅️ Назад", "bonus")]
        ),
    )
    await c.answer()


@router.callback_query(F.data == "promo")
async def promo(c: CallbackQuery):
    await c.message.edit_text(
        "🔑 Промокод\n\nВведите промокод отдельным сообщением в формате:\n/promo GROZA50",
        reply_markup=buttons([("⬅️ Назад", "bonus")]),
    )
    await c.answer()


@router.callback_query(F.data == "pay")
async def pay(c: CallbackQuery):
    await c.message.edit_text(
        "💳 Оплата\n\nPython Developer + HTML + CSS\nСтоимость: 2 780 ₽",
        reply_markup=buttons(
            [
                ("💳 Банковская карта", "paid"),
                ("₿ Криптовалюта", "paid"),
                ("⭐ Telegram Stars", "paid"),
                ("⬅️ Назад", "courses"),
            ]
        ),
    )
    await c.answer()


@router.callback_query(F.data == "paid")
async def paid(c: CallbackQuery):
    x = ensure(c.from_user.id)
    x.execute("UPDATE users SET paid=1 WHERE id=?", (c.from_user.id,))
    x.commit()
    await c.message.edit_text(
        "✅ Оплата подтверждена в локальном тестовом режиме.",
        reply_markup=buttons(
            [("📦 Получить курсы", "download"), ("👤 Профиль", "profile")]
        ),
    )
    await c.answer()


@router.callback_query(F.data == "profile")
async def profile(c: CallbackQuery):
    u = (
        ensure(c.from_user.id)
        .execute("SELECT paid,bonus FROM users WHERE id=?", (c.from_user.id,))
        .fetchone()
    )
    await c.message.edit_text(
        f'👤 Профиль GROZA IT\n\nTelegram ID: {c.from_user.id}\nСтатус покупки: {"Оплачено" if u[0] else "Не оплачено"}\nБонус: {"активирован" if u[1] else "доступен"}',
        reply_markup=buttons(
            [("📦 Получить курсы", "download"), ("⬅️ В меню", "home")]
        ),
    )
    await c.answer()


@router.callback_query(F.data == "download")
async def download(c: CallbackQuery):
    if (
        not ensure(c.from_user.id)
        .execute("SELECT paid FROM users WHERE id=?", (c.from_user.id,))
        .fetchone()[0]
    ):
        return await c.answer("Сначала оплатите курс", show_alert=True)
    if not ARCHIVE.exists():
        with zipfile.ZipFile(ARCHIVE, "w") as z:
            z.writestr("README.txt", "GROZA IT materials")
    await c.message.answer_document(
        FSInputFile(ARCHIVE), caption="📦 Материалы GROZA IT"
    )
    await c.answer()


@router.callback_query(F.data == "home")
async def home(c: CallbackQuery):
    await c.message.edit_text(
        "⚡ GROZA IT\n\nВыберите нужный раздел:", reply_markup=menu()
    )
    await c.answer()


async def main():
    if not TOKEN:
        raise RuntimeError("Укажите BOT_TOKEN в .env")
    print("GROZA IT bot запущен. Откройте бота в Telegram и отправьте /start.")
    d = Dispatcher()
    d.include_router(router)
    await d.start_polling(Bot(TOKEN))


if __name__ == "__main__":
    asyncio.run(main())
