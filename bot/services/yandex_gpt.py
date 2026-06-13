import aiohttp
import json
from ..config import OPENROUTER_API_KEY, PROXY


class YandexGPTService:
    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.folder_id = None
        self.url = "https://openrouter.ai/api/v1/chat/completions"
        self.model = "meta-llama/llama-3.1-8b-instruct:free"

    async def chat(self, messages: list[dict], temperature: float = 0.6,
                   max_tokens: int = 2000) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/english-bot",
            "X-Title": "English Learning Bot",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(self.url, headers=headers, json=payload, proxy=PROXY) as resp:
                data = await resp.json()
                return data["choices"][0]["message"]["content"]

    async def generate_lesson(self, level: str, topic: str) -> dict:
        system_prompt = (
            f"Вы опытный преподаватель английского языка для русскоязычных студентов. "
            f"Студент уровня CEFR {level}. "
            f"Создайте короткий урок на тему '{topic}' с:\n"
            f"1) Ключевой лексикой (5-7 слов) с переводом на русский\n"
            f"2) Объяснением грамматики\n"
            f"3) Примерами предложений\n"
            f"4) Коротким упражнением\n\n"
            f"Ответьте ТОЛЬКО в формате JSON (без markdown):\n"
            f'{{"vocabulary": [{{"word": "...", "translation": "...", "example": "..."}}], '
            f'"grammar": "...", '
            f'"examples": ["..."], '
            f'"exercise": {{"question": "...", "options": ["A", "B", "C", "D"], "correct": "A"}}}}'
        )
        response = await self.chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Создай урок для уровня {level} на тему {topic}"},
        ])
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "vocabulary": [{"word": "Hello", "translation": "Привет", "example": "Hello!"}],
                "grammar": "Базовая грамматика",
                "examples": ["Hello, how are you?"],
                "exercise": {"question": "What does 'Hello' mean?", "options": ["Привет", "Пока", "Спасибо", "Извините"], "correct": "A"}
            }

    async def check_answer(self, question: str, user_answer: str, level: str) -> dict:
        system_prompt = (
            f"Вы преподаватель английского, проверяющий ответ студента уровня CEFR {level}. "
            f"Оцените ответ от 0 до 10, объясните ошибки на русском и укажите правильный ответ. "
            f"Ответьте ТОЛЬКО в формате JSON (без markdown):\n"
            f'{{"score": 8, "explanation": "...", "correct_answer": "..."}}'
        )
        response = await self.chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Вопрос: {question}\nОтвет студента: {user_answer}"},
        ], temperature=0.3)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"score": 5, "explanation": "Не удалось оценить ответ", "correct_answer": ""}

    async def generate_test_question(self, level: str) -> dict:
        system_prompt = (
            f"Создайте тестовый вопрос уровня CEFR {level} для русскоязычного студента. "
            f"Вопрос должен проверять грамматику или лексику. "
            f"Ответьте ТОЛЬКО в формате JSON (без markdown):\n"
            f'{{"question": "...", "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}}, '
            f'"correct": "A", "explanation": "..."}}'
        )
        response = await self.chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Создай вопрос уровня {level}"},
        ], temperature=0.8)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "question": "What is 'Hello' in Russian?",
                "options": {"A": "Привет", "B": "Пока", "C": "Спасибо", "D": "Извините"},
                "correct": "A",
                "explanation": "Hello = Привет"
            }

    async def evaluate_test_answer(self, question_data: dict, user_answer: str, level: str) -> dict:
        system_prompt = (
            f"Проверьте ответ на тестовый вопрос уровня CEFR {level}. "
            f"Определите правильность и объясните на русском. "
            f"Ответьте ТОЛЬКО в формате JSON (без markdown):\n"
            f'{{"correct": true/false, "explanation": "...", "correct_answer": "..."}}'
        )
        response = await self.chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Вопрос: {question_data}\nОтвет: {user_answer}"},
        ], temperature=0.1)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"correct": False, "explanation": "Не удалось проверить", "correct_answer": ""}
