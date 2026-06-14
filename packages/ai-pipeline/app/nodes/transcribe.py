"""Node 2: transcribe. Turn the audio into a timestamped transcript.

Two backends (chosen by TRANSCRIBE_BACKEND in .env):
  - "openai": OpenAI Whisper API (needs OpenAI credits)
  - "local":  faster-whisper running on your machine (free, no API)
Both produce the same segment shape: {start, end, text}."""
from __future__ import annotations

from ..config import settings
from ..state import PipelineState


def _transcribe_openai(audio_path: str) -> list[dict]:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    with open(audio_path, "rb") as f:
        result = client.audio.transcriptions.create(
            model=settings.whisper_model,
            file=f,
            response_format="verbose_json",
            timestamp_granularities=["segment"],
        )

    segments = []
    for seg in getattr(result, "segments", []) or []:
        segments.append(
            {
                "start": round(float(seg.start), 2),
                "end": round(float(seg.end), 2),
                "text": seg.text.strip(),
            }
        )
    if not segments and getattr(result, "text", ""):
        segments = [{"start": 0.0, "end": 0.0, "text": result.text.strip()}]
    return segments


def _transcribe_local(audio_path: str) -> list[dict]:
    """faster-whisper: downloads the model once, then runs on CPU. Free."""
    from faster_whisper import WhisperModel

    model = WhisperModel(settings.local_whisper_model, device="cpu", compute_type="int8")
    seg_iter, _info = model.transcribe(audio_path, vad_filter=True)

    segments = []
    for seg in seg_iter:
        text = seg.text.strip()
        if text:
            segments.append(
                {
                    "start": round(float(seg.start), 2),
                    "end": round(float(seg.end), 2),
                    "text": text,
                }
            )
    return segments


def transcribe(state: PipelineState) -> PipelineState:
    audio_path = state["audio_path"]
    if settings.transcribe_backend == "local":
        segments = _transcribe_local(audio_path)
    else:
        segments = _transcribe_openai(audio_path)
    return {"transcript": segments}
