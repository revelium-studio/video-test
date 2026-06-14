"""Run the whole pipeline on a LOCAL video file, no server needed. Great for the
first test. Example:

    python run_local.py --video ~/Desktop/demo.mov --slug intro-to-x --title "Intro to X"

The result prints a summary and is saved to tmp/<slug>.json. If LangSmith env vars
are set, open https://smith.langchain.com to watch the run step by step."""
from __future__ import annotations

import argparse
import json

from app.config import settings
from app.graph import graph


def main():
    parser = argparse.ArgumentParser(description="Run the Neue Academy pipeline locally")
    parser.add_argument("--video", required=True, help="path to a local .mp4/.mov")
    parser.add_argument("--slug", default="test-lesson")
    parser.add_argument("--title", default="Test Lesson")
    parser.add_argument("--stream-uid", default="")
    parser.add_argument("--customer-code", default="")
    parser.add_argument("--video-url", default="", help="direct playable URL to embed on the page")
    args = parser.parse_args()

    if not settings.openai_api_key or not settings.anthropic_api_key:
        raise SystemExit(
            "Missing keys. Set ANTHROPIC_API_KEY and OPENAI_API_KEY in the repo-root .env"
        )

    print(f"Running pipeline on: {args.video}")
    print(f"LangSmith tracing: {settings.langchain_tracing} (project: {settings.langchain_project})\n")

    final_state = graph.invoke(
        {
            "video_path": args.video,
            "slug": args.slug,
            "title": args.title,
            "stream_uid": args.stream_uid,
            "customer_code": args.customer_code,
            "video_url": args.video_url,
        },
        config={"run_name": f"lesson:{args.slug}"},
    )

    lesson = final_state["lesson"]
    print("\n=== DONE ===")
    print(f"Title:       {lesson['title']}")
    print(f"Transcript:  {len(lesson['transcript'])} segments")
    print(f"Sections:    {len(lesson['sections'])}")
    for s in lesson["sections"]:
        print(
            f"  - {s['title']}  "
            f"({len(s['code_snippets'])} snippets, {len(s['quiz'])} quiz Qs)"
        )
    print(f"\nSaved to: {settings.tmp_dir / (args.slug + '.json')}")


if __name__ == "__main__":
    main()
