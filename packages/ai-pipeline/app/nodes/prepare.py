"""Node 1: prepare media. Extract audio (for Whisper) and sample frames
(for vision). Pure ffmpeg work, no LLM calls here."""
from __future__ import annotations

from pathlib import Path

from ..config import settings
from ..media import extract_audio, extract_frames
from ..state import PipelineState


def prepare(state: PipelineState) -> PipelineState:
    video_path = state["video_path"]
    slug = state.get("slug", "lesson")

    work_dir = settings.tmp_dir / slug
    work_dir.mkdir(parents=True, exist_ok=True)

    audio_path = extract_audio(video_path, work_dir / "audio.mp3")

    frames = extract_frames(
        video_path,
        work_dir / "frames",
        interval_seconds=settings.frame_interval_seconds,
        max_frames=settings.max_frames,
    )

    return {
        "work_dir": str(work_dir),
        "audio_path": str(audio_path),
        "frames": [{"path": str(p), "timestamp": t} for p, t in frames],
    }
