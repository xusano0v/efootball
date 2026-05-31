import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from keyboards import get_main_menu, get_subscription_keyboard
from config import CHANNEL_1, CHANNEL_2
import database

router = Router()

WELCOME = (
    "╔══════════════════════╗\n"
    "║  <b>Cocain eFootball Shop</b>  ║\n"
    "╚══════════════════════╝\n\n"
    "⚽ <b>eFootball mobile akkaunt</b>\n"
    "    savdo va obmen markazi\n\n"
    "┌─────────────────────────┐\n"
    "│  💰 <b>Sotish</b>  — akkaunt sot  │\n"
    "│  🛍 <b>Sotib olish</b> — akkaunt ol │\n"
    "│  🔁 <b>Obmen</b>  — akkaunt almashtir │\n"
    "└─────────────────────────┘\n\n"
    "👇 Quyidan bo'limni tanlang:"
)


async def check_subscribed(bot: Bot, user_id: int) -> bool:
    for ch in [CHANNEL_1, CHANNEL_2]:
        try:
            m = await bot.get_chat_member(chat_id=ch, user_id=user_id)
            if m.status in ("left", "kicked", "banned"):
                return False
        except Exception:
            return False
    return True


@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    database.add_user(user_id, message.from_user.username)
    
    if database.is_user_banned(user_id):
        await message.answer("🚫 Kechirasiz, siz botdan foydalanishdan chetlashtirilgansiz.")
        return

    if await check_subscribed(bot, user_id):
        await message.answer(WELCOME, parse_mode="HTML", reply_markup=get_main_menu())
    else:
        await message.answer(
            "⚠️ <b>Botdan foydalanish uchun\nikkala kanalga a'zo bo'ling!</b>\n\n"
            "A'zo bo'lgach ✅ tugmasini bosing.",
            parse_mode="HTML",
            reply_markup=get_subscription_keyboard()
        )


@router.callback_query(F.data == "check_sub")
async def cb_check_sub(callback: CallbackQuery, bot: Bot, state: FSMContext):
    user_id = callback.from_user.id
    if database.is_user_banned(user_id):
        await callback.answer("🚫 Siz ban qilingansiz.", show_alert=True)
        return

    if await check_subscribed(bot, user_id):
        await state.clear()
        database.add_user(user_id, callback.from_user.username)
        try:
            await callback.message.delete()
        except Exception:
            pass
        await callback.message.answer(
            "✅ <b>A'zolik tasdiqlandi!</b>\n\n" + WELCOME,
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
        await callback.answer()
    else:
        await callback.answer(
            "❌ Hali a'zo emassiz!\nIltimos avval kanallarga a'zo bo'ling.",
            show_alert=True
        )


@router.message(F.text == "📞 Admin")
async def contact_admin(message: Message, bot: Bot, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    if database.is_user_banned(user_id):
        return

    if not await check_subscribed(bot, user_id):
        await message.answer(
            "⚠️ Botdan foydalanish uchun kanallarga a'zo bo'ling:",
            reply_markup=get_subscription_keyboard()
        )
        return
    await message.answer(
        "📞 <b>Admin bilan bog'lanish</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Savol, muammo yoki taklif uchun:\n\n"
        "👤 <b>@cocain_6767</b>\n"
        "━━━━━━━━━━━━━━━━━━━━",
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )
