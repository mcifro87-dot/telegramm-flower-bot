import asyncio
import logging
import os
from pathlib import Path

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo

logging.basicConfig(level=logging.INFO)
TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL", "").rstrip("/")
PORT = int(os.getenv("PORT", "10000"))

if not TOKEN:
    raise RuntimeError("Set BOT_TOKEN in the hosting environment.")
if not WEBAPP_URL.startswith("https://"):
    raise RuntimeError("Set WEBAPP_URL to your public HTTPS address, e.g. https://your-app.onrender.com")

bot = Bot(TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start(message: Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(
            text="🌸 Открыть цветок",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )]],
        resize_keyboard=True
    )
    await message.answer(
        "Для тебя — цветок, который расцветает из слов «ты только моя кошка».",
        reply_markup=keyboard
    )

async def health(request):
    return web.Response(text="Telegram flower bot is running.")

async def mini_app(request):
    index_file = Path(__file__).parent / "web" / "index.html"
    return web.FileResponse(index_file)

async def main():
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/app", mini_app)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logging.info("Web server started on port %s", PORT)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        await runner.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
