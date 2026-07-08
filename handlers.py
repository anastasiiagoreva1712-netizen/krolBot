from datetime import datetime, timedelta

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import db
from keyboards import main_menu_kb, task_actions_kb

router = Router()

DATE_FORMATS = ["%d.%m.%Y", "%d.%m"]


class AddTask(StatesGroup):
    waiting_text = State()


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
    return f"[{due}] {row['title']}"


async def send_task_list(message: Message, tasks):
    if not tasks:
        await message.answer("Задач нет 🎉", reply_markup=main_menu_kb)
        return
    for task in tasks:
        await message.answer(format_task(task), reply_markup=task_actions_kb(task["id"]))


@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я семейный планировщик. Пользуйтесь кнопками ниже 👇",
        reply_markup=main_menu_kb,
    )


@router.message(F.text == "➕ Добавить задачу")
async def start_add_task(message: Message, state: FSMContext):
    await state.set_state(AddTask.waiting_text)
    await message.answer(
        "Напишите задачу. Можно начать с даты, например:\n«15.07 купить продукты»\nили просто «купить продукты»"
    )


@router.message(AddTask.waiting_text)
async def receive_task_text(message: Message, state: FSMContext):
    await state.clear()

    args = message.text.split(maxsplit=1)
    due_date = None
    title = message.text.strip()

    if args:
        maybe_date = parse_date(args[0])
        if maybe_date:
            due_date = maybe_date
            title = args[1].strip() if len(args) > 1 else ""

    if not title:
        await message.answer("Не указан текст задачи, попробуйте ещё раз через «➕ Добавить задачу»", reply_markup=main_menu_kb)
        return

    created_by = message.from_user.username or message.from_user.full_name
    task_id = db.add_task(title, due_date, None, created_by)
    date_info = f" на {due_date}" if due_date else ""
    await message.answer(f"Добавлено: {title}{date_info}", reply_markup=main_menu_kb)


@router.message(F.text == "📋 Список")
async def show_list(message: Message):
    await send_task_list(message, db.list_tasks())


@router.message(F.text == "📅 Неделя")
async def show_week(message: Message):
    today = datetime.now().date()
    end = today + timedelta(days=7)
    tasks = [
        t for t in db.list_tasks()
        if t["due_date"] and today.isoformat() <= t["due_date"] <= end.isoformat()
    ]
    await send_task_list(message, tasks)


@router.callback_query(F.data.startswith("done:"))
async def callback_done(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    if db.mark_done(task_id):
        await callback.message.edit_text(f"✅ Выполнено: {callback.message.text}")
    await callback.answer()


@router.callback_query(F.data.startswith("delete:"))
async def callback_delete(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    db.delete_task(task_id)
    await callback.message.delete()
    await callback.answer("Удалено")
