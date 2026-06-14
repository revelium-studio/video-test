"""The LangGraph 'state' = a dict that flows through every node. Each node reads
what it needs and returns the keys it wants to add/update. We keep everything as
plain JSON-able types so LangSmith can show the state clearly at each step."""
from __future__ import annotations

from typing import Any, Dict, List, TypedDict


class PipelineState(TypedDict, total=False):
    # --- inputs ---
    video_path: str
    slug: str
    title: str
    stream_uid: str
    customer_code: str
    video_url: str  # direct playable URL (R2/S3) when not using Cloudflare Stream

    # --- prepared media ---
    work_dir: str
    audio_path: str
    frames: List[Dict[str, Any]]  # [{path, timestamp}]

    # --- pipeline results ---
    transcript: List[Dict[str, Any]]        # TranscriptSegment dicts
    section_bounds: List[Dict[str, Any]]    # SectionBoundary dicts
    code_snippets: List[Dict[str, Any]]     # CodeSnippet dicts
    sections: List[Dict[str, Any]]          # fully built Section dicts
    lesson: Dict[str, Any]                  # final Lesson dict
