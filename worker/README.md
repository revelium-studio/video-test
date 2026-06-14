# worker (webhook catcher + KV gateway)

Cloudflare Worker (TypeScript + Wrangler). Runs on Cloudflare's edge.

## Routes
| Method | Path | Who calls it | What it does |
|---|---|---|---|
| POST | `/webhook` | Cloudflare Stream | verify signature → trigger Trigger.dev |
| PUT | `/lessons/:slug` | Trigger.dev | store lesson JSON in KV (Bearer `INTERNAL_API_SECRET`) |
| GET | `/lessons/:slug` | Next.js app | read lesson JSON from KV |
| GET | `/health` | you | sanity check |

All Cloudflare KV access is centralized here, so KV credentials never leave the edge.

## Setup
```bash
cd worker
pnpm install                 # (or run `pnpm install` at the repo root)

# 1. Create the KV namespace and paste the id into wrangler.toml
npx wrangler kv namespace create LESSONS

# 2. Local dev secrets
cp .dev.vars.example .dev.vars   # then fill in values

# 3. Run locally
pnpm dev                      # http://localhost:8787
curl localhost:8787/health
```

## Deploy
```bash
# set production secrets (stored encrypted by Cloudflare)
npx wrangler secret put CF_WEBHOOK_SECRET
npx wrangler secret put TRIGGER_SECRET_KEY
npx wrangler secret put INTERNAL_API_SECRET

pnpm deploy
```
Then point your Cloudflare Stream webhook at `https://<your-worker>.workers.dev/webhook`.
