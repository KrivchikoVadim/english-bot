import aiohttp
import tempfile
import os
import edge_tts
from aiogram import Router, F
from aiogram.types import Message, FSInputFile

from ..services.yandex_gpt import YandexGPTService

router = Router()
gpt = YandexGPTService()


class FreeSTT:
    async def recognize(self, audio_data: bytes, lang: str = "en-US") -> str:
        raise RuntimeError("STT requires paid API. Use text messages for now.")


class EdgeTTS:
    async def synthesize(self, text: str, lang: str = "en-US",
                         voice: str = "en-US-ChristopherNeural") -> bytes:
        communicate = edge_tts.Communicate(text, voice)
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as f:
            temp_path = f.name
        
        try:
            await communicate.save(temp_path)
            with open(temp_path, "rb") as f:
                return f.read()
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)


stt = FreeSTT()
tts = EdgeTTS()


@router.message(F.voice)
async def handle_voice(message: Message):
    await message.answer("🎤 Распознавание речи пока недоступно (требуется платный API).\nОтправьте текстовое сообщение для практики.")
    
    voice = message.voice
    file = await message.bot.get_file(voice.file_id)
    audio_data = await message.bot.download_file(file.file_path)
    audio_bytes = audio_data.read()
    
    try:
        text = await stt.recognize(audio_bytes, lang="en-US")
    except RuntimeError as e:
        await message.answer(f"ℹ️ {str(e)}")
        return
    
    response = await gpt.chat([
        {"role": "system", "content": (
            "Вы дружелюбный преподатель английского языка. "
            "Студент отправил голосовое сообщение. "
            "Проанализируйте его речь, исправьте ошибки и дайте рекомендации. "
            "Отвечайте на русском языке."
        )},
        {"role": "user", "content": f"Студент сказал: {text}"}
    ])
    
    await message.answer(f"📝 <b>Вы сказали:</b> {text}\n\n💬 <b>Ответ преподавателя:</b>\n{response}")
