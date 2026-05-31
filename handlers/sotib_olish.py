import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states import BuyStates
from keyboards import get_cancel_keyboard, get_contact_keyboard, get_confirm_keyboard, get_main_menu, get_subscription_keyboard, get_admin_keyboard
from handlers.start import check_subscribed
from config import APPROVAL_CHANNEL
import database
from utils import delete_old_msg, save_new_msg

router = Router()


def _parse_contact(raw: str) -> str:
    t = raw.strip()
    if t.startswith("@"):
        return t
    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{3,31}", t):
        return "@" + t
    return t


@router.callback_query(F.data == "cancel_ad", BuyStates())
async def cb_cancel_buy(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("❌ E'lon bekor qilindi.", reply_markup=get_main_menu())
    await callback.answer()


# ── 1-qadam ───────────────────────────────────────────────────────────────────

@router.message(F.text == "🛍 Sotib olish")
async def buy_start(message: Message, state: FSMContext, bot: Bot):
    if database.is_user_banned(message.from_user.id):
        return
    await state.clear()
    if not await check_subscribed(bot, message.from_user.id):
        await message.answer("⚠️ Avval kanallarga a'zo bo'ling:", reply_markup=get_subscription_keyboard())
        return
    await state.set_state(BuyStates.budget)
    msg = await message.answer(
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🛍 <b>AKKAUNT SOTIB OLISH</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "💵 <b>1/3 — Byudjet</b>\n\n"
        "Qancha narxgacha akkaunt sotib olmoqchisiz?\n\n"
        "<i>Masalan: 300 000 so'm yoki 30$</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(BuyStates.budget, F.text)
async def buy_budget(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if len(t) < 2 or len(t) > 60:
        msg = await message.answer("⚠️ Byudjetni to'g'ri kiriting.\n<i>Masalan: 300 000 so'm</i>", parse_mode="HTML", reply_markup=get_cancel_keyboard())
        await save_new_msg(msg, state)
        return
    await state.update_data(budget=t)
    await state.set_state(BuyStates.requirements)
    msg = await message.answer(
        "👥 <b>2/3 — Talablar</b>\n\n"
        "Qanday akkaunt xohlaysiz?\n"
        "<i>(5–500 belgi)</i>\n\n"
        "<i>Masalan: Messi Epic, Ronaldo Legend bor bo'lsin</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(BuyStates.budget)
async def buy_budget_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> yozing.", parse_mode="HTML", reply_markup=get_cancel_keyboard())


@router.message(BuyStates.requirements, F.text)
async def buy_requirements(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if len(t) < 5 or len(t) > 500:
        msg = await message.answer("⚠️ Tavsif 5–500 belgi bo'lishi kerak.", reply_markup=get_cancel_keyboard())
        await save_new_msg(msg, state)
        return
    await state.update_data(requirements=t)
    await state.set_state(BuyStates.contact)
    msg = await message.answer(
        "👤 <b>3/3 — Aloqa</b>\n\n"
        "Telegram <b>username</b>, telefon yoki boshqa aloqa ma'lumotini kiriting.\n\n"
        "<i>Yoki quyidagi tugmani bosing:</i>",
        parse_mode="HTML",
        reply_markup=get_contact_keyboard(message.from_user.username)
    )
    await save_new_msg(msg, state)



@router.message(BuyStates.requirements)
async def buy_requirements_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> yozing.", parse_mode="HTML", reply_markup=get_cancel_keyboard())


@router.message(BuyStates.contact, F.text)
async def buy_contact(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    raw = message.text.strip()
    if len(raw) < 3 or len(raw) > 100:
        msg = await message.answer("⚠️ Aloqa ma'lumotini to'g'ri kiriting.", reply_markup=get_contact_keyboard(message.from_user.username))
        await save_new_msg(msg, state)
        return
    contact = _parse_contact(raw)
    await state.update_data(contact=contact)
    await state.set_state(BuyStates.confirm)

    data = await state.get_data()
    preview = (
        "┌─────────────────────────┐\n"
        "│   📋 <b>E'LON KO'RINISHI</b>   │\n"
        "└─────────────────────────┘\n\n"
        "🏷 <b>Tur:</b> Sotib olish\n"
        f"💵 <b>Byudjet:</b> {data['budget']}\n"
        f"📝 <b>Talablar:</b> {data['requirements']}\n"
        f"👤 <b>Aloqa:</b> {contact}\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "📢 @cocainefootball_shop\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "⬇️ Tasdiqlaysizmi?"
    )
    msg = await message.answer(
        text=preview,
        parse_mode="HTML",
        reply_markup=get_confirm_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(BuyStates.contact)
async def buy_contact_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> kiriting.", parse_mode="HTML", reply_markup=get_contact_keyboard(message.from_user.username))


@router.callback_query(BuyStates.confirm, F.data == "confirm_ad")
async def buy_confirm(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    await state.clear()

    ad_id = database.add_ad(
        user_id=callback.from_user.id,
        username=data['contact'],
        ad_type="sotib_olish",
        photo_id=None,
        max_sila=None,
        price=data['budget'],
        description=data['requirements']
    )

    admin_msg = (
        f"🛍️ <b>YANGI E'LON — SOTIB OLISH #{ad_id}</b>\n\n"
        f"💵 <b>Byudjet:</b> {data['budget']}\n"
        f"📝 <b>Talablar:</b> {data['requirements']}\n"
        f"👤 <b>Aloqa:</b> {data['contact']}\n\n"
        f"👤 <b>Yuboruvchi:</b> <a href='tg://user?id={callback.from_user.id}'>{callback.from_user.full_name}</a>"
    )

    try:
        await bot.send_message(
            chat_id=APPROVAL_CHANNEL,
            text=admin_msg,
            parse_mode="HTML",
            reply_markup=get_admin_keyboard(ad_id)
        )
        try:
            await callback.message.delete()
        except Exception:
            pass
        await callback.message.answer(
            "✅ <b>E'lon yuborildi!</b>\n\n"
            "Admin ko'rib chiqqandan so'ng\n"
            "📢 @cocainefootball_shop kanalga chiqariladi.",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
    except Exception as e:
        database.update_ad_status(ad_id, "error")
        await callback.message.answer(f"❌ Yuborishda xatolik.\n<code>{e}</code>", parse_mode="HTML", reply_markup=get_main_menu())
    await callback.answer()
