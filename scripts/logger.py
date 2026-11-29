"""SQLite & CSV publish logger for RPG Shorts Factory."""

from __future__ import annotations

import csv
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "publish_log.db"
PUBLISH_CSV_PATH = DATA_DIR / "publish_log.csv"

_CURIOSITY_RE = re.compile(
    r"\b(secret|accidentally|what happens|never|nobody|except|until|why|how|truth|twist|actually|hidden|left for dead)\b|\.\.\.|\?",
    re.IGNORECASE,
)
_ACTION_POWER_RE = re.compile(
    r"\b(level\s*\d+|lv\.?\s*\d+|cp\s*\d+|s-?rank|boss|dragon|wyvern|solo(?:ed)?|slay|defeat|wipe(?:d)?|kill|sovereign|necromancer|tamed)\b",
    re.IGNORECASE,
)
_EPISODE_RE = re.compile(r"\b(ep\.?\s*\d+|episode\s*\d+|part\s*\d+)\b", re.IGNORECASE)


def classify_hook_category(title_text: str) -> str:
    """Classify a video title into an A/B hook category using deterministic regex rules."""
    text = (title_text or "").strip()
    if re.match(r"^\s*(ep\.?|episode|part)\s*\d+\b", text, re.IGNORECASE):
        return "Episode Number"
    if _CURIOSITY_RE.search(text):
        return "Curiosity Gap"
    if _ACTION_POWER_RE.search(text):
        return "Action/Power"
    if _EPISODE_RE.search(text):
        return "Episode Number"
    return "Other"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Open SQLite connection and ensure schema tables exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create videos and metrics_snapshots tables if they do not exist."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS videos (
            video_id TEXT PRIMARY KEY,
            episode_number INTEGER,
            publish_timestamp TEXT NOT NULL,
            title_text TEXT NOT NULL,
            title_length INTEGER NOT NULL,
            hook_category TEXT NOT NULL,
            video_duration_sec REAL NOT NULL,
            prompt_style TEXT
        );

        CREATE TABLE IF NOT EXISTS metrics_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id TEXT NOT NULL,
            fetched_at TEXT NOT NULL,
            hours_since_publish REAL NOT NULL,
            views INTEGER NOT NULL,
            likes INTEGER NOT NULL,
            comments INTEGER NOT NULL,
            engagement_rate REAL NOT NULL,
            FOREIGN KEY (video_id) REFERENCES videos(video_id)
        );
        """
    )
    conn.commit()


def export_publish_log_csv(
    conn: sqlite3.Connection, csv_path: Path = PUBLISH_CSV_PATH
) -> Path:
    """Export all rows from the videos table to data/publish_log.csv."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    rows = conn.execute(
        """
        SELECT video_id, episode_number, publish_timestamp, title_text,
               title_length, hook_category, video_duration_sec, prompt_style
        FROM videos
        ORDER BY publish_timestamp ASC
        """
    ).fetchall()

    headers = [
        "video_id",
        "episode_number",
        "publish_timestamp",
        "title_text",
        "title_length",
        "hook_category",
        "video_duration_sec",
        "prompt_style",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for row in rows:
            writer.writerow([row[h] for h in headers])
    return csv_path


def log_published_video(
    video_id: str,
    title_text: str,
    video_duration_sec: float,
    episode_number: int | None = None,
    publish_timestamp: str | None = None,
    prompt_style: str = "paper-doll-deadpan",
    db_path: Path = DB_PATH,
    csv_path: Path = PUBLISH_CSV_PATH,
) -> Path:
    """Insert or update a published video record and export data/publish_log.csv."""
    ts = publish_timestamp or datetime.now(timezone.utc).isoformat()
    hook_category = classify_hook_category(title_text)
    clean_title = title_text.strip()

    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO videos (
                video_id, episode_number, publish_timestamp, title_text,
                title_length, hook_category, video_duration_sec, prompt_style
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(video_id) DO UPDATE SET
                episode_number = COALESCE(excluded.episode_number, videos.episode_number),
                publish_timestamp = excluded.publish_timestamp,
                title_text = excluded.title_text,
                title_length = excluded.title_length,
                hook_category = excluded.hook_category,
                video_duration_sec = excluded.video_duration_sec,
                prompt_style = excluded.prompt_style
            """,
            (
                video_id,
                episode_number,
                ts,
                clean_title,
                len(clean_title),
                hook_category,
                round(float(video_duration_sec), 2),
                prompt_style,
            ),
        )
        conn.commit()
        return export_publish_log_csv(conn, csv_path)
