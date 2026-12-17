"""Generate 9:16 YouTube Shorts (<=3 min) paper-doll LitRPG story.json via Gemini, AndrewNeural Edge-TTS, and procedural WAV audio."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import random
import struct
import time
import wave
from pathlib import Path
from typing import Literal

import edge_tts
import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mutagen.mp3 import MP3
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = PROJECT_ROOT / "public"
AUDIO_DIR = PUBLIC_DIR / "audio"
ASSETS_DIR = PUBLIC_DIR / "assets"
STORY_PATH = PROJECT_ROOT / "src" / "story.json"
BIBLE_PATH = PROJECT_ROOT / "series_bible.json"

FPS = 30
WIDTH = 1080
HEIGHT = 1920
MAX_DURATION_SEC = 178.0
MAX_FRAMES = int(MAX_DURATION_SEC * FPS)
DEFAULT_VOICE = "en-US-AndrewNeural"
DEFAULT_RATE = "+5%"
DEFAULT_ELEVENLABS_VOICE_ID = "pNInz6obpgDQGcFmaJgB"
DEFAULT_ELEVENLABS_MODEL_ID = "eleven_multilingual_v2"
DEFAULT_ELEVENLABS_SPEED = 1.08
DEFAULT_TTS_PROVIDER = "auto"
DEFAULT_BG_VOLUME = 0.12

BackgroundTheme = Literal[
    "canyon",
    "dungeon",
    "graveyard",
    "arena",
    "capital",
    "blackout",
    "tavern_hall",
    "town_street",
    "cavern_glow",
]
ExpressionPose = Literal[
    "neutral",
    "smug",
    "angry",
    "scared",
    "sick",
    "knocked_out",
    "surprised",
    "asleep",
    "cocky",
    "worried",
]
StickProp = Literal[
    "healer_staff",
    "necromancer_hood",
    "headband",
    "crown",
    "sword",
    "dagger",
    "glowing_purple_eye",
    "glowing_aura",
]
MonsterKind = Literal[
    "wyvern", "wolf", "skeleton", "colossus", "demon_king", "archon"
]
LootItemKind = Literal[
    "ring", "core", "sword", "key", "crown", "broom", "tome", "scroll", "shards", "mystery"
]
BeatAction = Literal[
    "idle_bob", "walk_waddle", "lunge", "knockback", "camera_zoom", "stat_popup"
]
BeatSfx = Literal[
    "whoosh", "hit", "ding", "levelup", "bell", "roar", "pop", "sparkle", "shock"
]
BadgeTone = Literal["danger", "success", "gold", "mana", "neutral"]
ShotKind = Literal["wide", "closeup", "item_focus", "spotlight"]
CompanionKind = Literal["wyvern_baby", "soul_cat"]


class CrowdMemberSchema(BaseModel):
    tunicColor: str = "#64748B"
    pose: ExpressionPose = "neutral"
    props: list[StickProp] = Field(default_factory=list)
    label: str | None = None


class BossHudSchema(BaseModel):
    name: str
    hpPercent: int = 100


class StatCompareSchema(BaseModel):
    leftTitle: str
    leftValue: str
    rightTitle: str
    rightValue: str
    leftTone: BadgeTone = "danger"
    rightTone: BadgeTone = "gold"


class VisualBeatSchema(BaseModel):
    action: BeatAction = "idle_bob"
    sfx: BeatSfx | None = None
    callout: str | None = None
    calloutTone: BadgeTone = "gold"
    calloutStyle: Literal["impact", "pill"] = "impact"
    locationTag: str | None = None
    topLeftTag: str | None = None
    levelTag: str | None = None
    sideNote: str | None = None
    speechBubble: str | None = None
    statCompare: StatCompareSchema | None = None
    heroPose: ExpressionPose = "neutral"
    endHeroPose: ExpressionPose | None = None
    heroProps: list[StickProp] = Field(default_factory=list)
    backpackCount: int = 0
    lootBeam: bool = False
    lootItem: LootItemKind = "ring"
    popItem: LootItemKind | None = None
    popMystery: bool = False
    shot: ShotKind = "wide"
    companion: CompanionKind | None = None
    enemyKind: MonsterKind | None = None
    enemyPose: ExpressionPose = "angry"
    crowd: list[CrowdMemberSchema] = Field(default_factory=list)
    endCrowdPose: ExpressionPose | None = None
    bossHud: BossHudSchema | None = None
    blackoutEyesColor: Literal["gold", "purple"] = "purple"


class ScenePlanSchema(BaseModel):
    id: str
    theme: BackgroundTheme = "canyon"
    tunicColor: str = "#786A54"
    narration: str = Field(
        ...,
        description="Calm, deadpan first-person narration sentence (8-22 words).",
    )
    beats: list[VisualBeatSchema] = Field(default_factory=list)


class YouTubeMetaSchema(BaseModel):
    title: str
    description: str
    tags: list[str]


class InstagramMetaSchema(BaseModel):
    caption: str


class StoryPlanSchema(BaseModel):
    title: str
    youtube: YouTubeMetaSchema
    instagram: InstagramMetaSchema
    scenes: list[ScenePlanSchema]


def _write_wav(path: Path, samples: list[float], sample_rate: int = 44100) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = bytearray()
    for s in samples:
        clamped = max(-0.98, min(0.98, s))
        pcm.extend(struct.pack("<h", int(clamped * 32767)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(pcm))


def ensure_sfx_pack(audio_dir: Path, force: bool = False) -> dict[str, str]:
    """Generate procedural WAV micro-SFX and dark synthwave groove loop."""
    sr = 44100
    audio_dir.mkdir(parents=True, exist_ok=True)

    # 1. whoosh.wav (~0.32s soft air sweep)
    whoosh_path = audio_dir / "whoosh.wav"
    if force or not whoosh_path.exists():
        rng = random.Random(42)
        n = int(sr * 0.32)
        prev = 0.0
        samples: list[float] = []
        for i in range(n):
            t = i / sr
            p = i / n
            env = math.sin(math.pi * p) ** 1.4
            alpha = 0.08 + 0.35 * math.sin(math.pi * p)
            prev = prev + alpha * (rng.uniform(-1.0, 1.0) - prev)
            sweep = 0.22 * math.sin(2 * math.pi * (440 - 300 * p) * t)
            samples.append((0.65 * prev + sweep) * env * 0.72)
        _write_wav(whoosh_path, samples, sr)

    # 2. hit.wav (~0.24s punchy sub thud + impact crack)
    hit_path = audio_dir / "hit.wav"
    if force or not hit_path.exists():
        rng = random.Random(99)
        n = int(sr * 0.24)
        samples = []
        phase = 0.0
        for i in range(n):
            t = i / sr
            freq = 44.0 + 145.0 * math.exp(-36.0 * t)
            phase += 2 * math.pi * freq / sr
            body = math.sin(phase) * math.exp(-14.0 * t)
            snap = rng.uniform(-1.0, 1.0) * math.exp(-55.0 * t) * 0.55
            samples.append((body * 0.85 + snap) * 0.85)
        _write_wav(hit_path, samples, sr)

    # 3. ding.wav (~0.45s crisp crystalline loot/stat chime)
    ding_path = audio_dir / "ding.wav"
    if force or not ding_path.exists():
        n = int(sr * 0.45)
        samples = []
        for i in range(n):
            t = i / sr
            env = min(1.0, t / 0.004) * math.exp(-8.5 * t)
            tone = (
                0.6 * math.sin(2 * math.pi * 1046.5 * t)
                + 0.32 * math.sin(2 * math.pi * 1567.98 * t)
                + 0.14 * math.sin(2 * math.pi * 2093.0 * t)
            )
            samples.append(tone * env * 0.72)
        _write_wav(ding_path, samples, sr)

    # 4. levelup.wav (~0.62s 3-note ascending RPG level chime)
    levelup_path = audio_dir / "levelup.wav"
    if force or not levelup_path.exists():
        notes = [(0.0, 523.25), (0.11, 659.25), (0.22, 1046.5)]
        n = int(sr * 0.62)
        samples = [0.0] * n
        for start_s, freq in notes:
            start_i = int(start_s * sr)
            for i in range(start_i, n):
                dt = (i - start_i) / sr
                env = min(1.0, dt / 0.006) * math.exp(-7.0 * dt)
                samples[i] += (
                    0.45 * math.sin(2 * math.pi * freq * dt)
                    + 0.2 * math.sin(2 * math.pi * freq * 2 * dt)
                ) * env
        _write_wav(levelup_path, samples, sr)

    # 5. bell.wav (~1.4s deep bronze warning bell)
    bell_path = audio_dir / "bell.wav"
    if force or not bell_path.exists():
        n = int(sr * 1.4)
        samples = []
        for i in range(n):
            t = i / sr
            env = min(1.0, t / 0.008) * math.exp(-2.4 * t)
            bell = (
                0.55 * math.sin(2 * math.pi * 196.0 * t)
                + 0.30 * math.sin(2 * math.pi * 392.0 * t)
                + 0.18 * math.sin(2 * math.pi * 528.0 * t)
            )
            samples.append(bell * env * 0.75)
        _write_wav(bell_path, samples, sr)

    # 6. roar.wav (~0.75s low wyvern/boss rumble)
    roar_path = audio_dir / "roar.wav"
    if force or not roar_path.exists():
        rng = random.Random(77)
        n = int(sr * 0.75)
        prev = 0.0
        samples = []
        for i in range(n):
            t = i / sr
            env = min(1.0, t / 0.06) * math.exp(-2.8 * max(0.0, t - 0.12))
            prev = prev + 0.05 * (rng.uniform(-1.0, 1.0) - prev)
            growl = math.sin(2 * math.pi * (72 - 18 * t) * t + 1.8 * math.sin(2 * math.pi * 24 * t))
            samples.append((0.55 * growl + 0.55 * prev) * env * 0.7)
        _write_wav(roar_path, samples, sr)

    # 7. pop.wav (~0.09s crisp bubble/item spawn pop)
    pop_path = audio_dir / "pop.wav"
    if force or not pop_path.exists():
        n = int(sr * 0.09)
        samples = []
        phase = 0.0
        for i in range(n):
            t = i / sr
            p = i / n
            freq = 320.0 + 480.0 * (p ** 0.7)
            phase += 2 * math.pi * freq / sr
            env = min(1.0, t / 0.003) * math.exp(-26.0 * t)
            samples.append(math.sin(phase) * env * 0.85)
        _write_wav(pop_path, samples, sr)

    # 8. sparkle.wav (~0.38s magic shimmer arpeggio)
    sparkle_path = audio_dir / "sparkle.wav"
    if force or not sparkle_path.exists():
        notes = [(0.0, 1046.5), (0.06, 1318.51), (0.12, 1567.98), (0.18, 2093.0)]
        n = int(sr * 0.38)
        samples = [0.0] * n
        for start_s, freq in notes:
            start_i = int(start_s * sr)
            for i in range(start_i, n):
                dt = (i - start_i) / sr
                env = min(1.0, dt / 0.004) * math.exp(-11.0 * dt)
                samples[i] += 0.35 * math.sin(2 * math.pi * freq * dt) * env
        _write_wav(sparkle_path, samples, sr)

    # 9. shock.wav (~0.28s sudden dramatic sub-drop)
    shock_path = audio_dir / "shock.wav"
    if force or not shock_path.exists():
        rng = random.Random(108)
        n = int(sr * 0.28)
        samples = []
        phase = 0.0
        for i in range(n):
            t = i / sr
            freq = 38.0 + 135.0 * math.exp(-12.0 * t)
            phase += 2 * math.pi * freq / sr
            env = min(1.0, t / 0.004) * math.exp(-9.0 * t)
            snap = rng.uniform(-1.0, 1.0) * math.exp(-42.0 * t) * 0.35
            samples.append((0.78 * math.sin(phase) + snap) * env * 0.85)
        _write_wav(shock_path, samples, sr)

    # 10. bg_synth.wav (~16s dark synthwave RPG pulse loop matching reference vibe)
    bg_path = audio_dir / "bg_synth.wav"
    if force or not bg_path.exists():
        bpm = 96.0
        beat_sec = 60.0 / bpm
        bars = 4
        dur = bars * 4 * beat_sec  # 10.0s exact 4-bar loop
        n = int(sr * dur)
        fade = int(0.04 * sr)
        rng = random.Random(123)
        bass_notes = [55.0, 55.0, 65.41, 49.0]  # A1, A1, C2, G1
        pad_roots = [220.0, 220.0, 261.63, 196.0]
        samples = []
        for i in range(n):
            t = i / sr
            bar_idx = int(t / (4 * beat_sec)) % bars
            beat_in_bar = (t % (4 * beat_sec)) / beat_sec
            sub_beat = t % beat_sec
            eighth = t % (beat_sec * 0.5)

            # Soft punchy kick on beats 0 and 2, subtle ghost on 2.5
            kick = 0.0
            if int(beat_in_bar) in (0, 2):
                k_t = sub_beat
                k_freq = 44.0 + 90.0 * math.exp(-32.0 * k_t)
                kick = 0.48 * math.sin(2 * math.pi * k_freq * k_t) * math.exp(-13.0 * k_t)

            # Crisp soft snare/hat on 1 & 3 + steady 8th pulse
            snare = 0.0
            if int(beat_in_bar) in (1, 3) and sub_beat < 0.14:
                snare = rng.uniform(-1.0, 1.0) * math.exp(-32.0 * sub_beat) * 0.16
            hat = rng.uniform(-1.0, 1.0) * math.exp(-75.0 * eighth) * 0.05

            # Deep moody synthwave bassline + minor pad
            b_freq = bass_notes[bar_idx]
            bass_env = 0.65 + 0.35 * math.exp(-6.0 * eighth)
            bass = 0.28 * math.sin(2 * math.pi * b_freq * t) * bass_env

            p_freq = pad_roots[bar_idx]
            pad = (
                0.10 * math.sin(2 * math.pi * p_freq * t)
                + 0.07 * math.sin(2 * math.pi * (p_freq * 1.1892) * t)  # minor third
                + 0.06 * math.sin(2 * math.pi * (p_freq * 1.4983) * t)  # fifth
            )

            val = (kick + snare + hat + bass + pad) * 0.65
            if i < fade:
                val *= i / fade
            elif i > n - fade:
                val *= (n - i) / fade
            samples.append(val)
        _write_wav(bg_path, samples, sr)

    return {
        "whoosh": "audio/whoosh.wav",
        "hit": "audio/hit.wav",
        "ding": "audio/ding.wav",
        "levelup": "audio/levelup.wav",
        "bell": "audio/bell.wav",
        "roar": "audio/roar.wav",
        "pop": "audio/pop.wav",
        "sparkle": "audio/sparkle.wav",
        "shock": "audio/shock.wav",
        "bg": "audio/bg_synth.wav",
    }


def load_episode_from_bible(episode_num: int) -> dict:
    if not BIBLE_PATH.exists():
        raise FileNotFoundError(f"Missing {BIBLE_PATH}")
    bible = json.loads(BIBLE_PATH.read_text(encoding="utf-8"))
    for ep in bible:
        if ep["episode"] == episode_num:
            return ep
    raise ValueError(f"Episode {episode_num} not found in {BIBLE_PATH}")


def generate_plan_with_gemini(
    topic: str, model_name: str, episode_data: dict | None = None
) -> StoryPlanSchema:
    """Call Gemini with structured JSON output for <=3 min 9:16 YouTube Shorts paper-doll LitRPG."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to .env or pass --offline / --sync-story."
        )

    client = genai.Client(api_key=api_key)
    if episode_data:
        target_sec = min(46, max(40, int(episode_data.get("target_duration_sec", 44))))
        prompt = f"""
Write Episode {episode_data['episode']} ("{episode_data['title']}") for the 9:16 vertical YouTube Shorts & Instagram Reels LitRPG series "The Graveyard Healer".
CRITICAL LENGTH LIMIT: Target ~{target_sec} seconds (10-13 punchy scenes, ~115-145 total words). Keep total video fast-paced around 40-46 seconds (strictly < 180s).

Episode continuity data:
- Cold-open Hook: {episode_data['hook']}
- Plot Beats: {json.dumps(episode_data['plot_beats'])}
- Visual Elements: {json.dumps(episode_data.get('visual_elements', []))}
- Stats progression: {json.dumps(episode_data['stats_start'])} -> {json.dumps(episode_data['stats_end'])}
- Ending Cliffhanger: {episode_data['cliffhanger']}

Viral Packaging Rules (@daydreamingprodigy + Top LitRPG Shorts Trends):
- Scene 1 Cold-Open ("10-Word Trap"): Open IN MEDIA RES in 4-8 spoken words with immediate action, humiliation-to-reversal, or `shot="item_focus"` mystery item (`popItem` + `popMystery=true` + `sfx="pop"`). Include `locationTag` (e.g. "CAPITAL SQUARE · LV 61") and `statCompare` on high-contrast beat 1.
- Vary `shot` across scenes (`wide`, `closeup`, `item_focus`, `spotlight`) so framing swaps every 2-3 seconds.
- Use `endHeroPose` (and `endCrowdPose`) to flip character facial expression at the end of reaction scenes (`neutral` -> `cocky`/`surprised`/`angry`/`worried`/`asleep`) synced with `pop` SFX.
- Use `popItem` (`ring`, `core`, `sword`, `key`, `crown`, `broom`, `tome`, `scroll`, `shards`, `mystery`) + `sfx="pop"` or `"sparkle"` when items/magic appear, `sfx="shock"` on betrayal/freeze frames, and `companion="wyvern_baby"` alongside Kael on hero shots.
- Use rich backgrounds (`capital`, `graveyard`, `cavern_glow`, `town_street`, `tavern_hall`, `arena`, `dungeon`, `canyon`, plus `blackout` on cliffhanger), `crowd[].label` badges, and `speechBubble` dialogue.
- High-energy action narration ("I..."), crisp 6-14 word lines with zero filler.
- Title Rule (CRITICAL): Keep `youtube.title` under 60 characters total with an Action/Power humiliation-reversal hook BEFORE `| Ep {episode_data['episode']} #Shorts` (NO `"Why Did..."` riddle titles, NO unrelated tags like `#gta`/`#twitch` — tags strictly `["litrpg", "rpg", "animation", "necromancer", "stickfigure", "shorts"]`). End abruptly on the cliffhanger + "Subscribe."
""".strip()
    else:
        prompt = f"""
Write an 8-scene 42-second 9:16 YouTube Shorts high-energy LitRPG animated video in first-person ("I...") about: "{topic}".
Vary `shot` (`wide`, `closeup`, `item_focus`, `spotlight`), use `endHeroPose` expression flips, `popItem` + `sfx="pop"`/`"sparkle"`/`"shock"`, `companion="wyvern_baby"`, and rich backgrounds (`capital`, `graveyard`, `cavern_glow`, `town_street`, `tavern_hall`). Include `#Shorts` and keep title under 60 chars.
""".strip()

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=StoryPlanSchema,
            temperature=0.8,
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")
    return StoryPlanSchema.model_validate_json(response.text)


def build_offline_plan(topic: str) -> StoryPlanSchema:
    """Deterministic 16:9 deadpan demo matching reference style & Graveyard Healer Ep 1."""
    title = (topic.strip() or "The Graveyard Healer - Ep 1")[:56]
    return StoryPlanSchema(
        title=title,
        youtube=YouTubeMetaSchema(
            title=f"{title} | LitRPG Animation",
            description=f"{title} — deadpan 2D stick-figure LitRPG series.",
            tags=["litrpg", "rpg", "animation", "necromancer"],
        ),
        instagram=InstagramMetaSchema(
            caption=f"{title} — Subscribe for Part 2. #litrpg #rpg #animation"
        ),
        scenes=[
            ScenePlanSchema(
                id="scene_1",
                theme="capital",
                tunicColor="#4C1D95",
                narration="I wiped out the Royal Guild's S-rank vanguard in three seconds.",
                beats=[
                    VisualBeatSchema(
                        action="camera_zoom",
                        sfx="hit",
                        callout="WIPED.",
                        calloutTone="gold",
                        heroPose="smug",
                        heroProps=["healer_staff", "necromancer_hood", "glowing_purple_eye", "glowing_aura"],
                        crowd=[
                            {"tunicColor": "#64748B", "pose": "knocked_out"},
                            {"tunicColor": "#581C87", "pose": "knocked_out", "props": ["crown"]},
                            {"tunicColor": "#475569", "pose": "knocked_out"},
                        ],
                        enemyKind="wyvern",
                        enemyPose="angry",
                    ),
                ],
            ),
            ScenePlanSchema(
                id="scene_2",
                theme="canyon",
                tunicColor="#786A54",
                narration="Everyone saw my healer's staff—except they didn't see the undead dragon behind me.",
                beats=[
                    VisualBeatSchema(
                        action="idle_bob",
                        sfx="whoosh",
                        topLeftTag="CP: 12",
                        heroPose="neutral",
                        heroProps=["healer_staff", "headband"],
                        enemyKind="wyvern",
                        enemyPose="angry",
                    ),
                ],
            ),
            ScenePlanSchema(
                id="scene_3",
                theme="canyon",
                tunicColor="#786A54",
                narration="Two weeks earlier, I was Level 1, carrying six bags in Bone Canyon.",
                beats=[
                    VisualBeatSchema(
                        action="walk_waddle",
                        sfx="whoosh",
                        callout="THE STRONGEST",
                        calloutStyle="pill",
                        heroPose="neutral",
                        heroProps=["healer_staff", "headband"],
                        backpackCount=5,
                        crowd=[
                            {"tunicColor": "#581C87", "pose": "smug", "props": ["crown"]},
                            {"tunicColor": "#1E293B", "pose": "neutral", "props": ["sword"]},
                            {"tunicColor": "#93C5FD", "pose": "neutral"},
                        ],
                    ),
                    VisualBeatSchema(
                        action="knockback",
                        sfx="hit",
                        sideNote="*whistles*",
                        heroPose="knocked_out",
                        heroProps=["healer_staff", "headband"],
                        backpackCount=2,
                        enemyKind="wolf",
                        enemyPose="angry",
                    ),
                ],
            ),
            ScenePlanSchema(
                id="scene_4",
                theme="dungeon",
                tunicColor="#786A54",
                narration="Abandoned beside a dead Frost Wyvern, I cast Minor Heal—and unlocked Soul Reversal.",
                beats=[
                    VisualBeatSchema(
                        action="stat_popup",
                        sfx="ding",
                        topLeftTag="100%",
                        levelTag="Lv5",
                        heroPose="smug",
                        heroProps=["healer_staff", "headband", "glowing_purple_eye"],
                        lootBeam=True,
                        lootItem="core",
                    ),
                    VisualBeatSchema(
                        action="camera_zoom",
                        sfx="levelup",
                        callout="SOUL REVERSAL",
                        calloutTone="mana",
                        bossHud={"name": "ASH FROST WYVERN • Lv35", "hpPercent": 100},
                        heroPose="smug",
                        heroProps=["healer_staff", "necromancer_hood", "glowing_purple_eye"],
                        enemyKind="wyvern",
                        enemyPose="angry",
                    ),
                ],
            ),
            ScenePlanSchema(
                id="scene_5",
                theme="blackout",
                tunicColor="#4C1D95",
                narration="The undead dragon was awake. Subscribe.",
                beats=[
                    VisualBeatSchema(
                        action="camera_zoom",
                        sfx="bell",
                        callout="THE FROST WYVERN IS AWAKE",
                        calloutTone="mana",
                        blackoutEyesColor="purple",
                    ),
                ],
            ),
        ],
    )


def _synthesize_elevenlabs_sync(
    text: str, voice_id: str, model_id: str, out_mp3: Path, api_key: str
) -> None:
    """Call ElevenLabs Text-to-Speech REST API and write MP3 audio bytes."""
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    speed = float(os.getenv("ELEVENLABS_SPEED", str(DEFAULT_ELEVENLABS_SPEED)))
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.35,
            "similarity_boost": 0.80,
            "style": 0.55,
            "use_speaker_boost": True,
            "speed": speed,
        },
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=45)
    if not resp.ok:
        raise RuntimeError(f"ElevenLabs TTS HTTP {resp.status_code}: {resp.text[:240]}")
    out_mp3.write_bytes(resp.content)


async def _synthesize_edge(text: str, voice: str, out_mp3: Path, rate: str) -> None:
    """Synthesize MP3 via Edge-TTS with bounded retries for transient socket errors."""
    last_exc: Exception | None = None
    for attempt in range(1, 4):
        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(str(out_mp3))
            return
        except Exception as exc:
            last_exc = exc
            if attempt < 3:
                await asyncio.sleep(2 * attempt)
    assert last_exc is not None
    raise last_exc


async def synthesize_scene_audio(
    text: str,
    voice: str,
    out_mp3: Path,
    rate: str = DEFAULT_RATE,
    provider: str | None = None,
    elevenlabs_voice: str = DEFAULT_ELEVENLABS_VOICE_ID,
    elevenlabs_model: str = DEFAULT_ELEVENLABS_MODEL_ID,
) -> float:
    """Synthesize narration to MP3 via ElevenLabs (when configured) or Edge-TTS fallback."""
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    selected = (provider or os.getenv("TTS_PROVIDER", DEFAULT_TTS_PROVIDER)).strip().lower()
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()

    use_elevenlabs = selected == "elevenlabs" or (selected == "auto" and bool(api_key))
    if use_elevenlabs:
        if not api_key:
            raise RuntimeError("TTS_PROVIDER=elevenlabs requested, but ELEVENLABS_API_KEY is not set.")
        try:
            await asyncio.to_thread(
                _synthesize_elevenlabs_sync,
                text,
                elevenlabs_voice,
                elevenlabs_model,
                out_mp3,
                api_key,
            )
            return float(MP3(str(out_mp3)).info.length)
        except Exception as exc:
            if selected == "elevenlabs":
                raise
            print(f"ElevenLabs failed ({exc}); falling back to Edge-TTS.", flush=True)

    await _synthesize_edge(text, voice, out_mp3, rate=rate)
    return float(MP3(str(out_mp3)).info.length)


def build_captions(narration: str, duration_frames: int) -> list[dict[str, object]]:
    """Split narration into clean uppercase chunks synced across the scene."""
    words = narration.split()
    if not words:
        return []

    chunk_size = 3 if len(words) > 4 else 2
    chunks = [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]
    total_chars = sum(len(c) for c in chunks) or 1

    captions: list[dict[str, object]] = []
    cursor = 0
    for idx, chunk in enumerate(chunks):
        if idx == len(chunks) - 1:
            end = duration_frames
        else:
            span = max(10, round((len(chunk) / total_chars) * duration_frames))
            end = min(duration_frames, cursor + span)
        captions.append({"text": chunk.upper(), "startFrame": cursor, "endFrame": end})
        cursor = end
    return captions


def align_micro_beats(
    raw_beats: list[dict[str, object]] | None, duration_frames: int
) -> list[dict[str, object]]:
    """Ensure continuous 1.5-2.5s visual sub-beats across each scene."""
    if not raw_beats:
        target = max(1, round(duration_frames / 60))
        actions: list[BeatAction] = ["walk_waddle", "camera_zoom", "stat_popup"]
        raw_beats = [
            {
                "action": actions[i % len(actions)],
                "sfx": "whoosh" if i == 0 else None,
                "heroPose": "neutral",
                "heroProps": ["healer_staff"],
            }
            for i in range(target)
        ]
    elif len(raw_beats) == 1 and duration_frames > 95:
        first = dict(raw_beats[0])
        second = dict(raw_beats[0])
        second["action"] = "camera_zoom" if first.get("action") != "camera_zoom" else "idle_bob"
        second["sfx"] = None
        first.pop("endHeroPose", None)
        first.pop("endCrowdPose", None)
        raw_beats = [first, second]

    count = len(raw_beats)
    step = duration_frames // count
    aligned: list[dict[str, object]] = []
    cursor = 0
    for idx, beat in enumerate(raw_beats):
        end = duration_frames if idx == count - 1 else cursor + step
        entry = dict(beat)
        if not entry.get("sfx") and (entry.get("popItem") or entry.get("speechBubble")):
            entry["sfx"] = "pop"
        entry["startFrame"] = cursor
        entry["endFrame"] = end
        aligned.append(entry)
        cursor = end
    return aligned


def enforce_shorts_duration_cap(
    scenes: list[dict[str, object]], max_frames: int = MAX_FRAMES
) -> list[dict[str, object]]:
    """Guarantee total video duration never exceeds the 3-minute YouTube Shorts limit."""
    total = sum(int(s["durationInFrames"]) for s in scenes)
    if total <= max_frames:
        return scenes

    # Drop penultimate middle scenes first so hook (index 0) and cliffhanger (last) stay intact
    while sum(int(s["durationInFrames"]) for s in scenes) > max_frames and len(scenes) > 2:
        removed = scenes.pop(-2)
        print(
            f"Trimmed {removed.get('id')} to stay under {MAX_DURATION_SEC:.0f}s Shorts cap.",
            flush=True,
        )

    total = sum(int(s["durationInFrames"]) for s in scenes)
    if total > max_frames and scenes:
        excess = total - max_frames
        scenes[-1]["durationInFrames"] = max(30, int(scenes[-1]["durationInFrames"]) - excess)
    return scenes


async def sync_existing_story(
    voice: str,
    rate: str,
    skip_tts: bool,
    regen_sfx: bool,
    provider: str | None = None,
    elevenlabs_voice: str = DEFAULT_ELEVENLABS_VOICE_ID,
    elevenlabs_model: str = DEFAULT_ELEVENLABS_MODEL_ID,
) -> dict[str, object]:
    """Synthesize narration audio + SFX for existing src/story.json."""
    if not STORY_PATH.exists():
        raise FileNotFoundError(f"Missing story file: {STORY_PATH}")

    sfx = ensure_sfx_pack(AUDIO_DIR, force=regen_sfx)
    story_payload = json.loads(STORY_PATH.read_text(encoding="utf-8"))
    fps = int(story_payload.get("fps") or FPS)
    story_payload["width"] = WIDTH
    story_payload["height"] = HEIGHT
    story_payload["bgMusic"] = sfx["bg"]
    story_payload["bgMusicVolume"] = DEFAULT_BG_VOLUME

    scenes = story_payload.get("scenes", [])
    for idx, scene in enumerate(scenes, start=1):
        scene_id = scene.get("id") or f"scene_{idx}"
        scene["id"] = scene_id
        narration = str(scene.get("narration", ""))
        mp3_path = AUDIO_DIR / f"{scene_id}.mp3"

        if skip_tts:
            audio_sec = max(1.8, len(narration.split()) / 2.9)
            scene["audio"] = None
        else:
            audio_sec = await synthesize_scene_audio(
                narration,
                voice,
                mp3_path,
                rate=rate,
                provider=provider,
                elevenlabs_voice=elevenlabs_voice,
                elevenlabs_model=elevenlabs_model,
            )
            scene["audio"] = f"audio/{scene_id}.mp3"

        duration_frames = max(24, math.ceil((audio_sec + 0.08) * fps))
        scene["durationInFrames"] = duration_frames
        scene["captions"] = build_captions(narration, duration_frames)
        scene["beats"] = align_micro_beats(scene.get("beats"), duration_frames)

    story_payload["scenes"] = enforce_shorts_duration_cap(scenes, max_frames=int(MAX_DURATION_SEC * fps))
    STORY_PATH.write_text(json.dumps(story_payload, indent=2), encoding="utf-8")
    return story_payload


def build_episode_fallback_plan(ep: dict) -> StoryPlanSchema:
    """Deterministic episode script fallback if Gemini API returns a transient error."""
    ep_num = int(ep["episode"])
    title = f"The Graveyard Healer - Ep {ep_num}"
    elements = " ".join(ep.get("visual_elements", []))
    theme: BackgroundTheme = (
        "graveyard"
        if "graveyard" in elements
        else "arena"
        if "arena" in elements
        else "capital"
        if "capital" in elements
        else "canyon"
    )
    enemy: MonsterKind | None = (
        "archon"
        if "archon" in elements
        else "demon_king"
        if "demon_king" in elements
        else "colossus"
        if "colossus" in elements
        else "wyvern"
        if "wyvern" in elements
        else "wolf"
        if "wolf" in elements
        else "skeleton"
        if "skeleton" in elements
        else None
    )
    stats_end = ep["stats_end"]
    scenes: list[ScenePlanSchema] = [
        ScenePlanSchema(
            id="scene_1",
            theme=theme,
            tunicColor="#4C1D95" if ep_num >= 12 else "#786A54",
            narration=ep["hook"],
            beats=[
                VisualBeatSchema(
                    action="camera_zoom",
                    sfx="hit",
                    callout=f"EPISODE {ep_num}",
                    calloutTone="gold",
                    heroPose="smug",
                    heroProps=["healer_staff", "glowing_purple_eye"],
                    enemyKind=enemy,
                    enemyPose="angry",
                )
            ],
        )
    ]
    for idx, beat_text in enumerate(ep.get("plot_beats", []), start=2):
        is_mid = idx == 3
        scenes.append(
            ScenePlanSchema(
                id=f"scene_{idx}",
                theme="dungeon" if is_mid else theme,
                tunicColor="#4C1D95" if idx >= 4 else "#786A54",
                narration=beat_text,
                beats=[
                    VisualBeatSchema(
                        action="stat_popup" if is_mid else "walk_waddle",
                        sfx="ding" if is_mid else "whoosh",
                        levelTag=f"Lv{stats_end['level']}" if idx == 5 else None,
                        lootBeam=is_mid,
                        heroPose="smug" if idx >= 4 else "neutral",
                        heroProps=["healer_staff", "necromancer_hood", "glowing_purple_eye"],
                        enemyKind=enemy,
                        enemyPose="angry",
                    )
                ],
            )
        )
    scenes.append(
        ScenePlanSchema(
            id=f"scene_{len(scenes) + 1}",
            theme="blackout",
            tunicColor="#4C1D95",
            narration=ep["cliffhanger"],
            beats=[
                VisualBeatSchema(
                    action="camera_zoom",
                    sfx="bell",
                    callout=f"CP: {stats_end['cp']:,}",
                    calloutTone="mana",
                    blackoutEyesColor="purple",
                )
            ],
        )
    )
    return StoryPlanSchema(
        title=title[:56],
        youtube=YouTubeMetaSchema(
            title=f"{ep['title']} | The Graveyard Healer Ep {ep_num} #Shorts",
            description=f"The Graveyard Healer — Episode {ep_num}: {ep['title']}.\n\n{ep['hook']}\n\nSubscribe for the next episode! #Shorts",
            tags=["litrpg", "rpg", "animation", "necromancer", "stickfigure", "shorts"],
        ),
        instagram=InstagramMetaSchema(
            caption=f"The Graveyard Healer Ep {ep_num}: {ep['title']} #litrpg #rpg #animation"
        ),
        scenes=scenes,
    )


async def generate_story(
    topic: str,
    model_name: str,
    voice: str,
    rate: str,
    offline: bool,
    skip_tts: bool,
    regen_sfx: bool,
    episode_num: int | None = None,
    provider: str | None = None,
    elevenlabs_voice: str = DEFAULT_ELEVENLABS_VOICE_ID,
    elevenlabs_model: str = DEFAULT_ELEVENLABS_MODEL_ID,
) -> dict[str, object]:
    sfx = ensure_sfx_pack(AUDIO_DIR, force=regen_sfx)
    ep_data = load_episode_from_bible(episode_num) if episode_num else None

    if offline:
        plan = build_offline_plan(ep_data["title"] if ep_data else topic)
    else:
        plan = None
        for attempt in range(3):
            try:
                plan = generate_plan_with_gemini(topic, model_name, episode_data=ep_data)
                break
            except Exception as exc:
                print(f"Gemini attempt {attempt + 1}/3 failed: {exc}", flush=True)
                if attempt < 2:
                    time.sleep(4 * (attempt + 1))
        if plan is None:
            if ep_data is not None:
                print("Falling back to deterministic series_bible episode script.", flush=True)
                plan = build_episode_fallback_plan(ep_data)
            else:
                raise RuntimeError("Gemini generation failed after 3 attempts.")

    scenes_out: list[dict[str, object]] = []
    for idx, scene in enumerate(plan.scenes, start=1):
        scene_id = f"scene_{idx}"
        mp3_path = AUDIO_DIR / f"{scene_id}.mp3"

        if skip_tts:
            audio_sec = max(1.8, len(scene.narration.split()) / 2.9)
            audio_rel = None
        else:
            audio_sec = await synthesize_scene_audio(
                scene.narration,
                voice,
                mp3_path,
                rate=rate,
                provider=provider,
                elevenlabs_voice=elevenlabs_voice,
                elevenlabs_model=elevenlabs_model,
            )
            audio_rel = f"audio/{scene_id}.mp3"

        duration_frames = max(24, math.ceil((audio_sec + 0.08) * FPS))
        beats_raw = [b.model_dump() for b in scene.beats]
        scenes_out.append(
            {
                "id": scene_id,
                "durationInFrames": duration_frames,
                "theme": scene.theme,
                "tunicColor": scene.tunicColor,
                "narration": scene.narration,
                "audio": audio_rel,
                "captions": build_captions(scene.narration, duration_frames),
                "beats": align_micro_beats(beats_raw, duration_frames),
            }
        )

    scenes_out = enforce_shorts_duration_cap(scenes_out, max_frames=MAX_FRAMES)

    yt_meta = plan.youtube.model_dump()
    if "#Shorts" not in yt_meta.get("title", "") and "#Shorts" not in yt_meta.get("description", ""):
        yt_meta["description"] = f"{yt_meta.get('description', '')}\n\n#Shorts".strip()
    if "shorts" not in [t.lower() for t in yt_meta.get("tags", [])]:
        yt_meta.setdefault("tags", []).append("shorts")

    story_payload = {
        "title": plan.title,
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "bgMusic": sfx["bg"],
        "bgMusicVolume": DEFAULT_BG_VOLUME,
        "youtube": yt_meta,
        "instagram": plan.instagram.model_dump(),
        "scenes": scenes_out,
    }

    STORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    STORY_PATH.write_text(json.dumps(story_payload, indent=2), encoding="utf-8")
    return story_payload


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")

    parser = argparse.ArgumentParser(
        description="Generate 9:16 YouTube Shorts (<=3 min) LitRPG story.json with AndrewNeural Edge-TTS and procedural WAV SFX."
    )
    parser.add_argument("--topic", default="The Graveyard Healer - Ep 1")
    parser.add_argument("--episode", type=int, default=None, help="Episode number from series_bible.json")
    parser.add_argument("--model", default=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"))
    parser.add_argument("--voice", default=os.getenv("EDGE_TTS_VOICE", DEFAULT_VOICE))
    parser.add_argument("--rate", default=os.getenv("EDGE_TTS_RATE", DEFAULT_RATE), help="Edge-TTS speaking rate adjustment")
    parser.add_argument(
        "--tts-provider",
        default=os.getenv("TTS_PROVIDER", DEFAULT_TTS_PROVIDER),
        choices=["auto", "elevenlabs", "edge"],
        help="TTS backend: auto (ElevenLabs if key present, else Edge-TTS), elevenlabs, or edge",
    )
    parser.add_argument(
        "--elevenlabs-voice",
        default=os.getenv("ELEVENLABS_VOICE_ID", DEFAULT_ELEVENLABS_VOICE_ID),
        help="ElevenLabs voice ID",
    )
    parser.add_argument(
        "--elevenlabs-model",
        default=os.getenv("ELEVENLABS_MODEL_ID", DEFAULT_ELEVENLABS_MODEL_ID),
        help="ElevenLabs model ID",
    )
    parser.add_argument("--sync-story", action="store_true", help="Sync audio and micro-beats for existing src/story.json")
    parser.add_argument("--offline", action="store_true", help="Use deterministic sample story")
    parser.add_argument("--skip-tts", action="store_true", help="Skip TTS synthesis")
    parser.add_argument("--regen-sfx", action="store_true", help="Force regenerate procedural WAV SFX and bg_synth.wav")
    args = parser.parse_args()

    if args.sync_story:
        story = asyncio.run(
            sync_existing_story(
                voice=args.voice,
                rate=args.rate,
                skip_tts=args.skip_tts,
                regen_sfx=args.regen_sfx,
                provider=args.tts_provider,
                elevenlabs_voice=args.elevenlabs_voice,
                elevenlabs_model=args.elevenlabs_model,
            )
        )
    else:
        story = asyncio.run(
            generate_story(
                topic=args.topic,
                model_name=args.model,
                voice=args.voice,
                rate=args.rate,
                offline=args.offline,
                skip_tts=args.skip_tts,
                regen_sfx=args.regen_sfx,
                episode_num=args.episode,
                provider=args.tts_provider,
                elevenlabs_voice=args.elevenlabs_voice,
                elevenlabs_model=args.elevenlabs_model,
            )
        )

    total_frames = sum(s["durationInFrames"] for s in story["scenes"])
    active_voice = (
        f"ElevenLabs:{args.elevenlabs_voice}"
        if (args.tts_provider == "elevenlabs" or (args.tts_provider == "auto" and os.getenv("ELEVENLABS_API_KEY")))
        else f"{args.voice} ({args.rate})"
    )
    print(
        f"Synced {STORY_PATH} ({WIDTH}x{HEIGHT}) with {len(story['scenes'])} scenes "
        f"({total_frames} frames / {total_frames / FPS:.1f}s) using {active_voice}."
    )


if __name__ == "__main__":
    main()
