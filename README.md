# English Learning Telegram Bot

Telegram-бот для изучения английского языка с AI.

## Возможности

- 🤖 AI-генерация уроков (YandexGPT)
- 📝 Определение уровня (A1-C2)
- 📚 Ежедневные мини-уроки
- 🎤 Работа со звуком (STT + TTS)
- 📊 Система прогресса и геймификация

## Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd english_bot
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` из примера:
```bash
cp .env.example .env
```

4. Заполните переменные окружения в `.env`:
- `BOT_TOKEN` - токен бота от @BotFather
- `YANDEX_API_KEY` - API ключ Yandex Cloud
- `YANDEX_FOLDER_ID` - ID папки в Yandex Cloud

## Запуск

```bash
python -m bot.main
```

## Команды бота

- `/start` - Начать работу с ботом
- `/test` - Пройти тест на определение уровня
- `/lesson` - Получить урок
- `/help` - Показать справку

## Структура проекта

```
english_bot/
├── bot/
│   ├── main.py          # Инициализация бота
│   ├── config.py        # Настройки
│   ├── handlers/        # Обработчики команд
│   ├── services/        # Сервисы (AI, БД, STT/TTS)
│   ├── models/          # Модели данных
│   └── states/          # Состояния FSM
├── data/                # Данные уроков
├── requirements.txt     # Зависимости
└── .env.example         # Пример переменных окружения
```

## API ключи

### Telegram Bot Token
1. Напишите @BotFather в Telegram
2. Создайте нового бота командой `/newbot`
3. Скопируйте токен

### Yandex Cloud API Key
1. Зарегистрируйтесь на https://cloud.yandex.ru
2. Создайте API ключ в разделе "API ключи"
3. Создайте папку и скопируйте ID

## Лицензия

MIT