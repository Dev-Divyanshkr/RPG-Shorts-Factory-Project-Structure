---
name: rpg-story-maker
description: >-
  Generates and renders one 16:9 (~3.5-4 min) episode at a time from
  series_bible.json in a 2D paper-doll LitRPG style using en-US-AndrewNeural,
  procedural WAV SFX, and Remotion. Use whenever the user says "Make next episode".
---

# RPG Story Maker ("Make next episode")

Whenever the user says **"Make next episode"**, execute these exact steps for **one single episode** and stop:

## Step 1: Pick the First Pending Episode

1. Read `series_bible.json` and locate the **first** object with `"status": "pending"` (episode `N`).
2. Read its `hook`, `plot_beats`, `visual_elements`, `stats_start`, `stats_end`, `cliffhanger`, and `target_duration_sec` (~225–235s).
3. If none are pending, tell the user all 30 episodes are rendered and stop.

## Step 2: Generate Script & Audio (16:9, ~3.5–4 Minutes)

Run `uv run python scripts/generate_story.py --episode N` (uses `gemini-3.8-flash`, `en-US-AndrewNeural` `+5%`, and procedural `.wav` SFX):

```powershell
uv run python scripts/generate_story.py --episode N
```

Or, if authoring/customizing `src/story.json` directly before syncing audio:

```powershell
uv run python scripts/generate_story.py --sync-story
```

### Visual & Pacing Rules
- **16:9 (`1280x720`, `30 fps`)** paper-doll `<StickCharacter />` animation.
- **Calm deadpan first-person narration (`"I..."`)** with crisp short sentences.
- **Fast 1.5–2.5s visual sub-beats** (`idle_bob`, `walk_waddle`, `lunge`, `knockback`, `camera_zoom`, `stat_popup`).
- **Literal story props:** head-stacked `backpackCount` crates, `crowd` party rows, `lootBeam` + `DING!`, `bossHud` HP bars, floating `levelTag` (`Lv5`), `sideNote` (`*whistles*`), and `blackout` glowing eyes climaxes.
- **Dual text:** giant colored top callouts + clean bold white uppercase outlined bottom captions (no dark box behind captions).

## Step 3: Render & Archive Without Overwriting

```powershell
npm run render
Copy-Item out/final_short.mp4 out/ep_XX.mp4 -Force
```

## Step 4: Update Progress & Stop

Change that episode's `"status"` in `series_bible.json` from `"pending"` to `"rendered"`, verify `out/ep_XX.mp4` exists, report the result, and stop.
