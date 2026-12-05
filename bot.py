
import os
import asyncio
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

# ==========================================
# VPN914 PRO
# ==========================================

BOT_TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Добавим сюда реальные VPN-серверы позже.
# Пока список пустой: выдуманные серверы не работают.

SERVERS = [
    {
        "name": "Netherlands",
        "flag": "🇳🇱",
        "country": "Нидерланды",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "Germany",
        "flag": "🇩🇪",
        "country": "Германия",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "Finland",
        "flag": "🇫🇮",
        "country": "Финляндия",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "France",
        "flag": "🇫🇷",
        "country": "Франция",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "Poland",
        "flag": "🇵🇱",
        "country": "Польша",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "USA",
        "flag": "🇺🇸",
        "country": "США",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "UK",
        "flag": "🇬🇧",
        "country": "Великобритания",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "Japan",
        "flag": "🇯🇵",
        "country": "Япония",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "Singapore",
        "flag": "🇸🇬",
        "country": "Сингапур",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    },
    {
        "name": "Turkey",
        "flag": "🇹🇷",
        "country": "Турция",
        "host": "",
        "port": 443,
        "link": "",
        "active": False
    }
]


# ==========================================
# ПРОВЕРКА ДОСТУПНОСТИ СЕРВЕРА
# ==========================================

async def check_server(server):
    if not server["active"] or not server["host"]:
        return None

    try:
        start = asyncio.get_running_loop().time()

        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(
                server["host"],
                server["port"]
            ),
            timeout=3
        )

        ping = int(
            (asyncio.get_running_loop().time() - start) * 1000
        )

        writer.close()
        await writer.wait_closed()

        return ping

    except Exception:
        return None


async def get_best_server():
    results = []

    for server in SERVERS:
        ping = await check_server(server)

        if ping is not None and server["link"]:
            results.append((ping, server))

    if not results:
        return None

    results.sort(key=lambda item: item[0])

    return results[0]


# ==========================================
# ГЛАВНОЕ МЕНЮ
# ==========================================

def main_menu():
    keyboard = [
        [
            InlineKeyboardButton(
                "⚡ Автовыбор сервера",
                callback_data="auto"
            )
        ],
        [
            InlineKeyboardButton(
                "🌍 Выбрать страну",
                callback_data="countries"
            )
        ],
        [
            InlineKeyboardButton(
                "📱 Подключение HAPP",
                callback_data="happ"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 Статус серверов",
                callback_data="status"
            )
        ],
        [
            InlineKeyboardButton(
                "ℹ️ Информация",
                callback_data="info"
            )
        ]
    ]

    return InlineKeyboardMarkup(keyboard)


def country_menu():
    keyboard = []

    for index, server in enumerate(SERVERS):
        keyboard.append([
            InlineKeyboardButton(
                f"{server['flag']} {server['country']}",
                callback_data=f"server_{index}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            "⬅️ Назад",
            callback_data="home"
        )
    ])

    return InlineKeyboardMarkup(keyboard)


# ==========================================
# КОМАНДА START
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🚀 VPN914 PRO\n\n"
        "Добро пожаловать!\n\n"
        "🌍 Несколько регионов\n"
        "⚡ Автоматический выбор сервера\n"
        "📱 Поддержка HAPP\n"
        "📊 Проверка доступности\n\n"
        "Выбери действие:"
    )

    await update.message.reply_text(
        text,
        reply_markup=main_menu()
    )


# ==========================================
# ОБРАБОТКА КНОПОК
# ==========================================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "home":
        await query.edit_message_text(
            "🚀 VPN914 PRO\n\nВыбери действие:",
            reply_markup=main_menu()
        )

    elif data == "countries":
        await query.edit_message_text(
            "🌍 Выбери регион:",
            reply_markup=country_menu()
        )

    elif data == "auto":
        await query.edit_message_text(
            "⚡ Проверяю доступные серверы..."
        )

        result = await get_best_server()

        if result is None:
            await query.edit_message_text(
                "⚠️ Пока нет настроенных серверов.\n\n"
                "Для работы нужны реальные VPN-серверы "
                "и ссылки VLESS для HAPP.",
                reply_markup=main_menu()
            )
            return

        ping, server = result

        await query.edit_message_text(
            f"⚡ Лучший доступный сервер:\n\n"
            f"{server['flag']} {server['country']}\n"
            f"Задержка: {ping} ms\n\n"
            f"Ссылка для HAPP:\n{server['link']}",
            reply_markup=main_menu()
        )

    elif data.startswith("server_"):
        index = int(data.split("_")[1])
        server = SERVERS[index]

        if not server["active"] or not server["link"]:
            await query.edit_message_text(
                f"{server['flag']} {server['country']}\n\n"
                "⚠️ Сервер пока не настроен.",
                reply_markup=country_menu()
            )
            return

        ping = await check_server(server)

        if ping is None:
            await query.edit_message_text(
                "❌ Сервер сейчас недоступен.",
                reply_markup=country_menu()
            )
            return

        await query.edit_message_text(
            f"{server['flag']} {server['country']}\n"
            f"Задержка: {ping} ms\n\n"
            f"Ссылка HAPP:\n{server['link']}",
            reply_markup=main_menu()
        )

    elif data == "happ":
        await query.edit_message_text(
            "📱 ПОДКЛЮЧЕНИЕ HAPP\n\n"
            "1. Установи HAPP.\n"
            "2. Получи ссылку VPN у бота.\n"
            "3. Скопируй ссылку.\n"
            "4. Открой HAPP.\n"
            "5. Импортируй конфигурацию.\n"
            "6. Нажми подключение.\n\n"
            "⬅️ Возвращайся в меню.",
            reply_markup=main_menu()
        )

    elif data == "status":
        active = sum(
            1 for server in SERVERS
            if server["active"] and server["link"]
        )

        await query.edit_message_text(
            f"📊 VPN914 PRO\n\n"
            f"Всего регионов: {len(SERVERS)}\n"
            f"Настроено серверов: {active}\n"
            f"Доступно для выбора: {active}",
            reply_markup=main_menu()
        )

    elif data == "info":
        await query.edit_message_text(
            "ℹ️ VPN914 PRO\n\n"
            "Персональный VPN-бот.\n"
            "Поддержка HAPP.\n"
            "Автовыбор по задержке.\n"
            "Несколько регионов.\n\n"
            "Серверы должны быть реально настроены.",
            reply_markup=main_menu()
        )


# ==========================================
# ЗАПУСК
# ==========================================

def main():
    if not BOT_TOKEN:
        raise RuntimeError(
            "Не задан BOT_TOKEN. "
            "Добавь токен в переменные окружения."
        )

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("VPN914 PRO запущен!")

    app.run_polling()


if __name__ == "__main__":
    main()

