from datetime import datetime

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import db


async def check_and_send_reminders(bot: Bot, chat_id: str):
    today = datetime.now().date().isoformat()
    tasks = db.tasks_due_unreminded(today)
    for task in tasks:
        assignee = f" — @{task['assignee']}" if task["assignee"] else ""
        await bot.send_message(
            chat_id,
            f"⏰ Напоминание: сегодня нужно сделать «{task['title']}»{assignee}",
        )
        db.mark_reminded(task["id"])


def setup_scheduler(bot: Bot, chat_id: str) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        check_and_send_reminders,
        "cron",
        hour=9,
        minute=0,
        args=[bot, chat_id],
    )
    scheduler.start()
    return scheduler
