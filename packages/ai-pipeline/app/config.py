"""Central config. Loads env vars (from the repo-root .env) once."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# app/config.py -> app -> ai-pipeline -> packages -> repo root
REPO_ROOT = Path(__file__).resolve().parents[3]
PIPELINE_DIR = Path(__file__).resolve().parents[1]

# Load repo-root .env first, then allow a local ai-pipeline/.env to override.
load_dotenv(REPO_ROOT / ".env")
load_dotenv(PIPELINE_DIR / ".env", override=True)


class Settings:
    # --- Keys ---
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

    # --- LangSmith tracing ---
    # Setting these env vars is all LangChain needs to auto-trace every run.
    langchain_tracing: str = os.getenv("LANGCHAIN_TRACING_V2", "true")
    langchain_project: str = os.getenv("LANGCHAIN_PROJECT", "neue-academy")

    # --- Model names (override via env if a newer model ships) ---
    claude_model: str = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5")
    vision_model: str = os.getenv("OPENAI_VISION_MODEL", "gpt-4o")
    whisper_model: str = os.getenv("WHISPER_MODEL", "whisper-1")

    # --- Provider selection (lets the pipeline run without OpenAI credits) ---
    # transcribe_backend: "openai" (Whisper API) or "local" (faster-whisper, free)
    transcribe_backend: str = os.getenv("TRANSCRIBE_BACKEND", "openai").lower()
    # vision_provider: "openai" (GPT-4o) or "anthropic" (Claude vision)
    vision_provider: str = os.getenv("VISION_PROVIDER", "openai").lower()
    # local faster-whisper model size: tiny | base | small | medium | large-v3
    local_whisper_model: str = os.getenv("LOCAL_WHISPER_MODEL", "base")

    # --- Frame sampling for the vision step ---
    frame_interval_seconds: int = int(os.getenv("FRAME_INTERVAL_SECONDS", "10"))
    max_frames: int = int(os.getenv("MAX_FRAMES", "30"))

    # --- Quiz ---
    questions_per_section: int = int(os.getenv("QUESTIONS_PER_SECTION", "3"))

    # --- Working dir for temp audio/frames ---
    tmp_dir: Path = PIPELINE_DIR / "tmp"


settings = Settings()

# Make sure LangSmith picks these up even if not exported in the shell.
os.environ.setdefault("LANGCHAIN_TRACING_V2", settings.langchain_tracing)
os.environ.setdefault("LANGCHAIN_PROJECT", settings.langchain_project)
