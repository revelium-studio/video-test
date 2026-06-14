"""Node 5: explain. First we assemble each section's raw material (its slice of
the transcript + the code snippets that appeared during it), then Claude writes a
clear markdown explanation per section."""
from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..config import settings
from ..state import PipelineState

SYSTEM = """You are writing the explanation for one section of a coding lesson.
Use ONLY the transcript and code provided. Write clear, well-structured markdown:
a short intro, then the key ideas with brief explanations. Reference the code
where relevant, but do NOT paste large code blocks (they are shown separately).
Keep it focused and concise. Do not invent facts not present in the material."""


def _slice_transcript(transcript: list[dict], start: float, end: float) -> str:
    parts = []
    for s in transcript:
        mid = (s["start"] + s["end"]) / 2 if s["end"] else s["start"]
        if start <= mid < end or (end == 0 and start == 0):
            parts.append(s["text"])
    return " ".join(parts).strip()


def _slice_code(snippets: list[dict], start: float, end: float) -> list[dict]:
    return [s for s in snippets if start <= s["timestamp"] < end]


def explain(state: PipelineState) -> PipelineState:
    bounds = state.get("section_bounds", [])
    transcript = state.get("transcript", [])
    code_snippets = state.get("code_snippets", [])

    # Fallback: if chunking produced nothing, make a single section spanning all.
    if not bounds:
        end = transcript[-1]["end"] if transcript else 0.0
        bounds = [{"title": state.get("title", "Lesson"), "start": 0.0, "end": end or 1e9}]

    llm = ChatAnthropic(
        model=settings.claude_model,
        api_key=settings.anthropic_api_key,
        temperature=0.2,
        max_tokens=1500,
    )

    sections: list[dict] = []
    for i, b in enumerate(bounds):
        start, end = float(b["start"]), float(b["end"])
        transcript_text = _slice_transcript(transcript, start, end)
        snippets = _slice_code(code_snippets, start, end)

        code_for_prompt = "\n\n".join(
            f"```{s['language']}\n{s['code']}\n```" for s in snippets
        ) or "(no code captured for this section)"

        user = (
            f"Section title: {b['title']}\n\n"
            f"Transcript:\n{transcript_text or '(no transcript)'}\n\n"
            f"Code shown during this section:\n{code_for_prompt}"
        )
        resp = llm.invoke([SystemMessage(content=SYSTEM), HumanMessage(content=user)])
        explanation = resp.content if isinstance(resp.content, str) else str(resp.content)

        sections.append(
            {
                "id": f"section-{i + 1}",
                "title": b["title"],
                "start": start,
                "end": end,
                "transcript_text": transcript_text,
                "explanation_markdown": explanation.strip(),
                "code_snippets": snippets,
                "quiz": [],
            }
        )

    return {"sections": sections}
