// Mirrors the Lesson shape produced by packages/ai-pipeline (app/models.py).

export interface TranscriptSegment {
  start: number;
  end: number;
  text: string;
}

export interface CodeSnippet {
  language: string;
  code: string;
  timestamp: number;
  caption?: string | null;
  /** Pre-highlighted HTML (added on the server with shiki). */
  html?: string;
}

export interface QuizQuestion {
  question: string;
  options: string[];
  answer_index: number;
  explanation: string;
}

export interface Section {
  id: string;
  title: string;
  start: number;
  end: number;
  transcript_text: string;
  explanation_markdown: string;
  code_snippets: CodeSnippet[];
  quiz: QuizQuestion[];
}

export interface VideoMeta {
  stream_uid: string;
  customer_code: string;
  embed_url?: string;
  /** Direct video file URL (e.g. R2/S3 .mp4/.mov) when not using Cloudflare Stream. */
  url?: string;
}

export interface Lesson {
  slug: string;
  title: string;
  video: VideoMeta;
  transcript: TranscriptSegment[];
  sections: Section[];
  generated_at: string;
}
