import asyncio
import os
import sqlite3
import zipfile
import time
import aiohttp
from aiohttp import web
from pathlib import Path
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart, Command
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.types import (
    Message,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
    LabeledPrice,
    PreCheckoutQuery,
)
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8821070576"))
SUPPORT = os.getenv("SUPPORT_URL", "https://t.me/your_username")
CARD_DETAILS = os.getenv("CARD_DETAILS", "РЕКВИЗИТЫ_ДЛЯ_ЗАМЕНЫ")
USDT_DETAILS = os.getenv("USDT_DETAILS", "СЕТЬ_И_АДРЕС_USDT_ДЛЯ_ЗАМЕНЫ")
TONAPI_TOKEN = os.getenv("TONAPI_TOKEN", "")
LAVA_API_KEY = os.getenv("LAVA_API_KEY", "")
LAVA_WEBHOOK_KEY = os.getenv("LAVA_WEBHOOK_KEY", "")
LAVA_OFFER_ID = os.getenv("LAVA_OFFER_ID", "")
USDT_AMOUNT = float(os.getenv("USDT_AMOUNT", "34"))
USDT_MASTER = "EQCxE6mUtQJKFnGfaROTKOt1lZbDiiX1kCixRv7Nw2Id_s"
STARS_PRICE = int(os.getenv("STARS_PRICE", "2780"))
ARCHIVE = Path(os.getenv("COURSE_ARCHIVE", "course_materials.zip"))
GUIDE_README = Path(os.getenv("GUIDE_README", "README_course.txt"))
GUIDE_VIDEO = Path(os.getenv("GUIDE_VIDEO", "montage_changed_voice.mp4"))
COURSE_CHANNEL = "https://t.me/+KnoETUlYDaY2YTUy"
PUBLIC_CHANNEL = "https://t.me/groza_it"
DOCS = [("🔒 Политика конфиденциальности", "privacy_policy.pdf"), ("📜 Публичная оферта", "public_offer.pdf"), ("📘 Пользовательское соглашение", "user_agreement.pdf"), ("↩️ Политика возврата средств", "refund_policy.pdf")]
router = Router()
DB = "groza_it.sqlite3"


def buttons(items):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=a, callback_data=b)] for a, b in items
        ]
    )

def bottom_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Курсы"), KeyboardButton(text="👤 Профиль")],
            [KeyboardButton(text="💬 Поддержка"), KeyboardButton(text="🎁 Бонус и промокоды")],
            [KeyboardButton(text="📄 Документация"), KeyboardButton(text="Наш канал")],
        ], resize_keyboard=True, is_persistent=True
    )

def profile_buttons(items):
    rows = [[InlineKeyboardButton(text=a, callback_data=b)] for a, b in items]
    rows.append([InlineKeyboardButton(text="📚 Канал с курсом и гайдом", url=COURSE_CHANNEL)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Курсы", callback_data="courses")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data="profile")],
        [InlineKeyboardButton(text="💬 Поддержка", callback_data="support")],
        [InlineKeyboardButton(text="🎁 Бонус и промокоды", callback_data="bonus")],
        [InlineKeyboardButton(text="Наш канал", url=PUBLIC_CHANNEL)],
    ])


def db():
    c = sqlite3.connect(DB)
    c.execute(
        "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, paid INTEGER DEFAULT 0, bonus INTEGER DEFAULT 0)"
    )
    c.execute("CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, method TEXT, status TEXT DEFAULT 'pending', created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    try:
        c.execute("ALTER TABLE payments ADD COLUMN comment TEXT DEFAULT ''")
    except sqlite3.OperationalError:
        pass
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
        "⚡ GROZA IT\n\nПривет!\n\nЧтобы забрать свой курс по Python с секретным бонусом:\n\n1. Нажми «📚 Курсы» в нижнем меню.\n2. Нажми «🎁 Активировать скидку».\n\nПосле активации ты увидишь специальную цену и бонусный курс HTML + CSS.", reply_markup=bottom_menu()
    )

@router.message(F.text == "📚 Курсы")
async def courses_menu(m: Message):
    await m.answer("🐍 Python Developer\n\nПолный практический курс Python с нуля.\n\nЧто внутри:\n• основы Python и синтаксис;\n• переменные, условия, циклы и функции;\n• списки, словари, строки и файлы;\n• практические задания;\n• 3 промежуточных проекта;\n• итоговый проект Task Manager.\n\nПосле курса вы сможете создавать программы, автоматизировать задачи и собирать собственные Python-проекты.\n\nСтоимость: 5 560 ₽\n\n🎁 После активации скидки HTML + CSS будет бесплатным.", reply_markup=buttons([("🎁 Активировать скидку 50%", "activate"), ("⬅️ В меню", "home")]))

@router.message(F.text == "💬 Поддержка")
async def support_menu(m: Message):
    await m.answer("💬 Поддержка: " + SUPPORT, reply_markup=bottom_menu())

@router.message(F.text == "Наш канал")
async def public_channel_menu(m: Message):
    await m.answer("Наш канал: https://t.me/groza_it", reply_markup=bottom_menu())

@router.message(F.text == "🎁 Бонус и промокоды")
async def bonus_menu(m: Message):
    await m.answer("🎁 Бонус и промокоды\n\nВыберите действие:", reply_markup=buttons([("🎁 Бонус", "bonus_info"), ("🔑 Промокод", "promo"), ("⬅️ В меню", "home")]))

@router.message(F.text == "📄 Документация")
async def documentation_menu(m: Message):
    await m.answer("📄 Документация GROZA IT\n\nВыберите документ:", reply_markup=buttons([(name, f"doc:{filename}") for name, filename in DOCS]))

@router.callback_query(F.data.startswith("doc:"))
async def document_download(c: CallbackQuery):
    filename = c.data.split(":", 1)[1]
    if filename not in {item[1] for item in DOCS}: return await c.answer("Документ не найден", show_alert=True)
    path = Path(filename)
    if not path.exists(): return await c.answer("Документ временно недоступен", show_alert=True)
    await c.message.answer_document(FSInputFile(path), caption="📄 Документ GROZA IT")
    await c.answer()


@router.callback_query(F.data == "support")
async def support(c: CallbackQuery):
    await c.message.answer("💬 Поддержка: " + SUPPORT)
    await c.answer()


@router.callback_query(F.data == "courses")
async def courses(c: CallbackQuery):
    text = """🐍 Python Developer\n\nПолный практический курс Python с нуля.\n\nЧто внутри:\n• основы Python и синтаксис;\n• переменные, условия, циклы и функции;\n• списки, словари, строки и файлы;\n• обработка ошибок и структура проектов;\n• практические задания после уроков;\n• 3 промежуточных проекта;\n• итоговый проект Task Manager.\n\nПосле курса вы сможете создавать программы, автоматизировать задачи, работать с данными и собирать собственные Python-проекты.\n\nСтоимость: 5 560 ₽\n\n🎁 После активации скидки вы получите HTML + CSS бесплатно."""
    await c.message.edit_text(
        text,
        reply_markup=profile_buttons(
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
                ("💳 Оплатить картой / СБП", "paid"),
                ("₿ Криптовалюта (USDT)", "pay_usdt"),
                ("⭐ Telegram Stars", "pay_stars"),
                ("⬅️ Назад", "courses"),
            ]
        ),
    )
    await c.answer()

# Экран оплаты намеренно использует только платёжные кнопки и кнопку возврата.


@router.callback_query(F.data == "paid")
async def paid(c: CallbackQuery):
    if not LAVA_API_KEY or not LAVA_OFFER_ID:
        await c.answer("Оплата временно настраивается", show_alert=True)
        return
    user_email = f"tg_{c.from_user.id}@groza-it.local"
    payload = {"email": user_email, "offerId": LAVA_OFFER_ID, "currency": "RUB", "amount": 2780,
               "successful_return_url": "https://groza-it-web.onrender.com/",
               "failure_return_url": "https://groza-it-web.onrender.com/"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post("https://gate.lava.top/api/v3/invoice", headers={"X-Api-Key": LAVA_API_KEY, "Accept": "application/json"}, json=payload, timeout=20) as response:
                data = await response.json(content_type=None)
                if response.status >= 400:
                    raise RuntimeError(f"Lava API {response.status}: {data}")
        payment_url = data.get("paymentUrl") or data.get("payment_url") or data.get("url") or data.get("link")
        invoice_id = data.get("invoiceId") or data.get("invoice_id") or data.get("id")
        if not payment_url:
            raise RuntimeError(f"Lava response has no payment URL: {data}")
        x = ensure(c.from_user.id)
        x.execute("INSERT INTO payments(user_id,method,status,comment) VALUES(?,?,?,?)", (c.from_user.id, "Lava.top", "pending", str(invoice_id or user_email)))
        x.commit()
        await c.message.edit_text("💳 Оплата через Lava.top\n\nПосле оплаты доступ будет выдан автоматически.", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Перейти к оплате", url=payment_url)], [InlineKeyboardButton(text="⬅️ Назад", callback_data="pay")]]))
    except Exception as exc:
        print(f"Lava invoice error: {exc}")
        await c.answer("Не удалось создать счёт. Попробуйте позже.", show_alert=True)
    await c.answer()

@router.callback_query(F.data.in_({"pay_usdt", "pay_stars"}))
async def alternative_payment(c: CallbackQuery):
    method = "USDT" if c.data == "pay_usdt" else "Telegram Stars"
    if method == "Telegram Stars":
        if STARS_PRICE <= 0:
            x = ensure(c.from_user.id)
            x.execute("INSERT INTO payments(user_id,method,status) VALUES(?,?,?)", (c.from_user.id, "Telegram Stars (0 тест)", "paid"))
            x.execute("UPDATE users SET paid=1 WHERE id=?", (c.from_user.id,)); x.commit()
            await c.message.answer("✅ Тестовая оплата на 0 Stars подтверждена. Курс отправляется автоматически.")
            if not ARCHIVE.exists():
                with zipfile.ZipFile(ARCHIVE, "w") as z: z.writestr("README.txt", "GROZA IT materials")
            await c.message.answer_document(FSInputFile(ARCHIVE), caption="📦 Ваш курс GROZA IT")
            await c.answer()
            return
        await c.message.answer_invoice(
            title="GROZA IT — Python Developer",
            description="Python Developer + бесплатный бонус HTML + CSS",
            payload=f"groza_course:{c.from_user.id}",
            currency="XTR",
            prices=[LabeledPrice(label="Python Developer + HTML + CSS", amount=STARS_PRICE)],
        )
        await c.answer()
        return
    x = ensure(c.from_user.id)
    comment = f"GROZA-{c.from_user.id}-{int(time.time())}"
    x.execute("INSERT INTO payments(user_id,method,status,comment) VALUES(?,?,?,?)", (c.from_user.id, method, "pending", comment)); x.commit()
    details = f"Сумма: {USDT_AMOUNT:g} USDT\nСеть: TON\nАдрес: {USDT_DETAILS}\nКомментарий: {comment}\n\nПосле перевода бот автоматически проверит оплату."
    await c.message.edit_text(f"{('₿' if method == 'USDT' else '⭐')} Оплата: {method}\n\nСтоимость: 2 780 ₽\n\n{details}\n\nПосле подтверждения оплаты администратором курс будет выдан автоматически.", reply_markup=buttons([("⬅️ Назад", "pay")]))
    await c.answer()

@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    if query.currency == "XTR" and query.invoice_payload.startswith("groza_course:") and query.total_amount == STARS_PRICE:
        await query.answer(ok=True)
    else:
        await query.answer(ok=False, error_message="Не удалось проверить параметры заказа.")

@router.message(F.successful_payment)
async def successful_payment(m: Message):
    payment = m.successful_payment
    if payment.currency != "XTR" or not payment.invoice_payload.startswith("groza_course:"):
        return
    x = ensure(m.from_user.id)
    x.execute("INSERT INTO payments(user_id,method,status) VALUES(?,?,?)", (m.from_user.id, "Telegram Stars", "paid"))
    x.execute("UPDATE users SET paid=1 WHERE id=?", (m.from_user.id,)); x.commit()
    await m.answer("✅ Оплата Stars подтверждена. Курс отправляется автоматически.")
    await m.answer("✅ Оплата подтверждена! Отправляю ZIP-архив курса.")
    await send_archive(m.bot, m.chat.id)
    await m.answer("🎬 Текстовый гайд и видео находятся в закрытом канале:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="📚 Перейти в канал", url=COURSE_CHANNEL)]]))

async def send_course_materials(target: Message):
    if not ARCHIVE.exists():
        with zipfile.ZipFile(ARCHIVE, "w") as z: z.writestr("README.txt", "GROZA IT materials")
    await target.answer_document(FSInputFile(ARCHIVE), caption="📦 Архив курса GROZA IT")
    if GUIDE_README.exists():
        await target.answer_document(FSInputFile(GUIDE_README), caption="📄 Гайд по началу обучения")
    if GUIDE_VIDEO.exists():
        await target.answer_video(FSInputFile(GUIDE_VIDEO), caption="🎬 Видео-гайд по обучению")

async def send_archive(bot: Bot, chat_id: int):
    if not ARCHIVE.exists():
        with zipfile.ZipFile(ARCHIVE, "w") as z: z.writestr("README.txt", "GROZA IT materials")
    await bot.send_document(chat_id, FSInputFile(ARCHIVE), caption="📦 Курс GROZA IT")

async def send_guide(target: Message):
    if GUIDE_README.exists():
        await target.answer_document(FSInputFile(GUIDE_README), caption="📄 Гайд по началу обучения")
    if GUIDE_VIDEO.exists():
        await target.answer_video(FSInputFile(GUIDE_VIDEO), caption="🎬 Видео-гайд по обучению")

@router.message(F.content_type.in_({"photo", "document"}))
async def receipt(m: Message):
    x = ensure(m.from_user.id)
    row = x.execute("SELECT id FROM payments WHERE user_id=? AND method='card' AND status='receipt_required' ORDER BY id DESC LIMIT 1", (m.from_user.id,)).fetchone()
    if not row: return
    x.execute("UPDATE payments SET status='receipt_sent' WHERE id=?", (row[0],)); x.commit()
    await m.answer("✅ Чек получен. Я проверю перевод и выдам курс после подтверждения.")
    await m.bot.send_message(ADMIN_ID, f"🧾 Новый чек на проверку\nПользователь: {m.from_user.id}\nПлатёж: {row[0]}", reply_markup=buttons([("✅ Подтвердить оплату", f"approve:{row[0]}"), ("❌ Отклонить", f"reject:{row[0]}")]))
    await m.copy_to(ADMIN_ID, caption=f"Чек по платежу #{row[0]} от пользователя {m.from_user.id}")

@router.message(Command("admin"))
async def admin(m: Message):
    if m.from_user.id != ADMIN_ID: return
    x = db()
    users = x.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    bonuses = x.execute("SELECT COUNT(*) FROM users WHERE bonus=1").fetchone()[0]
    paid = x.execute("SELECT COUNT(*) FROM users WHERE paid=1").fetchone()[0]
    payments = x.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
    stars = x.execute("SELECT COUNT(*) FROM payments WHERE method='Telegram Stars' AND status='paid'").fetchone()[0]
    text = f"🛠 Админ-панель GROZA IT\n\n👥 Запустили бота: {users}\n🎁 Активировали бонус: {bonuses}\n💰 Оплатили курс: {paid}\n🧾 Всего платежей: {payments}\n⭐ Успешных оплат Stars: {stars}"
    await m.answer(text, reply_markup=buttons([("🔄 Обновить статистику", "admin_refresh")]))

@router.callback_query(F.data == "admin_refresh")
async def admin_refresh(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return await c.answer("Нет доступа", show_alert=True)
    x = db(); users = x.execute("SELECT COUNT(*) FROM users").fetchone()[0]; bonuses = x.execute("SELECT COUNT(*) FROM users WHERE bonus=1").fetchone()[0]; paid = x.execute("SELECT COUNT(*) FROM users WHERE paid=1").fetchone()[0]; payments = x.execute("SELECT COUNT(*) FROM payments").fetchone()[0]; stars = x.execute("SELECT COUNT(*) FROM payments WHERE method='Telegram Stars' AND status='paid'").fetchone()[0]
    await c.message.edit_text(f"🛠 Админ-панель GROZA IT\n\n👥 Запустили бота: {users}\n🎁 Активировали бонус: {bonuses}\n💰 Оплатили курс: {paid}\n🧾 Всего платежей: {payments}\n⭐ Успешных оплат Stars: {stars}", reply_markup=buttons([("🔄 Обновить статистику", "admin_refresh")]))
    await c.answer("Статистика обновлена")

@router.callback_query(F.data.startswith("approve:"))
async def approve(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return await c.answer("Нет доступа", show_alert=True)
    pid = int(c.data.split(":")[1]); x = db(); row = x.execute("SELECT user_id FROM payments WHERE id=?", (pid,)).fetchone()
    if not row: return await c.answer("Платёж не найден", show_alert=True)
    x.execute("UPDATE payments SET status='approved' WHERE id=?", (pid,)); x.execute("UPDATE users SET paid=1 WHERE id=?", (row[0],)); x.commit()
    await c.bot.send_message(row[0], "✅ Оплата подтверждена! Отправляю ZIP-архив курса.")
    await send_archive(c.bot, row[0])
    await c.bot.send_message(row[0], "🎬 Текстовый гайд и видео находятся в закрытом канале:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="📚 Перейти в канал", url=COURSE_CHANNEL)]]))
    await c.message.edit_text(c.message.text + "\n\n✅ Подтверждено"); await c.answer()

@router.callback_query(F.data.startswith("reject:"))
async def reject(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return await c.answer("Нет доступа", show_alert=True)
    pid = int(c.data.split(":")[1]); x = db(); row = x.execute("SELECT user_id FROM payments WHERE id=?", (pid,)).fetchone(); x.execute("UPDATE payments SET status='rejected' WHERE id=?", (pid,)); x.commit()
    if row: await c.bot.send_message(row[0], "❌ Платёж не подтверждён. Обратитесь в поддержку.")
    await c.message.edit_text(c.message.text + "\n\n❌ Отклонено"); await c.answer()

@router.callback_query(F.data == "paid_legacy")
async def paid_old(c: CallbackQuery):
    x = ensure(c.from_user.id)
    x.execute("UPDATE users SET paid=1 WHERE id=?", (c.from_user.id,))
    x.commit()
    await c.message.edit_text(
        "✅ Оплата подтверждена в локальном тестовом режиме.",
        reply_markup=buttons(
            [("📦 Получить курс", "download"), ("🎬 Забрать гайд на курс", "download_guide"), ("👤 Профиль", "profile")]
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
        reply_markup=profile_buttons([("📦 Получить курс", "download"), ("⬅️ В меню", "home")]) if u[0] else buttons([("⬅️ В меню", "home")]),
    )
    await c.answer()

@router.message(F.text == "👤 Профиль")
async def profile_menu(m: Message):
    x = ensure(m.from_user.id)
    u = x.execute("SELECT paid,bonus FROM users WHERE id=?", (m.from_user.id,)).fetchone()
    status = "Оплачено" if u[0] else "Не оплачено"
    bonus_status = "активирован" if u[1] else "не активирован"
    text = f"👤 Профиль GROZA IT\n\nTelegram ID: {m.from_user.id}\nСтатус покупки: {status}\nБонус 50%: {bonus_status}\n\nПриобретённые курсы:\n{'Python Developer + HTML + CSS' if u[0] else 'Пока нет'}"
    rows = [("📦 Получить курс", "download")] if u[0] else []
    rows.append(("⬅️ В меню", "home"))
    await m.answer(text, reply_markup=profile_buttons(rows) if u[0] else buttons(rows))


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
    await c.message.answer_document(FSInputFile(ARCHIVE), caption="📦 Архив курса GROZA IT")
    await c.answer()

@router.callback_query(F.data == "download_guide")
async def download_guide(c: CallbackQuery):
    if not ensure(c.from_user.id).execute("SELECT paid FROM users WHERE id=?", (c.from_user.id,)).fetchone()[0]:
        return await c.answer("Сначала оплатите курс", show_alert=True)
    await send_guide(c.message)
    await c.answer()

async def check_ton_payment(payment_id, user_id, comment):
    if not TONAPI_TOKEN: return False
    headers = {"Authorization": f"Bearer {TONAPI_TOKEN}"}
    url = "https://tonapi.io/v2/accounts/UQD3jCWJPvry09RCoxQIS6SLHkKFB9f3ZyOS1Wo4Er1MS-hS/events?limit=100"
    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.get(url, timeout=20) as response:
                if response.status != 200: return False
                data = await response.json()
        for event in data.get("events", []):
            for action in event.get("actions", []):
                transfer = action.get("JettonTransfer") or action.get("jetton_transfer")
                if not transfer: continue
                if transfer.get("jetton", {}).get("address") != USDT_MASTER: continue
                if int(transfer.get("amount", 0)) < int(USDT_AMOUNT * 1_000_000): continue
                if comment not in str(transfer.get("comment", "")): continue
                x = db(); x.execute("UPDATE payments SET status='paid' WHERE id=?", (payment_id,)); x.execute("UPDATE users SET paid=1 WHERE id=?", (user_id,)); x.commit()
                return True
    except Exception as exc: print(f"TON payment check error: {exc}")
    return False

async def ton_payment_watcher(bot: Bot):
    while True:
        x = db(); rows = x.execute("SELECT id,user_id,comment FROM payments WHERE method='USDT' AND status='pending' ORDER BY id DESC LIMIT 50").fetchall()
        for payment_id, user_id, comment in rows:
            if await check_ton_payment(payment_id, user_id, comment):
                await bot.send_message(user_id, "✅ Оплата 34 USDT подтверждена! Отправляю ZIP-архив курса.")
                await send_archive(bot, user_id)
                await bot.send_message(user_id, "🎬 Текстовый гайд и видео находятся в закрытом канале:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="📚 Перейти в канал", url=COURSE_CHANNEL)]]))
        await asyncio.sleep(20)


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
    session = AiohttpSession(timeout=300)
    bot = Bot(TOKEN, session=session)
    asyncio.create_task(ton_payment_watcher(bot))
    webhook_path = os.getenv("WEBHOOK_PATH", "/webhook")
    webhook_secret = os.getenv("WEBHOOK_SECRET", "")
    port = int(os.getenv("PORT", "10000"))

    async def handle_webhook(request):
        if webhook_secret and request.headers.get("X-Telegram-Bot-Api-Secret-Token") != webhook_secret:
            return web.Response(status=401)
        update = await request.json()
        from aiogram.types import Update
        await d.feed_update(bot, Update.model_validate(update))
        return web.Response(text="OK")

    async def handle_lava_webhook(request):
        if LAVA_WEBHOOK_KEY and request.headers.get("X-Api-Key") != LAVA_WEBHOOK_KEY:
            return web.Response(status=401)
        event = await request.json()
        if event.get("eventType") != "payment.success":
            return web.Response(text="OK")
        buyer = str(event.get("buyer", ""))
        import re
        match = re.search(r"tg_(\d+)@", buyer)
        if not match:
            return web.Response(text="OK")
        user_id = int(match.group(1))
        x = db()
        x.execute("UPDATE payments SET status='paid' WHERE user_id=? AND method='Lava.top' AND status='pending'", (user_id,))
        x.execute("UPDATE users SET paid=1 WHERE id=?", (user_id,))
        x.commit()
        await send_archive(bot, user_id)
        await bot.send_message(user_id, "✅ Оплата через Lava.top подтверждена. Курс отправлен автоматически.")
        return web.Response(text="OK")

    app = web.Application()
    app.router.add_post(webhook_path, handle_webhook)
    app.router.add_post("/api/payments/lava/webhook", handle_lava_webhook)
    app.router.add_get("/", lambda request: web.Response(text="GROZA IT bot is running"))
    base_url = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
    if not base_url:
        raise RuntimeError("RENDER_EXTERNAL_URL is required for webhook mode")
    await bot.set_webhook(base_url + webhook_path, secret_token=webhook_secret or None)
    await web._run_app(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    asyncio.run(main())
