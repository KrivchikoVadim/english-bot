from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart

from ..services.db import get_user, create_user

router = Router()


@router.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    user = await get_user(message.from_user.id)
    
    if not user:
        user = await create_user(message.from_user.id, message.from_user.username)
        welcome_text = (
            f"👋 Привет, {message.from_user.first_name}!\n\n"
            "Я твой персональный преподаватель английского языка. "
            "Я помогу тебе учить английский с помощью AI.\n\n"
            "Давай начнем с определения твоего уровня!"
        )
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📝 Пройти тест уровня", callback_data="start_level_test")]
        ])
    else:
        welcome_text = (
            f"👋 С возвращением, {message.from_user.first_name}!\n\n"
            f"Твой текущий уровень: {user.english_level}\n"
            f"Очки опыта: {user.xp}\n"
            f"Серия дней: {user.streak} 🔥\n\n"
            "Что будем делать?"
        )
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📝 Пройти тест уровня", callback_data="start_level_test")],
            [InlineKeyboardButton(text="📚 Получить урок", callback_data="get_lesson")]
        ])
    
    await message.answer(welcome_text, reply_markup=keyboard)
