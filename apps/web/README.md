# web (the lesson page)

Next.js 14 App Router, deployed on Vercel.

## Pages
- `/lessons/[slug]` — the 3-tab lesson page:
  - **Video** — Cloudflare Stream embed (persistent player)
  - **Transcript** — timestamped lines; click one to seek the video
  - **Guide** — AI sections: markdown explanation + shiki-highlighted code + MCQ quiz
- `/api/revalidate` — the pipeline calls this to auto-publish (ISR via cache tags)

## Data flow
`getLesson(slug)` reads the lesson JSON from the **Worker** (`WORKER_URL`), which
reads Cloudflare KV. For local preview before the stack is wired, set
`LOCAL_LESSONS_DIR` to read a JSON file directly.

## Setup
```bash
cd apps/web
cp .env.local.example .env.local   # fill values

# Preview with sample data (no backend needed):
echo 'LOCAL_LESSONS_DIR=fixtures' >> .env.local
pnpm dev   # open http://localhost:3000/lessons/intro
```

## Env vars
`WORKER_URL`, `REVALIDATE_SECRET`, `NEXT_PUBLIC_APP_URL`, and optionally
`LOCAL_LESSONS_DIR` (dev preview only).

## Code highlighting
Extracted code snippets are highlighted on the server with **shiki**
(`lib/highlight.ts`) and rendered as ready-made HTML — no highlighter ships to
the browser.
