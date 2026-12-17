"""SQLite storage: users, per-user cards, SM-2 scheduling, weak topics, daily usage."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import date, timedelta


def connect(path: str | None = None) -> sqlite3.Connection:
    db = sqlite3.connect(path or os.getenv("STUDY_DB", "study_v2.db"), check_same_thread=False, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt TEXT, pw TEXT);
    CREATE TABLE IF NOT EXISTS cards(
      id INTEGER PRIMARY KEY, user TEXT, kind TEXT, topic TEXT, question TEXT, answer TEXT,
      options TEXT, quote TEXT, reps INTEGER DEFAULT 0, gap INTEGER DEFAULT 0,
      ease REAL DEFAULT 2.5, due TEXT);
    CREATE TABLE IF NOT EXISTS reviews(card_id INTEGER, user TEXT, quality INTEGER, day TEXT);
    CREATE TABLE IF NOT EXISTS usage(user TEXT, day TEXT, n INTEGER, PRIMARY KEY(user, day));
    CREATE INDEX IF NOT EXISTS idx_cards_user_due ON cards(user, due);
    """)
    return db


# ---------- accounts ----------
def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()


def create_user(db, name: str, password: str) -> bool:
    salt = secrets.token_hex(16)
    try:
        db.execute("INSERT INTO users VALUES(?,?,?)", (name, salt, _hash(password, salt)))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def check_user(db, name: str, password: str) -> bool:
    row = db.execute("SELECT * FROM users WHERE name=?", (name,)).fetchone()
    return bool(row) and hmac.compare_digest(row["pw"], _hash(password, row["salt"]))


# ---------- daily usage (cost control) ----------
def used_today(db, user: str) -> int:
    row = db.execute("SELECT n FROM usage WHERE user=? AND day=?", (user, date.today().isoformat())).fetchone()
    return row["n"] if row else 0


def bump(db, *users: str) -> None:
    for u in users:
        db.execute("""INSERT INTO usage VALUES(?,?,1) ON CONFLICT(user,day) DO UPDATE SET n=n+1""",
                   (u, date.today().isoformat()))
    db.commit()


# ---------- cards ----------
def add(db, user: str, items) -> None:
    for i in items:
        db.execute("INSERT INTO cards(user,kind,topic,question,answer,options,quote,due) VALUES(?,?,?,?,?,?,?,?)",
                   (user, i.kind, i.topic.strip().lower(), i.question, i.answer,
                    json.dumps(i.options), i.source_quote, date.today().isoformat()))
    db.commit()


def questions(db, user: str) -> list[str]:
    return [r["question"] for r in db.execute("SELECT question FROM cards WHERE user=?", (user,))]


def sm2(reps: int, gap: int, ease: float, quality: int) -> tuple[int, int, float]:
    """quality 0-5; below 3 means forgotten."""
    ease = max(1.3, ease + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if quality < 3:
        return 0, 1, ease
    gap = 1 if reps == 0 else 6 if reps == 1 else round(gap * ease)
    return reps + 1, gap, ease


def review(db, user: str, card_id: int, quality: int) -> None:
    c = db.execute("SELECT * FROM cards WHERE id=? AND user=?", (card_id, user)).fetchone()
    if c is None:
        return
    reps, gap, ease = sm2(c["reps"], c["gap"], c["ease"], quality)
    due = (date.today() + timedelta(days=gap)).isoformat()
    db.execute("UPDATE cards SET reps=?, gap=?, ease=?, due=? WHERE id=?", (reps, gap, ease, due, card_id))
    db.execute("INSERT INTO reviews VALUES(?,?,?,?)", (card_id, user, quality, date.today().isoformat()))
    db.commit()


def topic_stats(db, user: str) -> list[dict]:
    """Accuracy per topic over this user's reviews, weakest first."""
    rows = db.execute("""SELECT c.topic, AVG(r.quality >= 3) AS accuracy, COUNT(*) AS attempts
                         FROM reviews r JOIN cards c ON c.id = r.card_id
                         WHERE r.user=? GROUP BY c.topic ORDER BY accuracy""", (user,))
    return [dict(r) for r in rows]


def due_cards(db, user: str) -> list:
    """This user's due cards, weakest topics first. Unseen topics count as 0.5."""
    acc = {t["topic"]: t["accuracy"] for t in topic_stats(db, user)}
    cards = db.execute("SELECT * FROM cards WHERE user=? AND due <= ?", (user, date.today().isoformat())).fetchall()
    return sorted(cards, key=lambda c: acc.get(c["topic"], 0.5))
