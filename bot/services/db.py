from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

from ..models.user import User, LessonProgress, TestResult, async_session


async def get_user(telegram_id: int) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()


async def create_user(telegram_id: int, username: str | None = None) -> User:
    async with async_session() as session:
        user = User(telegram_id=telegram_id, username=username)
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


async def update_user_level(telegram_id: int, level: str):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.english_level = level
            await session.commit()


async def add_xp(telegram_id: int, xp: int):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            user.xp += xp
            await session.commit()


async def update_streak(telegram_id: int):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            now = datetime.utcnow()
            if user.last_activity:
                last_day = user.last_activity.date()
                today = now.date()
                if today - last_day == timedelta(days=1):
                    user.streak += 1
                elif today != last_day:
                    user.streak = 1
            else:
                user.streak = 1
            user.last_activity = now
            await session.commit()


async def save_lesson_progress(user_id: int, topic: str, score: float, answers: dict):
    async with async_session() as session:
        progress = LessonProgress(
            user_id=user_id,
            lesson_topic=topic,
            score=score,
            completed=True,
            answers=answers
        )
        session.add(progress)
        await session.commit()


async def save_test_result(user_id: int, level: str, score: float, total: int, correct: int):
    async with async_session() as session:
        result = TestResult(
            user_id=user_id,
            test_type="level_test",
            level_determined=level,
            score=score,
            total_questions=total,
            correct_answers=correct
        )
        session.add(result)
        await session.commit()
