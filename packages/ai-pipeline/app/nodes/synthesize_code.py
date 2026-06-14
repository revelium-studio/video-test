"""Node: synthesize_code. Many lessons (e.g. Webflow / no-code / design tutorials)
demonstrate concepts through a visual editor rather than by typing source code, so
the vision OCR step finds little or no literal code. This node reconstructs the
*illustrative* code a section is teaching (the CSS/HTML/values the narrator applies)
from the transcript + explanation, so the guide always has helpful code to read.

It ENRICHES each section's code_snippets — real OCR'd snippets are kept; synthesized
ones are appended and clearly captioned. Purely conceptual sections get none."""
from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..config import settings
from ..models import SynthesizedCode
from ..state import PipelineState

SYSTEM = """You produce short, accurate code snippets that illustrate what ONE
section of a coding/design lesson teaches, so a learner can SEE the code behind it.

Rules:
- Use ONLY techniques, properties, and values actually mentioned in the material.
- Prefer the real CSS/HTML the narrator applies (e.g. position: sticky; bottom: 0;
  height: 100vh; negative margins/padding). Keep each snippet minimal and focused.
- Return 0 to 3 snippets. Return ZERO if the section is purely conceptual
  (intros, recaps, performance talk) with no concrete code to show.
- Never invent APIs, selectors, or values that aren't implied by the material.
- Each snippet needs a one-line caption describing what it shows."""


def _synthesize_for_section(llm, section: dict) -> list[dict]:
    material = (
        f"Section title: {section.get('title', '')}\n\n"
        f"Explanation:\n{section.get('explanation_markdown', '')}\n\n"
        f"Transcript:\n{section.get('transcript_text', '')}"
    )
    try:
        result: SynthesizedCode = llm.invoke(
            [SystemMessage(content=SYSTEM), HumanMessage(content=material)]
        )
    except Exception:
        return []

    out: list[dict] = []
    for s in result.snippets:
        code = (s.code or "").strip()
        if not code:
            continue
        out.append(
            {
                "language": s.language or "css",
                "code": code,
                "timestamp": float(section.get("start", 0.0)),
                "caption": s.caption or None,
            }
        )
    return out


def synthesize_code(state: PipelineState) -> PipelineState:
    sections = state.get("sections", [])
    if not sections:
        return {}

    llm = ChatAnthropic(
        model=settings.claude_model,
        api_key=settings.anthropic_api_key,
        temperature=0.1,
        max_tokens=1500,
    ).with_structured_output(SynthesizedCode)

    updated: list[dict] = []
    for section in sections:
        existing = section.get("code_snippets", [])
        synthesized = _synthesize_for_section(llm, section)

        # De-dupe: skip a synthesized snippet whose code already exists.
        seen = {s["code"].strip() for s in existing}
        for s in synthesized:
            if s["code"].strip() not in seen:
                existing.append(s)
                seen.add(s["code"].strip())

        section["code_snippets"] = existing
        updated.append(section)

    return {"sections": updated}
