"""Batch YouTube statistics fetcher and Power BI master CSV exporter."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from logger import DATA_DIR, DB_PATH, export_publish_log_csv, get_connection, log_published_video  # noqa: E402
from publish import get_youtube_service  # noqa: E402

PROJECT_ROOT = SCRIPTS_DIR.parent
MASTER_CSV_PATH = DATA_DIR / "analytics_master.csv"

_ISO_DUR_RE = re.compile(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")
_EP_RE = re.compile(r"\bep\.?\s*(\d+)\b", re.IGNORECASE)


def _parse_iso_duration(duration_str: str) -> float:
    m = _ISO_DUR_RE.match(duration_str or "")
    if not m:
        return 0.0
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2) or 0)
    seconds = int(m.group(3) or 0)
    return float(hours * 3600 + minutes * 60 + seconds)


def _parse_dt(ts: str) -> datetime:
    cleaned = ts.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def seed_from_channel(youtube, db_path: Path = DB_PATH) -> int:
    """Import existing uploads from the authenticated YouTube channel into videos table."""
    ch_resp = youtube.channels().list(part="contentDetails", mine=True).execute()
    items = ch_resp.get("items", [])
    if not items:
        return 0
    uploads_pl = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    video_ids: list[str] = []
    page_token: str | None = None
    while True:
        pl_resp = (
            youtube.playlistItems()
            .list(
                part="contentDetails",
                playlistId=uploads_pl,
                maxResults=50,
                pageToken=page_token,
            )
            .execute()
        )
        for item in pl_resp.get("items", []):
            vid = item.get("contentDetails", {}).get("videoId")
            if vid:
                video_ids.append(vid)
        page_token = pl_resp.get("nextPageToken")
        if not page_token:
            break

    seeded = 0
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i : i + 50]
        v_resp = (
            youtube.videos()
            .list(part="snippet,contentDetails", id=",".join(batch))
            .execute()
        )
        for item in v_resp.get("items", []):
            vid = item["id"]
            snippet = item.get("snippet", {})
            title = snippet.get("title", "Untitled")
            pub_ts = snippet.get("publishedAt") or datetime.now(timezone.utc).isoformat()
            dur_sec = _parse_iso_duration(
                item.get("contentDetails", {}).get("duration", "")
            )
            ep_match = _EP_RE.search(title)
            ep_num = int(ep_match.group(1)) if ep_match else None
            log_published_video(
                video_id=vid,
                title_text=title,
                video_duration_sec=dur_sec,
                episode_number=ep_num,
                publish_timestamp=pub_ts,
                prompt_style="paper-doll-deadpan",
                db_path=db_path,
            )
            seeded += 1
    return seeded


def export_analytics_master_csv(
    conn, csv_path: Path = MASTER_CSV_PATH
) -> Path:
    """Export joined videos + latest metrics_snapshots table for Power BI."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    rows = conn.execute(
        """
        SELECT
            v.video_id,
            v.episode_number,
            v.publish_timestamp,
            v.title_text,
            v.title_length,
            v.hook_category,
            v.video_duration_sec,
            v.prompt_style,
            m.fetched_at,
            m.hours_since_publish,
            m.views,
            m.likes,
            m.comments,
            m.engagement_rate
        FROM videos v
        LEFT JOIN metrics_snapshots m
            ON m.id = (
                SELECT m2.id
                FROM metrics_snapshots m2
                WHERE m2.video_id = v.video_id
                ORDER BY m2.fetched_at DESC, m2.id DESC
                LIMIT 1
            )
        ORDER BY v.publish_timestamp ASC
        """
    ).fetchall()

    headers = [
        "video_id",
        "episode_number",
        "publish_timestamp",
        "publish_hour",
        "title_text",
        "title_length",
        "hook_category",
        "video_duration_sec",
        "prompt_style",
        "fetched_at",
        "hours_since_publish",
        "views",
        "likes",
        "comments",
        "engagement_rate",
        "view_velocity",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for row in rows:
            pub_hour = _parse_dt(row["publish_timestamp"]).hour
            views = row["views"] if row["views"] is not None else 0
            hrs = row["hours_since_publish"] if row["hours_since_publish"] is not None else 0.0
            velocity = round(views / max(hrs, 0.1), 2) if row["fetched_at"] else 0.0
            writer.writerow(
                [
                    row["video_id"],
                    row["episode_number"],
                    row["publish_timestamp"],
                    pub_hour,
                    row["title_text"],
                    row["title_length"],
                    row["hook_category"],
                    row["video_duration_sec"],
                    row["prompt_style"],
                    row["fetched_at"],
                    row["hours_since_publish"],
                    row["views"],
                    row["likes"],
                    row["comments"],
                    row["engagement_rate"],
                    velocity,
                ]
            )
    return csv_path


def fetch_and_store_metrics(
    seed_channel: bool = False, db_path: Path = DB_PATH
) -> int:
    """Batch-fetch YouTube video statistics (50 IDs/call) and store snapshots."""
    youtube = get_youtube_service()
    if seed_channel:
        seeded = seed_from_channel(youtube, db_path=db_path)
        print(f"Seeded/updated {seeded} channel videos in {db_path}.")

    with get_connection(db_path) as conn:
        video_rows = conn.execute(
            "SELECT video_id, publish_timestamp FROM videos ORDER BY publish_timestamp ASC"
        ).fetchall()

        if not video_rows:
            print("No videos logged in data/publish_log.db yet.")
            export_analytics_master_csv(conn)
            return 0

        pub_map = {r["video_id"]: _parse_dt(r["publish_timestamp"]) for r in video_rows}
        all_ids = [r["video_id"] for r in video_rows]
        fetched_dt = datetime.now(timezone.utc)
        fetched_iso = fetched_dt.isoformat()

        inserted = 0
        for i in range(0, len(all_ids), 50):
            batch = all_ids[i : i + 50]
            resp = (
                youtube.videos()
                .list(part="statistics", id=",".join(batch))
                .execute()
            )
            for item in resp.get("items", []):
                vid = item["id"]
                stats = item.get("statistics", {})
                views = int(stats.get("viewCount", 0))
                likes = int(stats.get("likeCount", 0))
                comments = int(stats.get("commentCount", 0))
                hours_since = max(
                    0.0, (fetched_dt - pub_map[vid]).total_seconds() / 3600.0
                )
                engagement = (likes + comments) / max(views, 1)

                conn.execute(
                    """
                    INSERT INTO metrics_snapshots (
                        video_id, fetched_at, hours_since_publish,
                        views, likes, comments, engagement_rate
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        vid,
                        fetched_iso,
                        round(hours_since, 2),
                        views,
                        likes,
                        comments,
                        round(engagement, 6),
                    ),
                )
                inserted += 1

        conn.commit()
        export_publish_log_csv(conn)
        out_csv = export_analytics_master_csv(conn)
        print(f"Inserted {inserted} snapshots and exported {out_csv}.")
        return inserted


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    parser = argparse.ArgumentParser(
        description="Batch-fetch YouTube video statistics and export analytics_master.csv."
    )
    parser.add_argument(
        "--seed-channel",
        action="store_true",
        help="Also import existing uploads from your YouTube channel into videos table",
    )
    args = parser.parse_args()
    fetch_and_store_metrics(seed_channel=args.seed_channel)


if __name__ == "__main__":
    main()
