# trigger (the conductor)

Trigger.dev v3 (TypeScript). No n8n, no Zapier. One task: `process-lesson`.

## What the task does
Triggered by the Cloudflare Worker when a video is ready:
1. Calls the LangGraph pipeline (`LANGGRAPH_API_URL/process`) → gets lesson JSON
2. Stores the JSON in KV via the Worker (`WORKER_URL/lessons/:slug`)
3. Calls `NEXT_PUBLIC_APP_URL/api/revalidate` → the page auto-publishes

If a step throws, Trigger.dev automatically retries the whole task (config in
`trigger.config.ts`).

## Setup
```bash
cd trigger
pnpm install              # (or at repo root)

# 1. Log in + connect your project
npx trigger.dev@latest login
# put your project ref in .env as TRIGGER_PROJECT_REF=proj_xxxx

# 2. Run the local dev worker (watches src/trigger, runs tasks)
pnpm dev
```

## Env vars this task needs (set in Trigger.dev dashboard for prod, .env for dev)
`LANGGRAPH_API_URL`, `WORKER_URL`, `INTERNAL_API_SECRET`,
`NEXT_PUBLIC_APP_URL`, `REVALIDATE_SECRET`, `TRIGGER_PROJECT_REF`.

## Deploy
```bash
npx trigger.dev@latest deploy
```

> Note: the task builds the Cloudflare Stream MP4 URL as
> `customer-<code>.cloudflarestream.com/<uid>/downloads/default.mp4`, which
> requires **downloads enabled** on the video (Stream setting / API).
