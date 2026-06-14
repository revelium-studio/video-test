"use client";

import * as React from "react";
import { Stream, type StreamPlayerApi } from "@cloudflare/stream-react";

import { GuideTab } from "@/components/guide-tab";
import { TranscriptTab } from "@/components/transcript-tab";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { Lesson } from "@/lib/types";

export function LessonView({ lesson }: { lesson: Lesson }) {
  const [tab, setTab] = React.useState("video");
  const [currentTime, setCurrentTime] = React.useState(0);
  const streamRef = React.useRef<StreamPlayerApi>();
  const videoRef = React.useRef<HTMLVideoElement>(null);

  // Clicking a transcript line / code timestamp jumps the player and shows it.
  const seek = React.useCallback((seconds: number) => {
    const stream = streamRef.current;
    if (stream) {
      stream.currentTime = seconds;
      stream.play?.();
    }
    const el = videoRef.current;
    if (el) {
      el.currentTime = seconds;
      void el.play?.();
    }
    setTab("video");
  }, []);

  const hasStream = Boolean(lesson.video?.stream_uid);
  const fileUrl = lesson.video?.url;
  const hasVideo = hasStream || Boolean(fileUrl);

  return (
    <Tabs value={tab} onValueChange={setTab} className="w-full">
      <TabsList>
        <TabsTrigger value="video">Video</TabsTrigger>
        <TabsTrigger value="transcript">Transcript</TabsTrigger>
        <TabsTrigger value="guide">Guide</TabsTrigger>
      </TabsList>

      {/* forceMount keeps the player alive across tabs, so seeking from the
          Transcript/Guide tabs works even before you switch back to Video. */}
      <TabsContent value="video" forceMount className="data-[state=inactive]:hidden">
        <div className="aspect-video w-full overflow-hidden rounded-xl border bg-black">
          {hasStream ? (
            <Stream
              controls
              src={lesson.video.stream_uid}
              streamRef={streamRef}
              onTimeUpdate={() => setCurrentTime(streamRef.current?.currentTime ?? 0)}
              className="h-full w-full"
            />
          ) : fileUrl ? (
            <video
              ref={videoRef}
              controls
              playsInline
              preload="metadata"
              src={fileUrl}
              onTimeUpdate={() => setCurrentTime(videoRef.current?.currentTime ?? 0)}
              className="h-full w-full"
            />
          ) : (
            <div className="flex h-full items-center justify-center text-sm text-zinc-400">
              No video attached yet (test data without a Cloudflare Stream UID).
            </div>
          )}
        </div>
      </TabsContent>

      <TabsContent value="transcript">
        <TranscriptTab
          transcript={lesson.transcript}
          onSeek={seek}
          activeTime={currentTime}
        />
      </TabsContent>

      <TabsContent value="guide">
        <GuideTab sections={lesson.sections} onSeek={seek} />
      </TabsContent>
    </Tabs>
  );
}
