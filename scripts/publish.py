"""Upload rendered episodes to YouTube (with optional 6 AM scheduling) and Instagram Reels."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from logger import log_published_video  # noqa: E402

import requests
from dotenv import load_dotenv
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STORY_PATH = PROJECT_ROOT / "src" / "story.json"
DEFAULT_VIDEO_PATH = PROJECT_ROOT / "out" / "final_short.mp4"

YOUTUBE_SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
GRAPH_API_VERSION = "v21.0"


def load_story() -> dict:
    if not STORY_PATH.exists():
        raise FileNotFoundError(f"Missing story file: {STORY_PATH}")
    return json.loads(STORY_PATH.read_text(encoding="utf-8"))


def compute_next_6am_iso(
    tz_name: str = "Asia/Kolkata", only_if_before_6am: bool = False
) -> str | None:
    """Return ISO-8601 timestamp for 06:00 AM in the target timezone."""
    try:
        tz = ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        tz = timezone(timedelta(hours=5, minutes=30))
    now = datetime.now(tz)
    target = now.replace(hour=6, minute=0, second=0, microsecond=0)
    if target <= now + timedelta(minutes=2):
        if only_if_before_6am:
            return None
        target += timedelta(days=1)
    return target.isoformat()


def get_youtube_service():
    """Authorize via env JSON (CI) or local client_secrets.json/youtube_token.json."""
    token_env = os.getenv("YOUTUBE_TOKEN_JSON")
    secrets_env = os.getenv("YOUTUBE_CLIENT_SECRETS_JSON")

    client_secrets = Path(
        os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", str(PROJECT_ROOT / "client_secrets.json"))
    )
    token_file = Path(
        os.getenv("YOUTUBE_TOKEN_FILE", str(PROJECT_ROOT / "youtube_token.json"))
    )

    creds: Credentials | None = None
    if token_env:
        creds = Credentials.from_authorized_user_info(json.loads(token_env), YOUTUBE_SCOPES)
    elif token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), YOUTUBE_SCOPES)

    if not creds or not creds.valid:
        refreshed = False
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                refreshed = True
            except RefreshError:
                if token_env:
                    raise
        if not refreshed:
            if secrets_env:
                flow = InstalledAppFlow.from_client_config(
                    json.loads(secrets_env), YOUTUBE_SCOPES
                )
                creds = flow.run_local_server(port=0)
            elif client_secrets.exists():
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(client_secrets), YOUTUBE_SCOPES
                )
                creds = flow.run_local_server(port=0)
            else:
                raise FileNotFoundError(
                    "YouTube OAuth credentials missing. Provide client_secrets.json or YOUTUBE_CLIENT_SECRETS_JSON."
                )
        if not token_env:
            token_file.write_text(creds.to_json(), encoding="utf-8")

    return build("youtube", "v3", credentials=creds)


def verify_youtube_connection() -> None:
    """Authenticate and print the connected YouTube channel details."""
    youtube = get_youtube_service()
    resp = youtube.channels().list(part="snippet,statistics", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        print("Authenticated with Google, but no YouTube channel was found for this account.")
        return
    ch = items[0]
    title = ch["snippet"]["title"]
    subs = ch.get("statistics", {}).get("subscriberCount", "hidden")
    print(f"Connected YouTube channel: {title} (ID: {ch['id']}, Subscribers: {subs})")


def upload_to_youtube(
    video_path: Path,
    story: dict,
    privacy_status: str,
    dry_run: bool,
    publish_at: str | None = None,
) -> str | None:
    yt_meta = story.get("youtube", {})
    is_vertical = int(story.get("height", 1920)) >= int(story.get("width", 1080))
    fps = max(1, int(story.get("fps", 30)))
    total_sec = sum(int(s.get("durationInFrames", 0)) for s in story.get("scenes", [])) / fps
    if total_sec > 180.0:
        raise ValueError(
            f"Video duration {total_sec:.1f}s exceeds the 180s (3 minute) YouTube Shorts maximum."
        )

    title = yt_meta.get("title") or story.get("title", "RPG Short")
    description = yt_meta.get("description") or "Generated with rpg-shorts-factory"
    if is_vertical and "#Shorts" not in title and "#Shorts" not in description:
        description = f"{description}\n\n#Shorts"
    tags = list(yt_meta.get("tags", ["litrpg", "rpg", "animation"]))
    if is_vertical and "shorts" not in [t.lower() for t in tags]:
        tags.append("shorts")

    effective_privacy = "private" if publish_at else privacy_status

    if dry_run:
        print("[DRY RUN] YouTube Upload:")
        print(f"  File:        {video_path}")
        print(f"  Title:       {title}")
        print(f"  Privacy:     {effective_privacy}")
        if publish_at:
            print(f"  Publish At:  {publish_at}")
        print(f"  Tags:        {', '.join(tags)}")
        return None

    youtube = get_youtube_service()
    status_obj: dict[str, object] = {
        "privacyStatus": effective_privacy,
        "selfDeclaredMadeForKids": False,
    }
    if publish_at:
        status_obj["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": "20",  # Gaming
        },
        "status": status_obj,
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=4 * 1024 * 1024,
        resumable=True,
    )
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"YouTube upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    url = (
        f"https://youtube.com/shorts/{video_id}"
        if is_vertical
        else f"https://youtu.be/{video_id}"
    )
    print(f"YouTube video published: {url}")

    ep_num = story.get("episode")
    if ep_num is None:
        m = re.search(r"(\d+)", video_path.stem) or re.search(r"\bep\.?\s*(\d+)\b", title, re.IGNORECASE)
        ep_num = int(m.group(1)) if m else None

    log_csv = log_published_video(
        video_id=video_id,
        title_text=title[:100],
        video_duration_sec=total_sec,
        episode_number=int(ep_num) if ep_num is not None else None,
        publish_timestamp=publish_at or datetime.now(timezone.utc).isoformat(),
        prompt_style=str(story.get("prompt_style") or "paper-doll-deadpan"),
    )
    print(f"Logged upload to SQLite and exported {log_csv}")
    return video_id


def upload_to_instagram(
    video_path: Path,
    story: dict,
    video_url: str | None,
    dry_run: bool,
) -> str | None:
    caption = story.get("instagram", {}).get("caption") or story.get("title", "RPG Episode")

    if dry_run:
        print("[DRY RUN] Instagram Reels Upload:")
        print(f"  File:        {video_path}")
        print(f"  Video URL:   {video_url or '(resumable rupload)'}")
        print(f"  Caption:     {caption}")
        return None

    ig_user_id = os.getenv("IG_USER_ID")
    access_token = os.getenv("IG_ACCESS_TOKEN")
    if not ig_user_id or not access_token:
        raise RuntimeError(
            "IG_USER_ID and IG_ACCESS_TOKEN must be set in .env for Instagram publishing."
        )

    base_url = f"https://graph.facebook.com/{GRAPH_API_VERSION}"
    container_payload: dict[str, str] = {
        "media_type": "REELS",
        "caption": caption,
        "share_to_feed": "true",
        "access_token": access_token,
    }

    if video_url:
        container_payload["video_url"] = video_url
    else:
        container_payload["upload_type"] = "resumable"

    create_resp = requests.post(
        f"{base_url}/{ig_user_id}/media",
        data=container_payload,
        timeout=60,
    )
    create_resp.raise_for_status()
    create_data = create_resp.json()
    container_id = create_data["id"]

    if not video_url:
        upload_uri = create_data.get(
            "uri", f"https://rupload.facebook.com/ig-api-upload/{GRAPH_API_VERSION}/{container_id}"
        )
        file_bytes = video_path.read_bytes()
        upload_resp = requests.post(
            upload_uri,
            headers={
                "Authorization": f"OAuth {access_token}",
                "offset": "0",
                "file_size": str(len(file_bytes)),
                "Content-Type": "application/octet-stream",
            },
            data=file_bytes,
            timeout=180,
        )
        upload_resp.raise_for_status()

    for _ in range(30):
        status_resp = requests.get(
            f"{base_url}/{container_id}",
            params={"fields": "status_code,status", "access_token": access_token},
            timeout=30,
        )
        status_resp.raise_for_status()
        status_data = status_resp.json()
        code = status_data.get("status_code")
        if code == "FINISHED":
            break
        if code in {"ERROR", "EXPIRED"}:
            raise RuntimeError(f"Instagram processing failed: {status_data}")
        time.sleep(5)
    else:
        raise TimeoutError("Timed out waiting for Instagram Reel processing.")

    publish_resp = requests.post(
        f"{base_url}/{ig_user_id}/media_publish",
        data={"creation_id": container_id, "access_token": access_token},
        timeout=60,
    )
    publish_resp.raise_for_status()
    media_id = publish_resp.json()["id"]
    print(f"Instagram Reel published! Media ID: {media_id}")
    return media_id


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Publish rendered MP4s to YouTube and Instagram Reels."
    )
    parser.add_argument(
        "--auth-youtube",
        action="store_true",
        help="Authorize YouTube OAuth2, save youtube_token.json, and print channel info",
    )
    parser.add_argument("--youtube", action="store_true", help="Upload to YouTube")
    parser.add_argument("--instagram", action="store_true", help="Upload to Instagram Reels")
    parser.add_argument("--all", action="store_true", help="Upload to both platforms")
    parser.add_argument(
        "--video",
        type=Path,
        default=DEFAULT_VIDEO_PATH,
        help="Path to rendered MP4 (default: out/final_short.mp4)",
    )
    parser.add_argument(
        "--privacy",
        default=os.getenv("YOUTUBE_PRIVACY_STATUS", "private"),
        choices=["private", "unlisted", "public"],
        help="YouTube privacy status (default: private)",
    )
    parser.add_argument(
        "--schedule-6am",
        action="store_true",
        help="Schedule video via YouTube publishAt for next 06:00 AM (YOUTUBE_TIMEZONE)",
    )
    parser.add_argument(
        "--schedule-today-6am",
        action="store_true",
        help="Schedule for today's 06:00 AM if before 05:58 AM, else publish immediately with --privacy",
    )
    parser.add_argument(
        "--publish-at",
        default=None,
        help="Explicit ISO-8601 publishAt timestamp (forces privacyStatus=private until publish)",
    )
    parser.add_argument(
        "--video-url",
        default=None,
        help="Optional public HTTPS URL of the MP4 for Instagram Graph API",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview upload payloads without calling external APIs",
    )
    args = parser.parse_args()

    if args.auth_youtube:
        verify_youtube_connection()
        return

    if not (args.youtube or args.instagram or args.all):
        parser.error("Specify --auth-youtube, --youtube, --instagram, or --all")

    if not args.video.exists():
        raise FileNotFoundError(
            f"Rendered video not found at {args.video}. Run `npm run render` first."
        )

    publish_at = args.publish_at
    tz_name = os.getenv("YOUTUBE_TIMEZONE", "Asia/Kolkata")
    if not publish_at and args.schedule_today_6am:
        publish_at = compute_next_6am_iso(tz_name, only_if_before_6am=True)
    elif not publish_at and args.schedule_6am:
        publish_at = compute_next_6am_iso(tz_name)

    story = load_story()

    if args.youtube or args.all:
        upload_to_youtube(args.video, story, args.privacy, args.dry_run, publish_at=publish_at)

    if args.instagram or args.all:
        upload_to_instagram(args.video, story, args.video_url, args.dry_run)


if __name__ == "__main__":
    main()
