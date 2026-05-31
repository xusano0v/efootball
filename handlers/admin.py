import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import html as _html
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from states import AdminStates
from keyboards import get_admin_main_menu, get_admin_cancel_keyboard, get_main_menu
from config import ADMIN_ID, CHANNEL_2
import asyncio
import database

router = Router()


def _channel_post(ad: dict) -> str:
    esc = _html.escape
    sila  = esc(str(ad.get("max_sila")   or ""))
    price = esc(str(ad.get("price")      or ""))
    desc  = esc(str(ad.get("description") or ""))
    user  = esc(str(ad.get("username")   or ""))
   
    if ad["ad_type"] == "sotish":
        return (
            "💰 <b>SOTILADI</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⚡ <b>Max sila:</b> {sila}\n"
            f"💵 <b>Narx:</b> {price}\n"
            f"📝 <b>Tavsif:</b> {desc}\n"
            f"👤 <b>Aloqa:</b> {user}\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>Savdo admin orqali amalga oshiriladi!</b>\n📢 <b>Cocain eFootball Shop</b>\n🔗 @cocainefootball_shop"
        )
    elif ad["ad_type"] == "obmen":
        return (
            "🔄 <b>OBMEN</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⚡ <b>Max sila:</b> {sila}\n"
            f"📝 <b>Obmen sharti:</b> {desc}\n"
            f"👤 <b>Aloqa:</b> {user}\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>Savdo admin orqali amalga oshiriladi!</b>\n📢 <b>Cocain eFootball Shop</b>\n🔗 @cocainefootball_shop"
        )
    elif ad["ad_type"] == "sotib_olish":
        return (
            "🛍️ <b>SOTIB OLINADI</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"💵 <b>Byudjet:</b> {price}\n"
            f"📝 <b>Talablar:</b> {desc}\n"
            f"👤 <b>Aloqa:</b> {user}\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>Savdo admin orqali amalga oshiriladi!</b>\n📢 <b>Cocain eFootball Shop</b>\n🔗 @cocainefootball_shop"
        )
    return ""


@router.callback_query(F.data.startswith("approve:"))
async def approve(callback: CallbackQuery, bot: Bot):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Siz admin emassiz!", show_alert=True)
        return

    ad_id = int(callback.data.split(":")[1])
    ad = database.get_ad(ad_id)
    if not ad:
        await callback.answer("❌ E'lon topilmadi!", show_alert=True)
        return
    if ad["status"] != "pending":
        await callback.answer(f"⚠️ Allaqachon ko'rib chiqilgan ({ad['status']})", show_alert=True)
        return

    database.update_ad_status(ad_id, "approved")
    post = _channel_post(ad)

    try:
        if ad.get("photo_id"):
            await bot.send_photo(chat_id=CHANNEL_2, photo=ad["photo_id"], caption=post, parse_mode="HTML")
        else:
            await bot.send_message(chat_id=CHANNEL_2, text=post, parse_mode="HTML")
    except Exception as e:
        database.update_ad_status(ad_id, "pending")
        await callback.answer(f"❌ Kanalga yuborishda xato!\n{str(e)[:100]}", show_alert=True)
        return

    # Foydalanuvchiga xabar
    try:
        await bot.send_message(
            chat_id=ad["user_id"],
            text=(
                "🎉 <b>Tabriklaymiz!</b>\n\n"
                f"E'loningiz <b>#{ad_id}</b> tasdiqlandi va\n"
                "📢 @cocainefootball_shop kanalga joylandi!"
            ),
            parse_mode="HTML"
        )
    except Exception:
        pass

    # Admin xabarini yangilash
    try:
        suffix = "\n\n✅ <b>TASDIQLANDI va kanalga joylandi</b>"
        if callback.message.photo:
            await callback.message.edit_caption(
                caption=(callback.message.caption or "") + suffix,
                reply_markup=None, parse_mode="HTML"
            )
        else:
            await callback.message.edit_text(
                text=(callback.message.text or "") + suffix,
                reply_markup=None, parse_mode="HTML"
            )
    except Exception:
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass

    await callback.answer("✅ Tasdiqlandi!")


@router.callback_query(F.data.startswith("reject:"))
async def reject(callback: CallbackQuery, bot: Bot):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Siz admin emassiz!", show_alert=True)
        return

    ad_id = int(callback.data.split(":")[1])
    ad = database.get_ad(ad_id)
    if not ad:
        await callback.answer("❌ E'lon topilmadi!", show_alert=True)
        return
    if ad["status"] != "pending":
        await callback.answer(f"⚠️ Allaqachon ko'rib chiqilgan ({ad['status']})", show_alert=True)
        return

    database.update_ad_status(ad_id, "rejected")

    try:
        await bot.send_message(
            chat_id=ad["user_id"],
            text=(
                "😔 <b>E'loningiz rad etildi.</b>\n\n"
                f"E'lon #{ad_id} admin tomonidan qabul qilinmadi.\n"
                "Qayta yuborish uchun /start bosing."
            ),
            parse_mode="HTML"
        )
    except Exception:
        pass

    try:
        suffix = "\n\n❌ <b>RAD ETILDI</b>"
        if callback.message.photo:
            await callback.message.edit_caption(
                caption=(callback.message.caption or "") + suffix,
                reply_markup=None, parse_mode="HTML"
            )
        else:
            await callback.message.edit_text(
                text=(callback.message.text or "") + suffix,
                reply_markup=None, parse_mode="HTML"
            )
    except Exception:
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass

    await callback.answer("❌ Rad etildi!")


# ── ADMIN PANEL ─────────────────────────────────────────────────────────────

@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.clear()
    await message.answer("🛠 <b>Admin panelga xush kelibsiz!</b>", parse_mode="HTML", reply_markup=get_admin_main_menu())


@router.message(F.text == "🏠 Asosiy menyu")
async def admin_home(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.clear()
    await message.answer("🏠 Asosiy menyuga qaytdingiz.", reply_markup=get_main_menu())


@router.message(F.text == "❌ Admin bekor qilish")
async def admin_cancel(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.clear()
    await message.answer("❌ Barcha amallar bekor qilindi.", reply_markup=get_admin_main_menu())


@router.message(F.text == "📊 Statistika")
async def admin_stats(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    stats = database.get_statistics()
    text = (
        "📊 <b>BOT STATISTIKASI</b>\n\n"
        f"👥 Umumiy foydalanuvchilar: <b>{stats['total_users']}</b> ta\n"
        f"🆕 Bugun qo'shilganlar: <b>{stats['today_users']}</b> ta\n\n"
        f"📝 Jami e'lonlar: <b>{stats['total_ads']}</b> ta\n"
        f"📅 Bugungi e'lonlar: <b>{stats['today_ads']}</b> ta"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "📨 Xabar tarqatish")
async def broadcast_start(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.set_state(AdminStates.broadcast_msg)
    await message.answer(
        "📨 <b>Xabar yuboring</b>\n\n"
        "Barcha foydalanuvchilarga yuboriladigan xabarni (matn, rasm, video) yuboring.",
        parse_mode="HTML",
        reply_markup=get_admin_cancel_keyboard()
    )


@router.message(AdminStates.broadcast_msg)
async def broadcast_send(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    users = database.get_all_users()
    if not users:
        await message.answer("❌ Bazada foydalanuvchilar yo'q.", reply_markup=get_admin_main_menu())
        return

    await message.answer(f"⏳ <b>Xabar yuborish boshlandi.</b>\nFoydalanuvchilar soni: {len(users)} ta", parse_mode="HTML")

    success = 0
    fail = 0
    for uid in users:
        try:
            await message.send_copy(chat_id=uid)
            success += 1
        except Exception:
            fail += 1
        await asyncio.sleep(0.05)  # Telegram limitiga tushmaslik uchun

    await message.answer(
        f"✅ <b>Xabar tarqatish yakunlandi.</b>\n\n"
        f"📨 Muvaffaqiyatli: <b>{success}</b>\n"
        f"❌ Xato: <b>{fail}</b>",
        parse_mode="HTML",
        reply_markup=get_admin_main_menu()
    )


@router.message(F.text == "🚫 Ban qilish")
async def ban_start(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.set_state(AdminStates.ban_user)
    await message.answer(
        "🚫 <b>Foydalanuvchini bloklash</b>\n\n"
        "Foydalanuvchi ID raqamini kiriting:",
        parse_mode="HTML",
        reply_markup=get_admin_cancel_keyboard()
    )


@router.message(AdminStates.ban_user, F.text)
async def ban_process(message: Message, state: FSMContext):
    uid_str = message.text.strip()
    if not uid_str.isdigit():
        await message.answer("⚠️ Iltimos, faqat raqamli ID kiriting.")
        return
    uid = int(uid_str)
    
    if database.ban_user(uid):
        await message.answer(f"✅ Foydalanuvchi {uid} ban qilindi.", reply_markup=get_admin_main_menu())
    else:
        await message.answer(f"❌ Foydalanuvchi {uid} bazadan topilmadi.", reply_markup=get_admin_main_menu())
    await state.clear()


@router.message(F.text == "✅ Bandan yechish")
async def unban_start(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.set_state(AdminStates.unban_user)
    await message.answer(
        "✅ <b>Foydalanuvchini bandan yechish</b>\n\n"
        "Foydalanuvchi ID raqamini kiriting:",
        parse_mode="HTML",
        reply_markup=get_admin_cancel_keyboard()
    )


@router.message(AdminStates.unban_user, F.text)
async def unban_process(message: Message, state: FSMContext):
    uid_str = message.text.strip()
    if not uid_str.isdigit():
        await message.answer("⚠️ Iltimos, faqat raqamli ID kiriting.")
        return
    uid = int(uid_str)
    
    if database.unban_user(uid):
        await message.answer(f"✅ Foydalanuvchi {uid} bandan yechildi.", reply_markup=get_admin_main_menu())
    else:
        await message.answer(f"❌ Foydalanuvchi {uid} bazadan topilmadi.", reply_markup=get_admin_main_menu())
    await state.clear()
