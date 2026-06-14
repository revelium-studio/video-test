"use client";

import type { TranscriptSegment } from "@/lib/types";
import { cn, formatTime } from "@/lib/utils";

export function TranscriptTab({
  transcript,
  onSeek,
  activeTime,
}: {
  transcript: TranscriptSegment[];
  onSeek: (seconds: number) => void;
  activeTime?: number;
}) {
  if (!transcript.length) {
    return <p className="text-muted-foreground">No transcript available.</p>;
  }

  return (
    <div className="divide-y rounded-xl border">
      {transcript.map((seg, i) => {
        const isActive =
          activeTime !== undefined && activeTime >= seg.start && activeTime < seg.end;
        return (
          <button
            key={i}
            onClick={() => onSeek(seg.start)}
            className={cn(
              "flex w-full gap-4 px-4 py-2.5 text-left transition-colors hover:bg-accent",
              isActive && "bg-accent",
            )}
          >
            <span className="shrink-0 pt-0.5 font-mono text-xs text-muted-foreground">
              {formatTime(seg.start)}
            </span>
            <span className="text-sm leading-relaxed">{seg.text}</span>
          </button>
        );
      })}
    </div>
  );
}
