"""Unattended daily runner: generate next pending episode (9:16 YouTube Short, <=3 min), render, upload to YouTube."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BIBLE_PATH = PROJECT_ROOT / "series_bible.json"
OUT_DIR = PROJECT_ROOT / "out"


def run_step(cmd: list[str]) -> None:
    print(f"+ {' '.join(cmd)}", flush=True)
    subprocess.run(cmd, cwd=str(PROJECT_ROOT), check=True)


def find_next_pending(bible: list[dict], requested_ep: int | None) -> dict | None:
    if requested_ep is not None:
        for ep in bible:
            if ep["episode"] == requested_ep:
                return ep
        raise ValueError(f"Episode {requested_ep} not found in series_bible.json")
    for ep in bible:
        if ep.get("status") == "pending":
            return ep
    return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Unattended episode generator, renderer, and YouTube uploader."
    )
    parser.add_argument("--episode", type=int, default=None, help="Override episode number")
    parser.add_argument(
        "--privacy",
        default=os.getenv("YOUTUBE_PRIVACY_STATUS", "public"),
        choices=["private", "unlisted", "public"],
        help="YouTube visibility (default: public or YOUTUBE_PRIVACY_STATUS)",
    )
    parser.add_argument(
        "--schedule-6am",
        action="store_true",
        help="Upload as private with publishAt set to next 06:00 AM Asia/Kolkata",
    )
    parser.add_argument(
        "--schedule-today-6am",
        action="store_true",
        help="Schedule for today's 06:00 AM IST if before 05:58 AM, else publish with --privacy",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate, render, and preview upload without posting or updating series_bible.json",
    )
    parser.add_argument(
        "--skip-render",
        action="store_true",
        help="Skip Remotion render (for testing script/upload orchestration)",
    )
    args = parser.parse_args()

    bible = json.loads(BIBLE_PATH.read_text(encoding="utf-8"))
    target = find_next_pending(bible, args.episode)
    if target is None:
        print("All 30 episodes are already processed. Nothing to do.")
        return

    ep_num = int(target["episode"])
    ep_file = OUT_DIR / f"ep_{ep_num:02d}.mp4"
    print(f"Processing Episode {ep_num}: {target['title']}", flush=True)

    run_step([sys.executable, "scripts/fetch_assets.py"])
    run_step([sys.executable, "scripts/generate_story.py", "--episode", str(ep_num)])

    if not args.skip_render:
        npx_bin = "npx.cmd" if os.name == "nt" else "npx"
        run_step(
            [
                npx_bin,
                "remotion",
                "render",
                "src/index.ts",
                "RpgShort",
                "out/final_short.mp4",
                "--concurrency=4",
            ]
        )
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(OUT_DIR / "final_short.mp4", ep_file)

    pub_cmd = [
        sys.executable,
        "scripts/publish.py",
        "--youtube",
        "--video",
        str(ep_file if ep_file.exists() else OUT_DIR / "final_short.mp4"),
        "--privacy",
        args.privacy,
    ]
    if args.schedule_today_6am:
        pub_cmd.append("--schedule-today-6am")
    elif args.schedule_6am:
        pub_cmd.append("--schedule-6am")
    if args.dry_run:
        pub_cmd.append("--dry-run")

    run_step(pub_cmd)

    if not args.dry_run:
        target["status"] = "uploaded"
        BIBLE_PATH.write_text(json.dumps(bible, indent=2), encoding="utf-8")
        print(f"Marked Episode {ep_num} as 'uploaded' in {BIBLE_PATH}.", flush=True)


if __name__ == "__main__":
    main()
