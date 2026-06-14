import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { LessonView } from "@/components/lesson-view";
import { FIXTURE_SLUGS } from "@/lib/fixtures";
import { highlightLesson } from "@/lib/highlight";
import { getLesson } from "@/lib/lessons";

export function generateStaticParams() {
  return FIXTURE_SLUGS.map((slug) => ({ slug }));
}

export async function generateMetadata({
  params,
}: {
  params: { slug: string };
}): Promise<Metadata> {
  const lesson = await getLesson(params.slug);
  return { title: lesson ? `${lesson.title} | Neue Academy` : "Lesson not found" };
}

export default async function LessonPage({
  params,
}: {
  params: { slug: string };
}) {
  const raw = await getLesson(params.slug);
  if (!raw) notFound();

  // Pre-highlight code snippets server-side with shiki.
  const lesson = await highlightLesson(raw);

  return (
    <main className="container py-10">
      <header className="mb-6">
        <p className="text-sm font-medium text-muted-foreground">Lesson</p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight">{lesson.title}</h1>
      </header>

      <LessonView lesson={lesson} />
    </main>
  );
}
