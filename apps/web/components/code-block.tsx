"use client";

import * as React from "react";
import { Check, Copy } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { CodeSnippet } from "@/lib/types";
import { formatTime } from "@/lib/utils";

export function CodeBlock({
  snippet,
  onSeek,
}: {
  snippet: CodeSnippet;
  onSeek?: (seconds: number) => void;
}) {
  const [copied, setCopied] = React.useState(false);

  async function copy() {
    await navigator.clipboard.writeText(snippet.code);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <div className="overflow-hidden rounded-lg border bg-[#24292e]">
      <div className="flex items-center justify-between gap-2 border-b border-white/10 px-3 py-2">
        <div className="flex items-center gap-2">
          <Badge className="border-white/15 bg-white/10 text-zinc-200">
            {snippet.language || "text"}
          </Badge>
          {snippet.caption ? (
            <span className="truncate text-xs text-zinc-400">{snippet.caption}</span>
          ) : null}
        </div>
        <div className="flex items-center gap-1">
          {onSeek ? (
            <Button
              variant="ghost"
              size="sm"
              className="h-7 px-2 text-xs text-zinc-300 hover:bg-white/10 hover:text-white"
              onClick={() => onSeek(snippet.timestamp)}
            >
              @ {formatTime(snippet.timestamp)}
            </Button>
          ) : null}
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7 text-zinc-300 hover:bg-white/10 hover:text-white"
            onClick={copy}
            aria-label="Copy code"
          >
            {copied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          </Button>
        </div>
      </div>
      {snippet.html ? (
        <div dangerouslySetInnerHTML={{ __html: snippet.html }} />
      ) : (
        <pre className="overflow-x-auto p-4 text-sm text-zinc-100">
          <code>{snippet.code}</code>
        </pre>
      )}
    </div>
  );
}
