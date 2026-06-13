from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import json

from ..services.yandex_gpt import YandexGPTService
from ..services.db import get_user, update_user_level, save_test_result

router = Router()
gpt = YandexGPTService()

LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
QUESTIONS_PER_LEVEL = 3


class LevelTestStates(StatesGroup):
    waiting_for_answer = State()


@router.message(Command("test"))
async def command_test_handler(message: Message, state: FSMContext):
    test_data = {
        "current_level_idx": 0,
        "questions_asked": 0,
        "correct": 0,
        "history": [],
        "finished": False
    }
    await state.set_state(LevelTestStates.waiting_for_answer)
    await state.update_data(**test_data)
    
    question = await gpt.generate_test_question(LEVELS[0])
    await state.update_data(current_question=question)
    
    options_text = "\n".join([f"{k}) {v}" for k, v in question["options"].items()])
    await message.answer(
        f"📝 <b>Тест уровня (A1-C2)</b>\n\n"
        f"Уровень: {LEVELS[0]}\n\n"
        f"{question['question']}\n\n"
        f"{options_text}\n\n"
        "Отправьте ответ (A, B, C или D):"
    )


@router.callback_query(F.data == "start_level_test")
async def start_level_test(callback: CallbackQuery, state: FSMContext):
    test_data = {
        "current_level_idx": 0,
        "questions_asked": 0,
        "correct": 0,
        "history": [],
        "finished": False
    }
    await state.set_state(LevelTestStates.waiting_for_answer)
    await state.update_data(**test_data)
    
    question = await gpt.generate_test_question(LEVELS[0])
    await state.update_data(current_question=question)
    
    options_text = "\n".join([f"{k}) {v}" for k, v in question["options"].items()])
    await callback.message.edit_text(
        f"📝 <b>Тест уровня (A1-C2)</b>\n\n"
        f"Уровень: {LEVELS[0]}\n\n"
        f"{question['question']}\n\n"
        f"{options_text}\n\n"
        "Отправьте ответ (A, B, C или D):"
    )
    await callback.answer()


@router.message(LevelTestStates.waiting_for_answer)
async def process_test_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    user_answer = message.text.strip().upper()
    
    if user_answer not in ["A", "B", "C", "D"]:
        await message.answer("Пожалуйста, отправьте A, B, C или D")
        return
    
    result = await gpt.evaluate_test_answer(data["current_question"], user_answer, LEVELS[data["current_level_idx"]])
    
    data["questions_asked"] += 1
    if result["correct"]:
        data["correct"] += 1
    
    data["history"].append({
        "question": data["current_question"],
        "answer": user_answer,
        "correct": result["correct"]
    })
    
    if data["correct"] >= 2 and data["questions_asked"] >= QUESTIONS_PER_LEVEL:
        data["current_level_idx"] = min(data["current_level_idx"] + 1, len(LEVELS) - 1)
        data["questions_asked"] = 0
        data["correct"] = 0
    elif data["questions_asked"] >= QUESTIONS_PER_LEVEL and data["correct"] == 0:
        data["current_level_idx"] = max(data["current_level_idx"] - 1, 0)
        data["questions_asked"] = 0
        data["correct"] = 0
    
    if data["current_level_idx"] in [0, len(LEVELS) - 1] and data["questions_asked"] == 0:
        data["finished"] = True
    
    if data["finished"]:
        await state.clear()
        level = LEVELS[data["current_level_idx"]]
        await update_user_level(message.from_user.id, level)
        await save_test_result(message.from_user.id, level, data["correct"] / max(data["questions_asked"], 1), len(data["history"]), data["correct"])
        
        await message.answer(
            f"🎉 <b>Тест завершен!</b>\n\n"
            f"Ваш уровень: <b>{level}</b>\n\n"
            f"Правильных ответов: {data['correct']}/{len(data['history'])}\n\n"
            "Теперь вы можете получать уроки, соответствующие вашему уровню!"
        )
    else:
        await state.update_data(**data)
        question = await gpt.generate_test_question(LEVELS[data["current_level_idx"]])
        await state.update_data(current_question=question)
        
        options_text = "\n".join([f"{k}) {v}" for k, v in question["options"].items()])
        await message.answer(
            f"{'✅ Правильно!' if result['correct'] else '❌ Неправильно.'} "
            f"{result['explanation']}\n\n"
            f"Текущий уровень: {LEVELS[data['current_level_idx']]}\n\n"
            f"{question['question']}\n\n"
            f"{options_text}\n\n"
            "Ваш ответ:"
        )
