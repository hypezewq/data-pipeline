"""Loader: сохраняет данные в SQLite с историей."""
import sqlite3
from pathlib import Path
from pipeline.transformers.currency import EnrichedRate

DEFAULT_DB = Path("rates.db")


def save_rates(rates: list[EnrichedRate], db_path: Path = DEFAULT_DB) -> int:
    """Сохраняет курсы в БД. Возвращает количество сохранённых записей."""
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            base TEXT NOT NULL,
            target TEXT NOT NULL,
            rate REAL NOT NULL,
            inverse_rate REAL NOT NULL,
            currency_name TEXT,
            date TEXT NOT NULL,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    rows = [
        (r.base, r.target, r.rate_rounded, r.inverse_rate, r.currency_name, r.date)
        for r in rates
    ]
    conn.executemany(
        "INSERT INTO rates (base, target, rate, inverse_rate, currency_name, date) VALUES (?,?,?,?,?,?)",
        rows,
    )
    conn.commit()
    conn.close()
    return len(rows)


def load_history(base: str, target: str, limit: int = 30, db_path: Path = DEFAULT_DB) -> list[dict]:
    """Загружает историю курса для пары валют."""
    if not db_path.exists():
        return []
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """SELECT rate, date, saved_at FROM rates
           WHERE base=? AND target=?
           ORDER BY saved_at DESC LIMIT ?""",
        (base.upper(), target.upper(), limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
