import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states import SellStates
from keyboards import get_cancel_keyboard, get_contact_keyboard, get_confirm_keyboard, get_main_menu, get_subscription_keyboard, get_admin_keyboard
from handlers.start import check_subscribed
from config import APPROVAL_CHANNEL
import database
from utils import delete_old_msg, save_new_msg

router = Router()


def _parse_contact(raw: str) -> str:
    """@ bor bo'lsa — shunday; lotin+raqam+_ bo'lsa @ qo'sh; aks holda o'zgarishsiz."""
    t = raw.strip()
    if t.startswith("@"):
        return t
    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{3,31}", t):
        return "@" + t
    return t


# ── Bekor qilish ──────────────────────────────────────────────────────────────

@router.message(F.text == "❌ Bekor qilish")
async def cancel(message: Message, state: FSMContext):
    st = await state.get_state()
    await state.clear()
    if st:
        await message.answer("❌ Bekor qilindi.", reply_markup=get_main_menu())
    else:
        await message.answer("🏠 Asosiy menyu:", reply_markup=get_main_menu())


@router.callback_query(F.data == "cancel_ad")
async def cb_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("❌ E'lon bekor qilindi.", reply_markup=get_main_menu())
    await callback.answer()


# ── 1-qadam: Boshlash ─────────────────────────────────────────────────────────

@router.message(F.text == "💰 Sotish")
async def sell_start(message: Message, state: FSMContext, bot: Bot):
    if database.is_user_banned(message.from_user.id):
        return
    await state.clear()
    if not await check_subscribed(bot, message.from_user.id):
        await message.answer("⚠️ Avval kanallarga a'zo bo'ling:", reply_markup=get_subscription_keyboard())
        return
    await state.set_state(SellStates.photo)
    msg = await message.answer(
        "━━━━━━━━━━━━━━━━━━━━\n"
        "💰 <b>AKKAUNT SOTISH</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📸 <b>1/5 — Akkaunt skrinshoti</b>\n\n"
        "Akkauntingiz <b>rasmini</b> yuboring.\n"
        "<i>(Hujjat emas, oddiy foto)</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



# ── 2-qadam: Foto ─────────────────────────────────────────────────────────────

@router.message(SellStates.photo, F.photo)
async def sell_photo(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    await state.update_data(photo_id=message.photo[-1].file_id)
    await state.set_state(SellStates.max_sila)
    msg = await message.answer(
        "⚡ <b>2/5 — Max sila</b>\n\n"
        "Akkauntning <b>max silasini</b> kiriting.\n"
        "📊 Qiymat: <b>3000 – 4500</b>\n\n"
        "<i>Masalan: 3500</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(SellStates.photo)
async def sell_photo_wrong(message: Message):
    await message.answer(
        "⚠️ Iltimos <b>rasm (foto)</b> yuboring!\n"
        "Fayl, matn yoki stiker qabul qilinmaydi.",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )


# ── 3-qadam: Max sila ─────────────────────────────────────────────────────────

@router.message(SellStates.max_sila, F.text)
async def sell_max_sila(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if not t.isdigit() or not (3000 <= int(t) <= 4500):
        msg = await message.answer(
            "⚠️ <b>Noto'g'ri!</b> 3000 dan 4500 gacha raqam kiriting.\n"
            "<i>Masalan: 3500</i>",
            parse_mode="HTML",
            reply_markup=get_cancel_keyboard()
        )
        await save_new_msg(msg, state)
        return
    await state.update_data(max_sila=t)
    await state.set_state(SellStates.price)
    msg = await message.answer(
        "💵 <b>3/5 — Narx</b>\n\n"
        "Akkaunt <b>narxini</b> kiriting.\n\n"
        "<i>Masalan: 200 000 so'm yoki 20$</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(SellStates.max_sila)
async def sell_max_sila_wrong(message: Message):
    await message.answer(
        "⚠️ Faqat <b>raqam</b> kiriting (3000–4500).",
        parse_mode="HTML", reply_markup=get_cancel_keyboard()
    )


# ── 4-qadam: Narx ─────────────────────────────────────────────────────────────

@router.message(SellStates.price, F.text)
async def sell_price(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if len(t) < 2 or len(t) > 60:
        msg = await message.answer(
            "⚠️ Narxni to'g'ri kiriting.\n<i>Masalan: 200 000 so'm yoki 20$</i>",
            parse_mode="HTML", reply_markup=get_cancel_keyboard()
        )
        await save_new_msg(msg, state)
        return
    await state.update_data(price=t)
    await state.set_state(SellStates.description)
    msg = await message.answer(
        "📝 <b>4/5 — Tavsif</b>\n\n"
        "Akkaunt haqida <b>qisqacha ma'lumot</b> yozing.\n"
        "<i>(5–500 belgi)</i>\n\n"
        "<i>Masalan: 3 yillik akkaunt, Epic Messi bor</i>",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await save_new_msg(msg, state)



@router.message(SellStates.price)
async def sell_price_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> yozing.", parse_mode="HTML", reply_markup=get_cancel_keyboard())


# ── 5-qadam: Tavsif ───────────────────────────────────────────────────────────

@router.message(SellStates.description, F.text)
async def sell_description(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    t = message.text.strip()
    if len(t) < 5 or len(t) > 500:
        msg = await message.answer(
            "⚠️ Tavsif 5–500 belgi bo'lishi kerak.",
            parse_mode="HTML", reply_markup=get_cancel_keyboard()
        )
        await save_new_msg(msg, state)
        return
    await state.update_data(description=t)
    await state.set_state(SellStates.contact)
    msg = await message.answer(
        "👤 <b>5/5 — Aloqa</b>\n\n"
        "Telegram <b>username</b>, telefon yoki boshqa aloqa ma'lumotini kiriting.\n\n"
        "<i>Yoki quyidagi tugmani bosing:</i>",
        parse_mode="HTML",
        reply_markup=get_contact_keyboard(message.from_user.username)
    )
    await save_new_msg(msg, state)



@router.message(SellStates.description)
async def sell_description_wrong(message: Message):
    await message.answer("⚠️ Faqat <b>matn</b> yozing.", parse_mode="HTML", reply_markup=get_cancel_keyboard())


# ── 6-qadam: Aloqa ────────────────────────────────────────────────────────────

@router.message(SellStates.contact, F.text)
async def sell_contact(message: Message, state: FSMContext):
    await delete_old_msg(message, state)
    raw = message.text.strip()
    if len(raw) < 3 or len(raw) > 100:
        msg = await message.answer(
            "⚠️ Aloqa ma'lumotini to'g'ri kiriting.",
            parse_mode="HTML",
            reply_markup=get_contact_keyboard(message.from_user.username)
        )
        await save_new_msg(msg, state)
        return
    contact = _parse_contact(raw)
    await state.update_data(contact=contact)
    await state.set_state(SellStates.confirm)

    data = await state.get_data()
    preview = (
        "┌─────────────────────────┐\n"
        "│   📋 <b>E'LON KO'RINISHI</b>   │\n"
        "└─────────────────────────┘\n\n"
        "🏷 <b>Tur:</b> Sotiladi\n"
        f"⚡ <b>Max sila:</b> {data['max_sila']}\n"
        f"💵 <b>Narx:</b> {data['price']}\n"
        f"📝 <b>Tavsif:</b> {data['description']}\n"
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



@router.message(SellStates.contact)
async def sell_contact_wrong(message: Message):
    await message.answer(
        "⚠️ Faqat <b>matn</b> kiriting (username, telefon va h.k.).",
        parse_mode="HTML",
        reply_markup=get_contact_keyboard(message.from_user.username)
    )


# ── 7-qadam: Tasdiqlash ───────────────────────────────────────────────────────

@router.callback_query(SellStates.confirm, F.data == "confirm_ad")
async def sell_confirm(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    await state.clear()

    ad_id = database.add_ad(
        user_id=callback.from_user.id,
        username=data['contact'],
        ad_type="sotish",
        photo_id=data['photo_id'],
        max_sila=data['max_sila'],
        price=data['price'],
        description=data['description']
    )

    admin_msg = (
        f"🆕 <b>YANGI E'LON — SOTISH #{ad_id}</b>\n\n"
        f"⚡ <b>Max sila:</b> {data['max_sila']}\n"
        f"💵 <b>Narx:</b> {data['price']}\n"
        f"📝 <b>Tavsif:</b> {data['description']}\n"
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
        await callback.message.answer(
            f"❌ Yuborishda xatolik.\n<code>{e}</code>",
            parse_mode="HTML",
            reply_markup=get_main_menu()
        )
    await callback.answer()
