"use client";

import * as React from "react";
import { Check, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import type { QuizQuestion } from "@/lib/types";
import { cn } from "@/lib/utils";

export function Quiz({ questions }: { questions: QuizQuestion[] }) {
  if (!questions.length) return null;
  return (
    <div className="mt-6 space-y-5 rounded-xl border bg-muted/30 p-5">
      <h4 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
        Check your understanding
      </h4>
      {questions.map((q, i) => (
        <QuizItem key={i} index={i} question={q} />
      ))}
    </div>
  );
}

function QuizItem({ index, question }: { index: number; question: QuizQuestion }) {
  const [selected, setSelected] = React.useState<number | null>(null);
  const answered = selected !== null;
  const correct = selected === question.answer_index;

  return (
    <div className="rounded-lg border bg-background p-4">
      <p className="mb-3 font-medium">
        {index + 1}. {question.question}
      </p>
      <div className="space-y-2">
        {question.options.map((opt, i) => {
          const isCorrect = i === question.answer_index;
          const isChosen = i === selected;
          return (
            <button
              key={i}
              disabled={answered}
              onClick={() => setSelected(i)}
              className={cn(
                "flex w-full items-center justify-between gap-2 rounded-md border px-3 py-2 text-left text-sm transition-colors",
                !answered && "hover:bg-accent",
                answered && isCorrect && "border-green-500 bg-green-500/10",
                answered && isChosen && !isCorrect && "border-red-500 bg-red-500/10",
                answered && !isCorrect && !isChosen && "opacity-60",
              )}
            >
              <span>{opt}</span>
              {answered && isCorrect ? (
                <Check className="h-4 w-4 shrink-0 text-green-600" />
              ) : null}
              {answered && isChosen && !isCorrect ? (
                <X className="h-4 w-4 shrink-0 text-red-600" />
              ) : null}
            </button>
          );
        })}
      </div>
      {answered ? (
        <div className="mt-3 space-y-2 text-sm">
          <p className={cn("font-medium", correct ? "text-green-600" : "text-red-600")}>
            {correct ? "Correct!" : "Not quite."}
          </p>
          <p className="text-muted-foreground">{question.explanation}</p>
          <Button variant="ghost" size="sm" onClick={() => setSelected(null)}>
            Try again
          </Button>
        </div>
      ) : null}
    </div>
  );
}
