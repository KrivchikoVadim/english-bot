import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from .config import BOT_TOKEN, PROXY
from .handlers.start import router as start_router
from .handlers.lesson import router as lesson_router
from .handlers.test import router as test_router
from .handlers.voice import router as voice_router
from .models.user import init_db

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

dp = Dispatcher()
dp.include_router(start_router)
dp.include_router(lesson_router)
dp.include_router(test_router)
dp.include_router(voice_router)


@dp.message(Command("help"))
async def command_help_handler(message: Message) -> None:
    await message.answer(
        "📚 <b>English Learning Bot</b>\n\n"
        "Доступные команды:\n"
        "/start - Начать работу с ботом\n"
        "/test - Пройти тест на определение уровня\n"
        "/lesson - Получить урок\n"
        "/help - Показать эту справку\n\n"
        "Вы также можете отправлять голосовые сообщения для практики!"
    )


async def main() -> None:
    await init_db()
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML), proxy=PROXY)
    logger.info(f"Bot starting... (proxy: {PROXY or 'none'})")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
