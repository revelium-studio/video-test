import "server-only";

import { codeToHtml } from "shiki";

import type { Lesson } from "./types";

/**
 * Pre-highlights every extracted code snippet to HTML on the server using shiki.
 * We do this server-side so the client just renders ready-made HTML (no heavy
 * highlighter shipped to the browser).
 */
export async function highlightLesson(lesson: Lesson): Promise<Lesson> {
  const sections = await Promise.all(
    lesson.sections.map(async (section) => ({
      ...section,
      code_snippets: await Promise.all(
        section.code_snippets.map(async (snippet) => ({
          ...snippet,
          html: await safeHighlight(snippet.code, snippet.language),
        })),
      ),
    })),
  );
  return { ...lesson, sections };
}

async function safeHighlight(code: string, lang: string): Promise<string> {
  try {
    return await codeToHtml(code, {
      lang: lang || "text",
      theme: "github-dark",
    });
  } catch {
    // Unknown language -> fall back to plain text highlighting.
    return await codeToHtml(code, { lang: "text", theme: "github-dark" });
  }
}
