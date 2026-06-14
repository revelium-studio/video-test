/**
 * Verifies a Cloudflare Stream webhook.
 *
 * Cloudflare signs each webhook with the header:
 *   Webhook-Signature: time=<unix>,sig1=<hex hmac-sha256>
 * where the signed message is `<time>.<rawBody>` using your webhook secret.
 * See: https://developers.cloudflare.com/stream/manage-video-library/using-webhooks/
 */
export async function verifyCfWebhook(
  rawBody: string,
  signatureHeader: string | null,
  secret: string,
  maxAgeSeconds = 300,
): Promise<boolean> {
  if (!signatureHeader || !secret) return false;

  const parts = Object.fromEntries(
    signatureHeader.split(",").map((kv) => kv.split("=") as [string, string]),
  );
  const time = parts["time"];
  const sig = parts["sig1"];
  if (!time || !sig) return false;

  // Reject very old signatures (replay protection).
  const age = Math.abs(Date.now() / 1000 - Number(time));
  if (Number.isNaN(age) || age > maxAgeSeconds) return false;

  const expected = await hmacSha256Hex(secret, `${time}.${rawBody}`);
  return timingSafeEqual(expected, sig);
}

async function hmacSha256Hex(secret: string, message: string): Promise<string> {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(message));
  return [...new Uint8Array(mac)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let mismatch = 0;
  for (let i = 0; i < a.length; i++) mismatch |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return mismatch === 0;
}

/** Pull the Stream "customer code" out of a playback URL like
 * https://customer-<code>.cloudflarestream.com/<uid>/manifest/video.m3u8 */
export function customerCodeFromPlayback(url?: string): string {
  if (!url) return "";
  const m = url.match(/customer-([a-z0-9]+)\.cloudflarestream\.com/i);
  return m ? m[1] : "";
}
