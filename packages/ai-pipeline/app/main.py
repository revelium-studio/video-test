"""FastAPI server that exposes the pipeline. Trigger.dev calls POST /process.

Body accepts either a local `video_path` (for testing on your Mac) or a
`video_url` (what Cloudflare Stream / Trigger.dev will send in production)."""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .config import settings
from .graph import graph

app = FastAPI(title="Neue Academy AI Pipeline")


class ProcessRequest(BaseModel):
    slug: str
    title: str = "Untitled lesson"
    video_path: Optional[str] = None   # local file (testing)
    video_url: Optional[str] = None    # remote file (production)
    stream_uid: str = ""
    customer_code: str = ""


@app.get("/health")
def health():
    return {
        "ok": True,
        "claude_model": settings.claude_model,
        "vision_model": settings.vision_model,
        "tracing": settings.langchain_tracing,
        "project": settings.langchain_project,
    }


def _resolve_video(req: ProcessRequest) -> str:
    if req.video_path:
        if not Path(req.video_path).exists():
            raise HTTPException(404, f"video_path not found: {req.video_path}")
        return req.video_path
    if req.video_url:
        settings.tmp_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(req.video_url.split("?")[0]).suffix or ".mp4"
        tmp = tempfile.NamedTemporaryFile(
            delete=False, dir=settings.tmp_dir, suffix=suffix
        )
        with httpx.stream("GET", req.video_url, follow_redirects=True, timeout=120) as r:
            r.raise_for_status()
            for chunk in r.iter_bytes():
                tmp.write(chunk)
        tmp.close()
        return tmp.name
    raise HTTPException(400, "Provide either video_path or video_url")


@app.post("/process")
def process(req: ProcessRequest):
    video_path = _resolve_video(req)

    initial = {
        "video_path": video_path,
        "slug": req.slug,
        "title": req.title,
        "stream_uid": req.stream_uid,
        "customer_code": req.customer_code,
        # When given a remote URL, that same URL is the playable embed source.
        "video_url": req.video_url or "",
    }

    final_state = graph.invoke(
        initial,
        config={"run_name": f"lesson:{req.slug}"},
    )
    return final_state["lesson"]
