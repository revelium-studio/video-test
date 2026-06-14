"""Pydantic models = the shape of our data. The final `Lesson` is what the
Next.js page renders, so this file is effectively the contract for the whole app."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    start: float  # seconds
    end: float
    text: str


class CodeSnippet(BaseModel):
    language: str = "text"
    code: str
    timestamp: float  # seconds into the video where it appeared
    caption: Optional[str] = None


class QuizQuestion(BaseModel):
    question: str
    options: List[str]
    answer_index: int = Field(..., description="0-based index of the correct option")
    explanation: str


class Section(BaseModel):
    id: str
    title: str
    start: float
    end: float
    transcript_text: str = ""
    explanation_markdown: str = ""
    code_snippets: List[CodeSnippet] = []
    quiz: List[QuizQuestion] = []


class VideoMeta(BaseModel):
    stream_uid: str = ""
    customer_code: str = ""
    url: str = ""  # direct playable file URL (R2/S3) when not using Cloudflare Stream

    @property
    def embed_url(self) -> str:
        if self.customer_code and self.stream_uid:
            return f"https://customer-{self.customer_code}.cloudflarestream.com/{self.stream_uid}/iframe"
        return ""


class Lesson(BaseModel):
    slug: str
    title: str
    video: VideoMeta
    transcript: List[TranscriptSegment] = []
    sections: List[Section] = []
    generated_at: str = ""


# ----- Structured-output helpers (what we ask the LLMs to return) -----

class SectionBoundary(BaseModel):
    title: str
    start: float = Field(..., description="start time in seconds")
    end: float = Field(..., description="end time in seconds")


class ChunkResult(BaseModel):
    sections: List[SectionBoundary]


class ExtractedSnippet(BaseModel):
    has_code: bool = Field(..., description="true only if real source code or terminal commands are visible")
    language: str = "text"
    code: str = ""
    description: str = ""


class QuizResult(BaseModel):
    questions: List[QuizQuestion]


class SynthesizedSnippet(BaseModel):
    language: str = Field("css", description="e.g. css, html, javascript, bash")
    code: str = Field(..., description="short, focused snippet illustrating the concept")
    caption: str = Field("", description="one short line: what this snippet shows")


class SynthesizedCode(BaseModel):
    snippets: List[SynthesizedSnippet] = Field(
        default_factory=list,
        description="0-3 snippets; empty if the section is purely conceptual",
    )
