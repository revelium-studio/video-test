import type { Lesson } from "./types";

// Bundled sample lessons. These are imported (not read from disk) so they are
// always available in the deployed serverless bundle — the live demo renders
// even before the Worker/KV + pipeline stack is wired up. Real generated
// lessons (from packages/ai-pipeline) have this exact same shape.
import intro from "@/fixtures/intro.json";

export const FIXTURES: Record<string, Lesson> = {
  intro: intro as Lesson,
};

export const FIXTURE_SLUGS = Object.keys(FIXTURES);
