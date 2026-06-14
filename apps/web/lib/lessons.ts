import "server-only";

import { FIXTURES } from "./fixtures";
import type { Lesson } from "./types";

const WORKER_URL = process.env.WORKER_URL;

/**
 * Loads a lesson. Resolution order:
 *   1. LOCAL_LESSONS_DIR  — read the pipeline's tmp/<slug>.json from disk (dev).
 *   2. WORKER_URL         — the Cloudflare Worker / KV gateway (production).
 *   3. bundled fixtures   — sample lessons so the live demo always renders.
 *
 * `next: { tags: [...] }` lets /api/revalidate refresh just this lesson (ISR).
 */
export async function getLesson(slug: string): Promise<Lesson | null> {
  const localDir = process.env.LOCAL_LESSONS_DIR;
  if (localDir) {
    const local = await readLocalLesson(localDir, slug);
    if (local) return local;
  }

  // Only hit the Worker when a real (non-localhost) URL is configured.
  if (WORKER_URL && !WORKER_URL.includes("localhost")) {
    try {
      const res = await fetch(`${WORKER_URL}/lessons/${encodeURIComponent(slug)}`, {
        next: { tags: [lessonTag(slug)] },
      });
      if (res.status === 404) return FIXTURES[slug] ?? null;
      if (res.ok) return (await res.json()) as Lesson;
    } catch {
      // fall through to bundled fixtures
    }
  }

  return FIXTURES[slug] ?? null;
}

export function lessonTag(slug: string): string {
  return `lesson:${slug}`;
}

async function readLocalLesson(dir: string, slug: string): Promise<Lesson | null> {
  const { readFile } = await import("node:fs/promises");
  const { join, isAbsolute } = await import("node:path");
  const base = isAbsolute(dir) ? dir : join(process.cwd(), dir);
  try {
    const raw = await readFile(join(base, `${slug}.json`), "utf-8");
    return JSON.parse(raw) as Lesson;
  } catch {
    return null;
  }
}
