"use client";

import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { CodeBlock } from "@/components/code-block";
import { Quiz } from "@/components/quiz";
import type { Section } from "@/lib/types";

export function GuideTab({
  sections,
  onSeek,
}: {
  sections: Section[];
  onSeek: (seconds: number) => void;
}) {
  if (!sections.length) {
    return <p className="text-muted-foreground">No guide generated yet.</p>;
  }

  return (
    <div className="space-y-12">
      {sections.map((section, idx) => (
        <section key={section.id} className="scroll-mt-20">
          <div className="mb-4 flex items-baseline gap-3">
            <span className="text-sm font-semibold text-muted-foreground">
              {String(idx + 1).padStart(2, "0")}
            </span>
            <h2 className="text-2xl font-semibold tracking-tight">{section.title}</h2>
          </div>

          <div className="prose-neue max-w-none space-y-4 text-[15px] leading-7">
            <Markdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
              {section.explanation_markdown}
            </Markdown>
          </div>

          {section.code_snippets.length > 0 ? (
            <div className="mt-5 space-y-4">
              {section.code_snippets.map((snippet, i) => (
                <CodeBlock key={i} snippet={snippet} onSeek={onSeek} />
              ))}
            </div>
          ) : null}

          <Quiz questions={section.quiz} />
        </section>
      ))}
    </div>
  );
}

const markdownComponents = {
  h1: (props: any) => <h3 className="mt-6 text-xl font-semibold" {...props} />,
  h2: (props: any) => <h3 className="mt-6 text-lg font-semibold" {...props} />,
  h3: (props: any) => <h4 className="mt-4 font-semibold" {...props} />,
  p: (props: any) => <p {...props} />,
  ul: (props: any) => <ul className="list-disc space-y-1 pl-6" {...props} />,
  ol: (props: any) => <ol className="list-decimal space-y-1 pl-6" {...props} />,
  a: (props: any) => <a className="text-primary underline" {...props} />,
  code: (props: any) => (
    <code
      className="rounded bg-muted px-1.5 py-0.5 font-mono text-[0.85em]"
      {...props}
    />
  ),
  pre: (props: any) => (
    <pre className="overflow-x-auto rounded-lg bg-muted p-4 text-sm" {...props} />
  ),
};
