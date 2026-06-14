import { revalidateTag } from "next/cache";
import { NextResponse } from "next/server";

import { lessonTag } from "@/lib/lessons";

/**
 * Called by the Trigger.dev job after a lesson is stored, to auto-publish it.
 * Refreshes just that lesson's cached data (ISR via cache tags).
 *
 * POST /api/revalidate   { "secret": "...", "slug": "..." }
 */
export async function POST(request: Request) {
  let body: { secret?: string; slug?: string };
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON" }, { status: 400 });
  }

  if (!body.secret || body.secret !== process.env.REVALIDATE_SECRET) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }
  if (!body.slug) {
    return NextResponse.json({ error: "Missing slug" }, { status: 400 });
  }

  revalidateTag(lessonTag(body.slug));
  return NextResponse.json({ revalidated: true, slug: body.slug });
}
