import Link from "next/link";

import { FIXTURES, FIXTURE_SLUGS } from "@/lib/fixtures";

export default function Home() {
  return (
    <main className="container py-20">
      <h1 className="text-4xl font-bold tracking-tight">Neue Academy</h1>
      <p className="mt-3 max-w-xl text-muted-foreground">
        Upload a video once, get a complete interactive lesson page — video,
        timestamped transcript, and an AI-written guide with code snippets and
        quizzes. All generated automatically.
      </p>

      <h2 className="mt-10 text-sm font-medium uppercase tracking-wide text-muted-foreground">
        Lessons
      </h2>
      <ul className="mt-3 space-y-2">
        {FIXTURE_SLUGS.map((slug) => (
          <li key={slug}>
            <Link
              href={`/lessons/${slug}`}
              className="text-lg text-primary underline underline-offset-4"
            >
              {FIXTURES[slug].title}
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
