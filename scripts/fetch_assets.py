"""Prepare 2D paper-doll SVG story elements in public/assets/ matching series_bible.json."""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "public" / "assets"
BIBLE_PATH = PROJECT_ROOT / "series_bible.json"
OUTLINE = "#18120E"

STORY_SVGS: dict[str, str] = {
    "frost_wyvern.svg": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 360">
  <ellipse cx="190" cy="336" rx="115" ry="16" fill="#000" opacity="0.34"/>
  <path d="M 155 156 L 34 52 L 64 162 L 136 196 Z" fill="#60A5FA" stroke="{OUTLINE}" stroke-width="4"/>
  <path d="M 225 156 L 346 52 L 316 162 L 244 196 Z" fill="#60A5FA" stroke="{OUTLINE}" stroke-width="4"/>
  <ellipse cx="190" cy="236" rx="68" ry="82" fill="#60A5FA" stroke="{OUTLINE}" stroke-width="4"/>
  <polygon points="146,84 114,28 166,70" fill="#E2E8F0" stroke="{OUTLINE}" stroke-width="4"/>
  <polygon points="234,84 266,28 214,70" fill="#E2E8F0" stroke="{OUTLINE}" stroke-width="4"/>
  <rect x="130" y="72" width="120" height="92" rx="32" fill="#60A5FA" stroke="{OUTLINE}" stroke-width="4"/>
  <circle cx="164" cy="114" r="10" fill="#C084FC" stroke="{OUTLINE}" stroke-width="3"/>
  <circle cx="216" cy="114" r="10" fill="#C084FC" stroke="{OUTLINE}" stroke-width="3"/>
</svg>""",
    "shadow_wolf.svg": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240">
  <ellipse cx="160" cy="212" rx="95" ry="12" fill="#000" opacity="0.3"/>
  <ellipse cx="166" cy="148" rx="76" ry="42" fill="#64748B" stroke="{OUTLINE}" stroke-width="4"/>
  <polygon points="84,126 70,74 106,120" fill="#CBD5E1" stroke="{OUTLINE}" stroke-width="4"/>
  <polygon points="48,144 98,120 118,162 56,166" fill="#475569" stroke="{OUTLINE}" stroke-width="4"/>
  <circle cx="88" cy="140" r="6" fill="#EF4444" stroke="{OUTLINE}" stroke-width="2.5"/>
</svg>""",
    "skeleton_knight.svg": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 280 340">
  <ellipse cx="140" cy="320" rx="64" ry="12" fill="#000" opacity="0.3"/>
  <rect x="112" y="160" width="56" height="86" rx="14" fill="#94A3B8" stroke="{OUTLINE}" stroke-width="4"/>
  <circle cx="140" cy="110" r="40" fill="#F8FAFC" stroke="{OUTLINE}" stroke-width="4"/>
  <circle cx="126" cy="108" r="8" fill="{OUTLINE}"/>
  <circle cx="154" cy="108" r="8" fill="{OUTLINE}"/>
  <circle cx="126" cy="108" r="3.5" fill="#C084FC"/>
  <circle cx="154" cy="108" r="3.5" fill="#C084FC"/>
</svg>""",
    "bone_colossus.svg": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 380">
  <ellipse cx="190" cy="352" rx="130" ry="18" fill="#000" opacity="0.32"/>
  <path d="M 86 286 C 86 120 132 76 190 76 C 248 76 294 120 294 286 Z" fill="#C07D2D" stroke="{OUTLINE}" stroke-width="5"/>
  <circle cx="154" cy="180" r="15" fill="#FEF08A" stroke="{OUTLINE}" stroke-width="4"/>
  <circle cx="226" cy="180" r="15" fill="#FEF08A" stroke="{OUTLINE}" stroke-width="4"/>
</svg>""",
    "dragon_core.svg": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
  <polygon points="60,10 106,60 60,110 14,60" fill="#A855F7" stroke="{OUTLINE}" stroke-width="5"/>
  <polygon points="60,28 86,60 60,92 34,60" fill="#E9D5FF"/>
</svg>""",
    "appraisal_crystal.svg": f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 180">
  <polygon points="70,12 114,72 94,148 46,148 26,72" fill="#38BDF8" stroke="{OUTLINE}" stroke-width="5"/>
  <rect x="36" y="148" width="68" height="20" rx="6" fill="#78350F" stroke="{OUTLINE}" stroke-width="4"/>
</svg>""",
}


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in STORY_SVGS.items():
        (ASSETS_DIR / name).write_text(content, encoding="utf-8")

    bible = json.loads(BIBLE_PATH.read_text(encoding="utf-8")) if BIBLE_PATH.exists() else []
    elements = sorted({el for ep in bible for el in ep.get("visual_elements", [])})
    print(f"Prepared {len(STORY_SVGS)} story SVG elements in {ASSETS_DIR}.")
    print(f"Tracked {len(elements)} unique story visual elements across {len(bible)} episodes.")


if __name__ == "__main__":
    main()
