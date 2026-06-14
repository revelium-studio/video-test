/**
 * Neue Academy - Cloudflare Worker
 *
 * Three jobs:
 *   POST /webhook        <- Cloudflare Stream calls this when a video is ready.
 *                           We verify the signature, then trigger Trigger.dev.
 *   PUT  /lessons/:slug  <- Trigger.dev calls this to store the finished lesson
 *                           JSON in KV (auth: Bearer INTERNAL_API_SECRET).
 *   GET  /lessons/:slug  <- The Next.js app reads the lesson JSON from KV.
 *
 * Keeping all KV access here means Cloudflare credentials never leave the edge.
 */
import { customerCodeFromPlayback, verifyCfWebhook } from "./cf-webhook";

export interface Env {
  LESSONS: KVNamespace;
  // secrets
  CF_WEBHOOK_SECRET: string;
  TRIGGER_SECRET_KEY: string;
  INTERNAL_API_SECRET: string;
  // vars
  TRIGGER_TASK_ID: string;
  TRIGGER_API_URL: string;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    const { pathname } = url;

    if (pathname === "/webhook" && request.method === "POST") {
      return handleWebhook(request, env);
    }

    const lessonMatch = pathname.match(/^\/lessons\/([^/]+)$/);
    if (lessonMatch) {
      const slug = decodeURIComponent(lessonMatch[1]);
      if (request.method === "GET") return getLesson(slug, env);
      if (request.method === "PUT") return putLesson(slug, request, env);
    }

    if (pathname === "/health") return json({ ok: true });

    return new Response("Not found", { status: 404 });
  },
} satisfies ExportedHandler<Env>;

async function handleWebhook(request: Request, env: Env): Promise<Response> {
  const rawBody = await request.text();
  const valid = await verifyCfWebhook(
    rawBody,
    request.headers.get("Webhook-Signature"),
    env.CF_WEBHOOK_SECRET,
  );
  if (!valid) return new Response("Invalid signature", { status: 401 });

  const event = JSON.parse(rawBody) as {
    uid?: string;
    readyToStream?: boolean;
    status?: { state?: string };
    meta?: { name?: string };
    playback?: { hls?: string; dash?: string };
  };

  // Only act when encoding is actually finished.
  const ready = event.readyToStream === true || event.status?.state === "ready";
  if (!ready || !event.uid) {
    return json({ ignored: true, reason: "not ready yet" });
  }

  const title = event.meta?.name ?? "Untitled lesson";
  const slug = slugify(title) || event.uid;
  const customerCode = customerCodeFromPlayback(event.playback?.hls);

  const runId = await triggerJob(env, {
    streamUid: event.uid,
    slug,
    title,
    customerCode,
  });

  return json({ triggered: true, runId, slug });
}

async function triggerJob(
  env: Env,
  payload: { streamUid: string; slug: string; title: string; customerCode: string },
): Promise<string | null> {
  const res = await fetch(
    `${env.TRIGGER_API_URL}/api/v1/tasks/${env.TRIGGER_TASK_ID}/trigger`,
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.TRIGGER_SECRET_KEY}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ payload }),
    },
  );

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Trigger.dev failed: ${res.status} ${text}`);
  }
  const data = (await res.json()) as { id?: string };
  return data.id ?? null;
}

async function getLesson(slug: string, env: Env): Promise<Response> {
  const value = await env.LESSONS.get(`lesson:${slug}`);
  if (!value) return new Response("Lesson not found", { status: 404 });
  return new Response(value, {
    headers: { "Content-Type": "application/json" },
  });
}

async function putLesson(slug: string, request: Request, env: Env): Promise<Response> {
  const auth = request.headers.get("Authorization");
  if (auth !== `Bearer ${env.INTERNAL_API_SECRET}`) {
    return new Response("Unauthorized", { status: 401 });
  }
  const body = await request.text();
  await env.LESSONS.put(`lesson:${slug}`, body);
  return json({ stored: true, slug });
}

function slugify(input: string): string {
  return input
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

function json(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
