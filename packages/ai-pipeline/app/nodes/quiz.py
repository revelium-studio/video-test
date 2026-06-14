"""Node 6: quiz. For each section, Claude writes a small multiple-choice quiz
based on that section's content. Structured output guarantees clean MCQ data."""
from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..config import settings
from ..models import QuizResult
from ..state import PipelineState


def quiz(state: PipelineState) -> PipelineState:
    sections = state.get("sections", [])
    n = settings.questions_per_section

    system = (
        f"You write quiz questions to test understanding of a coding lesson section. "
        f"Create exactly {n} multiple-choice questions. Each has 4 plausible options, "
        f"exactly one correct (answer_index is 0-based), and a one-sentence explanation "
        f"of why it's correct. Base questions ONLY on the provided material."
    )

    llm = ChatAnthropic(
        model=settings.claude_model,
        api_key=settings.anthropic_api_key,
        temperature=0.3,
        max_tokens=2000,
    ).with_structured_output(QuizResult)

    updated: list[dict] = []
    for section in sections:
        material = (
            f"Title: {section['title']}\n\n"
            f"Explanation:\n{section['explanation_markdown']}\n\n"
            f"Transcript:\n{section.get('transcript_text', '')}"
        )
        try:
            result: QuizResult = llm.invoke(
                [SystemMessage(content=system), HumanMessage(content=material)]
            )
            section["quiz"] = [q.model_dump() for q in result.questions]
        except Exception:
            section["quiz"] = []
        updated.append(section)

    return {"sections": updated}
