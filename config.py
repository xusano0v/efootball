import os
import sys

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0").strip())
CHANNEL_1 = os.getenv("CHANNEL_1", "@cocainefootball").strip()
CHANNEL_2 = os.getenv("CHANNEL_2", "@cocainefootball_shop").strip()

# APPROVAL_CHANNEL — raqam (user ID) yoki kanal username bo'lishi mumkin
_approval_raw = os.getenv("APPROVAL_CHANNEL", str(ADMIN_ID)).strip()
APPROVAL_CHANNEL = int(_approval_raw) if _approval_raw.lstrip("-").isdigit() else _approval_raw

DATABASE_NAME = "bot_data.db"
