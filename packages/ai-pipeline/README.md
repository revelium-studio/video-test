# ai-pipeline (the brain)

Python + FastAPI + LangGraph. Takes a video, returns the final lesson JSON.

## The graph
```
prepare -> transcribe -> chunk -> extract_code -> explain -> quiz -> assemble
```
1. **prepare** — ffmpeg extracts audio + samples frames
2. **transcribe** — Whisper → timestamped transcript
3. **chunk** — Claude → split transcript into sections
4. **extract_code** — GPT-4o vision → read code off the frames
5. **explain** — Claude → write each section's explanation
6. **quiz** — Claude → MCQ quiz per section
7. **assemble** — combine into the final `Lesson` JSON

Each node lives in `app/nodes/`. The data shapes are in `app/models.py`.

## Prerequisites
- Python 3.12 (`/opt/homebrew/bin/python3.12`)
- `ffmpeg` on PATH → `brew install ffmpeg`
- Keys in the repo-root `.env`: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`,
  and (optional but recommended) `LANGCHAIN_API_KEY` for tracing.

## Setup
```bash
cd packages/ai-pipeline
/opt/homebrew/bin/python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run it on a local video (first test)
```bash
source .venv/bin/activate
python run_local.py --video ~/Desktop/demo.mov --slug intro --title "Intro"
```
Output is saved to `tmp/intro.json`. If LangSmith keys are set, watch the run at
https://smith.langchain.com.

## Run as a server (used by Trigger.dev later)
```bash
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
# POST http://localhost:8000/process  { "slug": "...", "video_url": "..." }
```

## Tuning (env vars, all optional)
- `FRAME_INTERVAL_SECONDS` (default 10) — how often to sample frames
- `MAX_FRAMES` (default 30) — cap on frames sent to vision (controls cost)
- `QUESTIONS_PER_SECTION` (default 3)
- `CLAUDE_MODEL`, `OPENAI_VISION_MODEL`, `WHISPER_MODEL` — override model names
