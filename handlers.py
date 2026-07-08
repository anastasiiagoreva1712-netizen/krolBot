from datetime import datetime

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

import db

router = Router()

DATE_FORMATS = ["%d.%m.%Y", "%d.%m"]


def parse_date(text: str) -> str | None:
    for fmt in DATE_FORMATS:
        try:
            dt = datetime.strptime(text, fmt)
            if fmt == "%d.%m":
                dt = dt.replace(year=datetime.now().year)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def format_task(row) -> str:
    due = row["due_date"] or "без даты"
    assignee = f" — @{row['assignee']}" if row["assignee"] else ""
    return f"#{row['id']} [{due}] {row['title']}{assignee}"


@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я семейный планировщик.\n\n"
        "/add <дата> <текст> — добавить задачу (дата в формате ДД.ММ или ДД.ММ.ГГГГ, необязательна)\n"
        "/list — показать активные задачи\n"
        "/done <id> — отметить выполненной\n"
        "/delete <id> — удалить задачу\n"
        "/week — задачи на ближайшие 7 дней"
    )


@router.message(Command("add"))
async def cmd_add(message: Message):
    args = message.text.split(maxsplit=2)[1:]
    if not args:
        await message.answer("Формат: /add [дата] текст задачи\nНапример: /add 15.07 купить продукты")
        return

    due_date = None
    title_parts = args

    maybe_date = parse_date(args[0])
    if maybe_date:
        due_date = maybe_date
        title_parts = args[1:]

    title = " ".join(title_parts).strip()
    if not title:
        await message.answer("Не указан текст задачи. Формат: /add [дата] текст задачи")
        return

    created_by = message.from_user.username or message.from_user.full_name
    task_id = db.add_task(title, due_date, None, created_by)
    date_info = f" на {due_date}" if due_date else ""
    await message.answer(f"Добавлено #{task_id}: {title}{date_info}")


@router.message(Command("list"))
async def cmd_list(message: Message):
    tasks = db.list_tasks()
    if not tasks:
        await message.answer("Активных задач нет 🎉")
        return
    text = "\n".join(format_task(t) for t in tasks)
    await message.answer(text)


@router.message(Command("week"))
async def cmd_week(message: Message):
    from datetime import timedelta

    today = datetime.now().date()
    end = today + timedelta(days=7)
    tasks = [
        t for t in db.list_tasks()
        if t["due_date"] and today.isoformat() <= t["due_date"] <= end.isoformat()
    ]
    if not tasks:
        await message.answer("На ближайшую неделю задач нет")
        return
    text = "\n".join(format_task(t) for t in tasks)
    await message.answer(f"План на неделю:\n{text}")


@router.message(Command("done"))
async def cmd_done(message: Message):
    args = message.text.split(maxsplit=1)[1:]
    if not args or not args[0].isdigit():
        await message.answer("Формат: /done <id задачи>")
        return
    task_id = int(args[0])
    if db.mark_done(task_id):
        await message.answer(f"Задача #{task_id} отмечена выполненной ✅")
    else:
        await message.answer(f"Задача #{task_id} не найдена")


@router.message(Command("delete"))
async def cmd_delete(message: Message):
    args = message.text.split(maxsplit=1)[1:]
    if not args or not args[0].isdigit():
        await message.answer("Формат: /delete <id задачи>")
        return
    task_id = int(args[0])
    if db.delete_task(task_id):
        await message.answer(f"Задача #{task_id} удалена")
    else:
        await message.answer(f"Задача #{task_id} не найдена")
