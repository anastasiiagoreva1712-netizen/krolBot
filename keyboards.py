from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

main_menu_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Добавить задачу")],
        [KeyboardButton(text="📋 Список"), KeyboardButton(text="📅 Неделя")],
    ],
    resize_keyboard=True,
)


def task_actions_kb(task_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Готово", callback_data=f"done:{task_id}"),
                InlineKeyboardButton(text="🗑 Удалить", callback_data=f"delete:{task_id}"),
            ]
        ]
    )
