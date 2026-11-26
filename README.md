# RPG Shorts Factory

Automated 1080x1920 (9:16) RPG Shorts factory powered by **Gemini**, **Edge-TTS**, and **Remotion**.

## Quick Start

1. **Copy environment template and add your keys:**
   ```powershell
   Copy-Item .env.example .env
   ```
2. **Install Python & Node dependencies:**
   ```powershell
   uv sync
   npm install
   ```
3. **Generate story data (`src/story.json`) and Edge-TTS voiceovers (`public/audio/`):**
   ```powershell
   uv run python scripts/generate_story.py --topic "A rogue tries to pickpocket a sleeping dragon"
   ```
   *(Or pass `--offline` to test with the built-in sample RPG script without a Gemini key.)*
4. **Render the 9:16 Short (`out/final_short.mp4`):**
   ```powershell
   npm run render
   ```
5. **Preview or publish:**
   ```powershell
   uv run python scripts/publish.py --all --dry-run
   ```
