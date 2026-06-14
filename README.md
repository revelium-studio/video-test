# Neue Academy (test)

Automated e-learning: **upload a video once → get a complete interactive lesson page, with zero manual work.**

## What the final page looks like
A single page at `/lessons/[slug]` with three tabs:
1. **Video** — the lesson video (Cloudflare Stream embed)
2. **Transcript** — timestamped transcript; click a line to seek the video
3. **Guide** — AI-written breakdown: sections with explanations, code snippets
   pulled from the screen recording, and an MCQ quiz per section

## The flow
```
Upload video
  -> Cloudflare Stream encodes -> fires webhook
     -> Cloudflare Worker (worker/) catches it
        -> triggers Trigger.dev (trigger/) — the conductor
           -> calls LangGraph pipeline (packages/ai-pipeline/) — the brain
                Whisper -> Claude chunk -> GPT-4o vision -> Claude explain -> Claude quiz -> JSON
           -> stores lesson JSON in Cloudflare KV
           -> calls /api/revalidate so the page rebuilds
     -> Next.js page (apps/web/) shows the 3 tabs
```

## Repo layout
| Path | What it is | Stack |
|---|---|---|
| `apps/web/` | The lesson page | Next.js 14 App Router, deployed on Vercel |
| `packages/ai-pipeline/` | The AI pipeline (the brain) | Python, FastAPI, LangGraph, LangSmith |
| `trigger/` | The conductor | Trigger.dev v3 (TypeScript) |
| `worker/` | Webhook catcher | Cloudflare Worker (TypeScript, Wrangler) |

## Setup
1. `cp .env.example .env` and fill values (each var says when you need it).
2. Build order: ai-pipeline → worker → trigger → web. See each folder's README.

> Note: this test uses **Cloudflare KV** to store lessons (no CMS), and the
> AI pipeline runs **locally** first before deploying to RunPod.
