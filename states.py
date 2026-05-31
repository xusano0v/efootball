from aiogram.fsm.state import StatesGroup, State


class SellStates(StatesGroup):
    photo = State()
    max_sila = State()
    price = State()
    description = State()
    contact = State()
    confirm = State()


class ExchangeStates(StatesGroup):
    photo = State()
    max_sila = State()
    exchange_info = State()
    contact = State()
    confirm = State()


class BuyStates(StatesGroup):
    budget = State()
    requirements = State()
    contact = State()
    confirm = State()


class AdminStates(StatesGroup):
    broadcast_msg = State()
    ban_user = State()
    unban_user = State()
