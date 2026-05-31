from aiogram.types import Message
from aiogram.fsm.context import FSMContext

async def delete_old_msg(message: Message, state: FSMContext):
    """FSM contextdan oldingi bot xabarini o'qib, uni o'chirib yuboradi."""
    data = await state.get_data()
    old_msg_id = data.get("last_bot_msg_id")
    if old_msg_id:
        try:
            await message.bot.delete_message(chat_id=message.chat.id, message_id=old_msg_id)
        except Exception:
            pass

async def save_new_msg(sent_msg: Message, state: FSMContext):
    """Yangi yuborilgan xabar ID sini FSM contextga saqlaydi."""
    await state.update_data(last_bot_msg_id=sent_msg.message_id)
