from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from ..services.yandex_gpt import YandexGPTService
from ..services.db import get_user, add_xp, update_streak, save_lesson_progress

router = Router()
gpt = YandexGPTService()


@router.message(Command("lesson"))
async def command_lesson_handler(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("Сначала пройдите тест уровня: /start")
        return
    
    topics = TOPICS.get(user.english_level, TOPICS["A1"])
    topic = topics[0]
    
    lesson = await gpt.generate_lesson(user.english_level, topic)
    
    vocab_text = "\n".join([f"• {v['word']} - {v['translation']}\n  Example: {v['example']}" for v in lesson["vocabulary"]])
    
    await state.set_state(LessonStates.in_lesson)
    await state.update_data(
        lesson=lesson,
        topic=topic,
        current_exercise=0,
        score=0,
        answers={}
    )
    
    await message.answer(
        f"📚 <b>Уровень: {user.english_level}</b>\n"
        f"📖 <b>Тема: {topic}</b>\n\n"
        f"📝 <b>Лексика:</b>\n{vocab_text}\n\n"
        f"📚 <b>Грамматика:</b>\n{lesson['grammar']}\n\n"
        f"💬 <b>Примеры:</b>\n" + "\n".join([f"• {e}" for e in lesson['examples']]) + "\n\n"
        f"🎯 <b>Упражнение:</b>\n{lesson['exercise']['question']}\n"
        f"A) {lesson['exercise']['options'][0]}\n"
        f"B) {lesson['exercise']['options'][1]}\n"
        f"C) {lesson['exercise']['options'][2]}\n"
        f"D) {lesson['exercise']['options'][3]}\n\n"
        "Ответьте на упражнение (A, B, C или D):"
    )


class LessonStates(StatesGroup):
    in_lesson = State()


TOPICS = {
    "A1": ["Приветствия", "Семья", "Еда", "Числа", "Цвета"],
    "A2": ["Путешествия", "Покупки", "Хобби", "Погода", "Работа"],
    "B1": ["Бизнес", "Технологии", "Здоровье", "Образование", "Культура"],
    "B2": ["Политика", "Наука", "Искусство", "Экология", "Философия"],
    "C1": ["Академическое письмо", "Профессиональная лексика", "Идиомы", "Дискуссии", "Анализ"],
    "C2": ["Литература", "Научные статьи", "Деловая переписка", "Презентации", "Дебаты"]
}


@router.callback_query(F.data == "get_lesson")
async def get_lesson(callback: CallbackQuery, state: FSMContext):
    user = await get_user(callback.from_user.id)
    if not user:
        await callback.message.edit_text("Сначала пройдите тест уровня: /start")
        await callback.answer()
        return
    
    topics = TOPICS.get(user.english_level, TOPICS["A1"])
    topic = topics[0]
    
    lesson = await gpt.generate_lesson(user.english_level, topic)
    
    vocab_text = "\n".join([f"• {v['word']} - {v['translation']}\n  Example: {v['example']}" for v in lesson["vocabulary"]])
    
    await state.set_state(LessonStates.in_lesson)
    await state.update_data(
        lesson=lesson,
        topic=topic,
        current_exercise=0,
        score=0,
        answers={}
    )
    
    await callback.message.edit_text(
        f"📚 <b>Уровень: {user.english_level}</b>\n"
        f"📖 <b>Тема: {topic}</b>\n\n"
        f"📝 <b>Лексика:</b>\n{vocab_text}\n\n"
        f"📚 <b>Грамматика:</b>\n{lesson['grammar']}\n\n"
        f"💬 <b>Примеры:</b>\n" + "\n".join([f"• {e}" for e in lesson['examples']]) + "\n\n"
        f"🎯 <b>Упражнение:</b>\n{lesson['exercise']['question']}\n"
        f"A) {lesson['exercise']['options'][0]}\n"
        f"B) {lesson['exercise']['options'][1]}\n"
        f"C) {lesson['exercise']['options'][2]}\n"
        f"D) {lesson['exercise']['options'][3]}\n\n"
        "Ответьте на упражнение (A, B, C или D):"
    )
    await callback.answer()


@router.message(LessonStates.in_lesson)
async def process_lesson_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    user_answer = message.text.strip().upper()
    
    if user_answer not in ["A", "B", "C", "D"]:
        await message.answer("Пожалуйста, отправьте A, B, C или D")
        return
    
    lesson = data["lesson"]
    correct_answer = lesson["exercise"]["correct"]
    
    is_correct = user_answer == correct_answer
    data["answers"][data["topic"]] = {"user_answer": user_answer, "correct": is_correct}
    
    if is_correct:
        data["score"] += 10
        response = "✅ Правильно! Отличная работа!"
    else:
        response = f"❌ Неправильно. Правильный ответ: {correct_answer}"
    
    await add_xp(message.from_user.id, 10 if is_correct else 2)
    await update_streak(message.from_user.id)
    await save_lesson_progress(message.from_user.id, data["topic"], data["score"], data["answers"])
    
    await state.clear()
    await message.answer(
        f"{response}\n\n"
        f"📊 Ваш уровень: {data.get('level', 'A1')}\n"
        "Хотите еще урок? Нажмите /lesson"
    )
