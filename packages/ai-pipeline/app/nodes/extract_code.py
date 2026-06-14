"""Node 4: extract_code. GPT-4o vision looks at each sampled frame and pulls out
any source code / terminal commands shown on screen. We tag each snippet with the
frame's timestamp, then de-duplicate near-identical snippets from adjacent frames."""
from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from ..config import settings
from ..media import encode_image
from ..models import ExtractedSnippet
from ..state import PipelineState


def _vision_llm():
    """Pick the vision model. Claude vision works without OpenAI credits."""
    if settings.vision_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=settings.claude_model,
            api_key=settings.anthropic_api_key,
            temperature=0,
            max_tokens=2000,
        ).with_structured_output(ExtractedSnippet)

    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=settings.vision_model,
        api_key=settings.openai_api_key,
        temperature=0,
    ).with_structured_output(ExtractedSnippet)

SYSTEM = """You read a single frame from a coding screen-recording.
If the frame contains real source code or terminal commands, transcribe it
EXACTLY as shown (preserve indentation and symbols) and identify the language.
Set has_code=false for slides, talking-head shots, desktops, or anything without
actual code. Never invent code that isn't visible."""


def _normalize(code: str) -> str:
    return "\n".join(line.rstrip() for line in code.strip().splitlines())


def _dedupe(snippets: list[dict]) -> list[dict]:
    """Drop exact repeats and snippets fully contained in a longer kept one
    (handles code that grows line-by-line across consecutive frames)."""
    kept: list[dict] = []
    for snip in sorted(snippets, key=lambda s: len(s["code"]), reverse=True):
        norm = _normalize(snip["code"])
        if not norm:
            continue
        if any(norm in _normalize(k["code"]) for k in kept):
            continue
        kept.append(snip)
    kept.sort(key=lambda s: s["timestamp"])
    return kept


def extract_code(state: PipelineState) -> PipelineState:
    frames = state.get("frames", [])
    if not frames:
        return {"code_snippets": []}

    llm = _vision_llm()

    snippets: list[dict] = []
    for frame in frames:
        message = HumanMessage(
            content=[
                {"type": "text", "text": "Extract any code visible in this frame."},
                {"type": "image_url", "image_url": {"url": encode_image(frame["path"])}},
            ]
        )
        result: ExtractedSnippet = llm.invoke([SystemMessage(content=SYSTEM), message])
        if result.has_code and result.code.strip():
            snippets.append(
                {
                    "language": result.language or "text",
                    "code": result.code,
                    "timestamp": float(frame["timestamp"]),
                    "caption": result.description or None,
                }
            )

    return {"code_snippets": _dedupe(snippets)}
