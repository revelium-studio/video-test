"""Node 7: assemble. Combine everything into the final `Lesson` JSON — the exact
shape the Next.js page consumes. Also writes a copy to tmp/<slug>.json so you can
inspect the result locally."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from ..config import settings
from ..models import Lesson, VideoMeta
from ..state import PipelineState


def assemble(state: PipelineState) -> PipelineState:
    lesson = Lesson(
        slug=state.get("slug", "lesson"),
        title=state.get("title", "Untitled lesson"),
        video=VideoMeta(
            stream_uid=state.get("stream_uid", ""),
            customer_code=state.get("customer_code", ""),
            url=state.get("video_url", ""),
        ),
        transcript=state.get("transcript", []),
        sections=state.get("sections", []),
        generated_at=datetime.now(timezone.utc).isoformat(),
    )

    payload = lesson.model_dump()
    # include the computed embed url for convenience on the frontend
    payload["video"]["embed_url"] = lesson.video.embed_url

    out_path = settings.tmp_dir / f"{lesson.slug}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False))

    return {"lesson": payload}
