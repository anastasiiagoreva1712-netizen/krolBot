import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

import db
from handlers import router
from reminders import setup_scheduler

load_dotenv()

logging.basicConfig(level=logging.INFO)


async def main():
    bot_token = os.environ["BOT_TOKEN"]
    chat_id = os.environ["CHAT_ID"]

    db.init_db()

    bot = Bot(token=bot_token)
    dp = Dispatcher()
    dp.include_router(router)

    setup_scheduler(bot, chat_id)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
