import { logger, task } from "@trigger.dev/sdk/v3";

/**
 * The conductor. Triggered by the Cloudflare Worker once a video is ready.
 * Runs the pipeline in order; if any step throws, Trigger.dev retries the task
 * (see retry config in trigger.config.ts).
 *
 *   1. call the LangGraph pipeline  -> returns the lesson JSON
 *   2. store the lesson in KV (via the Worker)
 *   3. revalidate the Next.js page  -> auto-publish
 */

type ProcessLessonPayload = {
  streamUid: string;
  slug: string;
  title: string;
  customerCode: string;
};

function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) throw new Error(`Missing required env var: ${name}`);
  return value;
}

export const processLesson = task({
  id: "process-lesson",
  // The AI pipeline can take a while; give the run room to finish.
  maxDuration: 900, // seconds
  run: async (payload: ProcessLessonPayload) => {
    const { streamUid, slug, title, customerCode } = payload;
    logger.info("Starting lesson pipeline", { slug, streamUid });

    const langGraphUrl = requireEnv("LANGGRAPH_API_URL");
    const workerUrl = requireEnv("WORKER_URL");
    const internalSecret = requireEnv("INTERNAL_API_SECRET");
    const appUrl = requireEnv("NEXT_PUBLIC_APP_URL");
    const revalidateSecret = requireEnv("REVALIDATE_SECRET");

    // Cloudflare Stream MP4 (requires downloads enabled for the video).
    const videoUrl = `https://customer-${customerCode}.cloudflarestream.com/${streamUid}/downloads/default.mp4`;

    // --- 1. Run the AI pipeline ---
    logger.info("Calling LangGraph pipeline", { langGraphUrl });
    const pipelineRes = await fetch(`${langGraphUrl}/process`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        slug,
        title,
        video_url: videoUrl,
        stream_uid: streamUid,
        customer_code: customerCode,
      }),
    });
    if (!pipelineRes.ok) {
      throw new Error(`Pipeline failed: ${pipelineRes.status} ${await pipelineRes.text()}`);
    }
    const lesson = await pipelineRes.json();
    logger.info("Pipeline finished", {
      sections: Array.isArray((lesson as any).sections)
        ? (lesson as any).sections.length
        : 0,
    });

    // --- 2. Store the lesson JSON in KV (via the Worker) ---
    const storeRes = await fetch(`${workerUrl}/lessons/${encodeURIComponent(slug)}`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${internalSecret}`,
      },
      body: JSON.stringify(lesson),
    });
    if (!storeRes.ok) {
      throw new Error(`KV store failed: ${storeRes.status} ${await storeRes.text()}`);
    }
    logger.info("Lesson stored in KV", { slug });

    // --- 3. Revalidate the Next.js page (auto-publish) ---
    const revalidateRes = await fetch(`${appUrl}/api/revalidate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ secret: revalidateSecret, slug }),
    });
    if (!revalidateRes.ok) {
      // Non-fatal: the lesson is already stored; log and continue.
      logger.warn("Revalidate call failed", {
        status: revalidateRes.status,
        body: await revalidateRes.text(),
      });
    } else {
      logger.info("Page revalidated (published)", { slug });
    }

    return { slug, published: revalidateRes.ok };
  },
});
