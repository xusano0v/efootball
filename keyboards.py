from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from config import CHANNEL_1, CHANNEL_2


# ─── Reply klaviaturalar ───────────────────────────────────────────────────────

def get_main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="💰 Sotish"),
        KeyboardButton(text="🛍 Sotib olish"),
    )
    builder.row(
        KeyboardButton(text="🔁 Obmen"),
        KeyboardButton(text="📞 Admin"),
    )
    return builder.as_markup(resize_keyboard=True)


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="❌ Bekor qilish"))
    return builder.as_markup(resize_keyboard=True)


def get_contact_keyboard(username: str | None = None) -> ReplyKeyboardMarkup:
    """Username tugmasi + bekor qilish. Username yo'q bo'lsa faqat bekor qilish."""
    builder = ReplyKeyboardBuilder()
    if username:
        builder.row(KeyboardButton(text=f"@{username}"))
    builder.row(KeyboardButton(text="❌ Bekor qilish"))
    return builder.as_markup(resize_keyboard=True)


def get_admin_main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📊 Statistika"),
        KeyboardButton(text="📨 Xabar tarqatish")
    )
    builder.row(
        KeyboardButton(text="🚫 Ban qilish"),
        KeyboardButton(text="✅ Bandan yechish")
    )
    builder.row(KeyboardButton(text="🏠 Asosiy menyu"))
    return builder.as_markup(resize_keyboard=True)


def get_admin_cancel_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="❌ Admin bekor qilish"))
    return builder.as_markup(resize_keyboard=True)


# ─── Inline klaviaturalar ──────────────────────────────────────────────────────

def get_subscription_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(
        text="📢 Kanal 1 — @cocainefootball",
        url=f"https://t.me/{CHANNEL_1.lstrip('@')}"
    ))
    builder.row(InlineKeyboardButton(
        text="📢 Kanal 2 — @cocainefootball_shop",
        url=f"https://t.me/{CHANNEL_2.lstrip('@')}"
    ))
    builder.row(InlineKeyboardButton(
        text="✅ A'zolikni tekshirish",
        callback_data="check_sub"
    ))
    return builder.as_markup()


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data="confirm_ad"),
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel_ad"),
    )
    return builder.as_markup()


def get_admin_keyboard(ad_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve:{ad_id}"),
        InlineKeyboardButton(text="❌ Rad etish",  callback_data=f"reject:{ad_id}"),
    )
    return builder.as_markup()
