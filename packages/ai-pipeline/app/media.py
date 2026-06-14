"""ffmpeg helpers: pull audio out of the video (for Whisper) and sample
frames (for GPT-4o vision). Requires ffmpeg on PATH: `brew install ffmpeg`."""
from __future__ import annotations

import base64
import shutil
import subprocess
from pathlib import Path
from typing import List, Tuple


def ensure_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "ffmpeg not found. Install it with: brew install ffmpeg"
        )


def extract_audio(video_path: str, out_path: Path) -> Path:
    """Mono 16kHz mp3 — small, well under Whisper's 25MB limit."""
    ensure_ffmpeg()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", video_path,
            "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k",
            str(out_path),
        ],
        check=True,
        capture_output=True,
    )
    return out_path


def extract_frames(
    video_path: str,
    out_dir: Path,
    interval_seconds: int,
    max_frames: int,
) -> List[Tuple[Path, float]]:
    """One frame every `interval_seconds`, downscaled to 1280px wide.
    Returns [(frame_path, timestamp_seconds), ...]."""
    ensure_ffmpeg()
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("frame_*.jpg"):
        old.unlink()

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", video_path,
            "-vf", f"fps=1/{interval_seconds},scale=1280:-1",
            "-q:v", "3",
            str(out_dir / "frame_%04d.jpg"),
        ],
        check=True,
        capture_output=True,
    )

    frames: List[Tuple[Path, float]] = []
    for i, frame in enumerate(sorted(out_dir.glob("frame_*.jpg"))):
        # ffmpeg's first frame (index 1) is at t=0 with this filter
        timestamp = float(i * interval_seconds)
        frames.append((frame, timestamp))

    return frames[:max_frames]


def encode_image(path: Path | str) -> str:
    """Base64 data URL for sending to a vision model."""
    data = base64.b64encode(Path(path).read_bytes()).decode("utf-8")
    return f"data:image/jpeg;base64,{data}"
