"""Node 3: chunk. Claude reads the timestamped transcript and splits it into
2-6 logical sections (start/end in seconds). Uses structured output so we get
clean data instead of free text."""
from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..config import settings
from ..models import ChunkResult
from ..state import PipelineState

SYSTEM = """You are structuring a coding lesson transcript into sections.
Split it into 2-6 logical sections that follow the natural topics of the lesson.
Each section needs a short descriptive title and accurate start/end times (in
seconds) that cover the transcript without gaps or overlaps. The first section
starts at 0. The last section ends at the final segment's end time."""


def _format_transcript(segments: list[dict]) -> str:
    lines = []
    for s in segments:
        lines.append(f"[{s['start']:.1f}-{s['end']:.1f}] {s['text']}")
    return "\n".join(lines)


def chunk(state: PipelineState) -> PipelineState:
    transcript = state.get("transcript", [])
    if not transcript:
        return {"section_bounds": []}

    llm = ChatAnthropic(
        model=settings.claude_model,
        api_key=settings.anthropic_api_key,
        temperature=0,
        max_tokens=2000,
    ).with_structured_output(ChunkResult)

    result: ChunkResult = llm.invoke(
        [
            SystemMessage(content=SYSTEM),
            HumanMessage(content=_format_transcript(transcript)),
        ]
    )

    return {"section_bounds": [b.model_dump() for b in result.sections]}
