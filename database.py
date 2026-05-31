import sqlite3
import os
from config import DATABASE_NAME


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Jadval mavjud bo'lmasa yaratadi."""
    conn = _get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            username    TEXT,
            ad_type     TEXT    NOT NULL,
            photo_id    TEXT,
            max_sila    TEXT,
            price       TEXT,
            description TEXT,
            status      TEXT    DEFAULT 'pending',
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER UNIQUE NOT NULL,
            username    TEXT,
            is_banned   INTEGER DEFAULT 0,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def add_ad(
    user_id: int,
    username: str,
    ad_type: str,
    photo_id: str = None,
    max_sila: str = None,
    price: str = None,
    description: str = None,
) -> int:
    """Yangi e'lon qo'shadi va uning ID sini qaytaradi."""
    conn = _get_conn()
    cur = conn.execute(
        """
        INSERT INTO ads (user_id, username, ad_type, photo_id, max_sila, price, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, username, ad_type, photo_id, max_sila, price, description),
    )
    ad_id = cur.lastrowid
    conn.commit()
    conn.close()
    return ad_id


def get_ad(ad_id: int) -> dict | None:
    """E'lonni ID bo'yicha qaytaradi. Topilmasa None."""
    conn = _get_conn()
    row = conn.execute("SELECT * FROM ads WHERE id = ?", (ad_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_ad_status(ad_id: int, status: str) -> None:
    """E'lon statusini yangilaydi."""
    conn = _get_conn()
    conn.execute("UPDATE ads SET status = ? WHERE id = ?", (status, ad_id))
    conn.commit()
    conn.close()


def add_user(user_id: int, username: str = None) -> None:
    """Foydalanuvchini bazaga qo'shish."""
    conn = _get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
        (user_id, username)
    )
    conn.commit()
    conn.close()


def get_all_users() -> list[int]:
    """Barcha foydalanuvchilar idlarini qaytarish (ban qilinmaganlarini)."""
    conn = _get_conn()
    rows = conn.execute("SELECT user_id FROM users WHERE is_banned = 0").fetchall()
    conn.close()
    return [row['user_id'] for row in rows]


def is_user_banned(user_id: int) -> bool:
    """Foydalanuvchi ban qilinganini tekshirish."""
    conn = _get_conn()
    row = conn.execute("SELECT is_banned FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    if row and row['is_banned'] == 1:
        return True
    return False


def ban_user(user_id: int) -> bool:
    """Foydalanuvchini ban qilish. Agar foydalanuvchi topilsa True, yo'qsa False."""
    conn = _get_conn()
    row = conn.execute("SELECT id FROM users WHERE user_id = ?", (user_id,)).fetchone()
    if row:
        conn.execute("UPDATE users SET is_banned = 1 WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False


def unban_user(user_id: int) -> bool:
    """Foydalanuvchini bandan yechish."""
    conn = _get_conn()
    row = conn.execute("SELECT id FROM users WHERE user_id = ?", (user_id,)).fetchone()
    if row:
        conn.execute("UPDATE users SET is_banned = 0 WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return True
    conn.close()
    return False


def get_statistics() -> dict:
    """Bot statistikasini qaytaradi."""
    conn = _get_conn()
    total_users = conn.execute("SELECT COUNT(id) FROM users").fetchone()[0]
    today_users = conn.execute("SELECT COUNT(id) FROM users WHERE date(created_at) = date('now')").fetchone()[0]
    total_ads = conn.execute("SELECT COUNT(id) FROM ads").fetchone()[0]
    today_ads = conn.execute("SELECT COUNT(id) FROM ads WHERE date(created_at) = date('now')").fetchone()[0]
    conn.close()
    
    return {
        "total_users": total_users,
        "today_users": today_users,
        "total_ads": total_ads,
        "today_ads": today_ads
    }

