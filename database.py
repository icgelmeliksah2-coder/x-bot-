"""
Kanaks X Bot - Database Module v3 (Ultra Growth Edition)
SQLite ile istatistik, takip takibi, tweet dedup, geri takip oranı.
"""
import sqlite3
import os
from datetime import datetime, timedelta
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kanaks_stats.db")

_initialized = False


@contextmanager
def get_connection():
    """Context manager ile veritabanı bağlantısı."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Veritabanı tablolarını oluştur (lazy init)."""
    global _initialized
    if _initialized:
        return
    with get_connection() as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action_type TEXT NOT NULL,
            target TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS daily_stats (
            date TEXT PRIMARY KEY,
            likes INTEGER DEFAULT 0,
            follows INTEGER DEFAULT 0,
            unfollows INTEGER DEFAULT 0,
            tweets INTEGER DEFAULT 0,
            retweets INTEGER DEFAULT 0,
            quotes INTEGER DEFAULT 0
        )''')
        # Akıllı unfollow için: takip edilen kullanıcıları kaydet
        c.execute('''CREATE TABLE IF NOT EXISTS followed_users (
            username TEXT PRIMARY KEY,
            followed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            follows_back INTEGER DEFAULT 0
        )''')
        # Tweet dedup tablosu
        c.execute('''CREATE TABLE IF NOT EXISTS sent_tweets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tweet_text TEXT NOT NULL,
            sent_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
        # Haber takip tablosu
        c.execute('''CREATE TABLE IF NOT EXISTS shared_news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            link TEXT,
            shared_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
        # Yeni sütunları ekle (eski DB uyumu)
        try:
            c.execute("ALTER TABLE daily_stats ADD COLUMN retweets INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            c.execute("ALTER TABLE daily_stats ADD COLUMN quotes INTEGER DEFAULT 0")
        except Exception:
            pass
    _initialized = True


def log_action(action_type, target=""):
    """Bir aksiyonu kaydet (like, follow, unfollow, tweet, retweet, quote)."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO actions (action_type, target) VALUES (?, ?)", (action_type, target))

        today = datetime.now().strftime("%Y-%m-%d")
        c.execute("INSERT OR IGNORE INTO daily_stats (date) VALUES (?)", (today,))

        col_map = {
            "like": "likes", "follow": "follows", "unfollow": "unfollows",
            "tweet": "tweets", "retweet": "retweets", "quote": "quotes"
        }
        col = col_map.get(action_type)
        if col:
            c.execute(f"UPDATE daily_stats SET {col} = {col} + 1 WHERE date = ?", (today,))


def get_today_counts():
    """Bugünün istatistiklerini getir."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        today = datetime.now().strftime("%Y-%m-%d")
        c.execute("SELECT * FROM daily_stats WHERE date = ?", (today,))
        row = c.fetchone()
        if row:
            return {
                "likes": row["likes"], "follows": row["follows"],
                "unfollows": row["unfollows"], "tweets": row["tweets"],
                "retweets": row["retweets"] if "retweets" in row.keys() else 0,
                "quotes": row["quotes"] if "quotes" in row.keys() else 0,
            }
        return {"likes": 0, "follows": 0, "unfollows": 0, "tweets": 0, "retweets": 0, "quotes": 0}


def get_weekly_stats():
    """Son 7 günün istatistiklerini getir."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        c.execute("SELECT * FROM daily_stats WHERE date >= ? ORDER BY date", (week_ago,))
        rows = c.fetchall()
        return [dict(r) for r in rows]


def get_total_stats():
    """Toplam istatistikleri getir."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT SUM(likes) as likes, SUM(follows) as follows, "
                  "SUM(unfollows) as unfollows, SUM(tweets) as tweets, "
                  "SUM(retweets) as retweets, SUM(quotes) as quotes FROM daily_stats")
        row = c.fetchone()
        if row and row["likes"] is not None:
            return {
                "likes": row["likes"], "follows": row["follows"],
                "unfollows": row["unfollows"], "tweets": row["tweets"],
                "retweets": row["retweets"] or 0, "quotes": row["quotes"] or 0,
            }
        return {"likes": 0, "follows": 0, "unfollows": 0, "tweets": 0, "retweets": 0, "quotes": 0}


# ========== Akıllı Unfollow Fonksiyonları ==========

def add_followed_user(username: str):
    """Takip edilen kullanıcıyı kaydet."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO followed_users (username) VALUES (?)", (username,))


def get_old_follows(days: int = 3):
    """N günden eski takip edilen ve geri takip etmeyen kullanıcıları getir."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute(
            "SELECT username FROM followed_users WHERE followed_at < ? AND follows_back = 0",
            (cutoff,)
        )
        return [row["username"] for row in c.fetchall()]


def remove_followed_user(username: str):
    """Takipten çıkarılan kullanıcıyı listeden sil."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM followed_users WHERE username = ?", (username,))


def mark_follows_back(username: str):
    """Geri takip eden kullanıcıyı işaretle."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE followed_users SET follows_back = 1 WHERE username = ?", (username,))


# ========== Tweet Dedup ==========

def is_tweet_sent_recently(tweet_text: str, hours: int = 24) -> bool:
    """Bu tweet son N saat içinde atılmış mı?"""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        cutoff = (datetime.now() - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute(
            "SELECT COUNT(*) as cnt FROM sent_tweets WHERE tweet_text = ? AND sent_at > ?",
            (tweet_text, cutoff)
        )
        return c.fetchone()["cnt"] > 0


def save_sent_tweet(tweet_text: str):
    """Atılan tweeti kaydet."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO sent_tweets (tweet_text) VALUES (?)", (tweet_text,))
        # 7 günden eski kayıtları temizle
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute("DELETE FROM sent_tweets WHERE sent_at < ?", (week_ago,))


# ========== Performans Metrikleri ==========

def get_followback_rate() -> float:
    """Geri takip oranını hesapla."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) as total FROM followed_users")
        total = c.fetchone()["total"]
        if total == 0:
            return 0.0
        c.execute("SELECT COUNT(*) as backs FROM followed_users WHERE follows_back = 1")
        backs = c.fetchone()["backs"]
        return round(backs / total * 100, 1)


# ========== Haber Persistence ==========

def is_news_shared(title: str) -> bool:
    """Bu haber daha önce paylaşıldı mı?"""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) as cnt FROM shared_news WHERE title = ?", (title,))
        return c.fetchone()["cnt"] > 0


def save_shared_news(title: str, link: str = ""):
    """Paylaşılan haberi kaydet."""
    init_db()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO shared_news (title, link) VALUES (?, ?)", (title, link))
        # 30 günden eski haberleri temizle
        cutoff = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute("DELETE FROM shared_news WHERE shared_at < ?", (cutoff,))
