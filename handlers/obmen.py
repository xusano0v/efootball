import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states import ExchangeStates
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


@router.callback_query(F.data == "cancel_ad", ExchangeStates())
async def cb_cancel_obmen(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("❌ E'lon bekor qilindi.", reply_markup=get_main_menu())
    await callback.answer()


# ── 1-qadam ───────────────────────────────────────────────────────────────────

@router.message(F.text == "🔁 Obmen")
async def exchange_start(message: Message, state: FSMContext, bot: Bot):
    if database.is_user_banned(message.from_user.id):
        return
    await state.clear()
    if not await check_subscribed(bot, message.from_user.id):
        await message.answer("⚠️ Avval kanallarga a'zo bo'ling:", reply_markup=get_subscription_keyboard())
        return
    await state.set_state(ExchangeStates.photo)
    msg = await message.answer(
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔁 <b>AKKAUNT OBMEN</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📸 <b>1/4 — Akkaunt skrinshoti</b>\n\n"
        "Akkauntingiz <b>rasmini</b> yuboring.\n"
        "<i>(Hujjat emas, oddiy foto)</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(ExchangeStates.photo, F.photo)
async def exchange_photo(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    await state.update_data(photo_id=message.photo[-1].file_id)
    await state.set_state(ExchangeStates.max_sila)
    msg = await message.answer(
        "⚡ <b>2/4 — Max sila</b>\n\n"
        "Akkauntning <b>max silasini</b> kiriting.\n"
        "📊 Qiymat: <b>3000 – 4500</b>\n\n"
        "<i>Masalan: 3500</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(ExchangeStates.photo)
async def exchange_photo_wrong(message: Message):
    await message.answer(
        "⚠️ Iltimos <b>rasm (foto)</b> yuboring!",
        parse_mode="HTML", reply_markup=get_cancel_keyboard()
    )


@router.message(ExchangeStates.max_sila, F.text)
async def exchange_max_sila(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if not t.isdigit() or not (3000 <= int(t) <= 4500):
        msg = await message.answer(
            "⚠️ <b>Noto'g'ri!</b> 3000 dan 4500 gacha raqam kiriting.",
            parse_mode="HTML", reply_markup=get_cancel_keyboard()
        )
        await save_new_msg(msg, state)
        return
    await state.update_data(max_sila=t)
    await state.set_state(ExchangeStates.exchange_info)
    msg = await message.answer(
        "📝 <b>3/4 — Obmen sharti</b>\n\n"
        "Qanday akkauntga almashtirmoqchisiz?\n"
        "<i>(5–500 belgi)</i>\n\n"
        "<i>Masalan: Epic Messi bor akkauntga, yoki Real Madrid akkauntiga</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(ExchangeStates.max_sila)
async def exchange_max_sila_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>raqam</b> kiriting (3000–4500).", parse_mode="HTML", reply_markup=get_cancel_keyboard())


@router.message(ExchangeStates.exchange_info, F.text)
async def exchange_info_handler(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if len(t) < 5 or len(t) > 500:
        msg = await message.answer("⚠️ Tavsif 5–500 belgi bo'lishi kerak.", reply_markup=get_cancel_keyboard())
        await save_new_msg(msg, state)
        return
    await state.update_data(exchange_info=t)
    await state.set_state(ExchangeStates.contact)
    msg = await message.answer(
        "👤 <b>4/4 — Aloqa</b>\n\n"
        "Telegram <b>username</b>, telefon yoki boshqa aloqa ma'lumotini kiriting.\n\n"
        "<i>Yoki quyidagi tugmani bosing:</i>",
        parse_mode="HTML",
        reply_markup=get_contact_keyboard(message.from_user.username)
    )
    await save_new_msg(msg, state)



@router.message(ExchangeStates.exchange_info)
async def exchange_info_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> yozing.", parse_mode="HTML", reply_markup=get_cancel_keyboard())


@router.message(ExchangeStates.contact, F.text)
async def exchange_contact(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    raw = message.text.strip()
    if len(raw) < 3 or len(raw) > 100:
        msg = await message.answer("⚠️ Aloqa ma'lumotini to'g'ri kiriting.", reply_markup=get_contact_keyboard(message.from_user.username))
        await save_new_msg(msg, state)
        return
    contact = _parse_contact(raw)
    await state.update_data(contact=contact)
    await state.set_state(ExchangeStates.confirm)

    data = await state.get_data()
    preview = (
        "┌─────────────────────────┐\n"
        "│   📋 <b>E'LON KO'RINISHI</b>   │\n"
        "└─────────────────────────┘\n\n"
        "🏷 <b>Tur:</b> Obmen\n"
        f"⚡ <b>Max sila:</b> {data['max_sila']}\n"
        f"📝 <b>Obmen sharti:</b> {data['exchange_info']}\n"
        f"👤 <b>Aloqa:</b> {contact}\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "📢 @cocainefootball_shop\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "⬇️ Tasdiqlaysizmi?"
    )
    msg = await message.answer_photo(
        photo=data['photo_id'],
        caption=preview,
        parse_mode="HTML",
        reply_markup=get_confirm_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(ExchangeStates.contact)
async def exchange_contact_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> kiriting.", parse_mode="HTML", reply_markup=get_contact_keyboard(message.from_user.username))


@router.callback_query(ExchangeStates.confirm, F.data == "confirm_ad")
async def exchange_confirm(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    await state.clear()

    ad_id = database.add_ad(
        user_id=callback.from_user.id,
        username=data['contact'],
        ad_type="obmen",
        photo_id=data['photo_id'],
        max_sila=data['max_sila'],
        price=None,
        description=data['exchange_info']
    )

    admin_msg = (
        f"🔄 <b>YANGI E'LON — OBMEN #{ad_id}</b>\n\n"
        f"⚡ <b>Max sila:</b> {data['max_sila']}\n"
        f"📝 <b>Obmen sharti:</b> {data['exchange_info']}\n"
        f"👤 <b>Aloqa:</b> {data['contact']}\n\n"
        f"👤 <b>Yuboruvchi:</b> <a href='tg://user?id={callback.from_user.id}'>{callback.from_user.full_name}</a>"
    )

    try:
        await bot.send_photo(
            chat_id=APPROVAL_CHANNEL,
            photo=data['photo_id'],
            caption=admin_msg,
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
