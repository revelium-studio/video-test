"""Apply ONLY the synthesize_code step to an already-generated lesson JSON, so we
can enrich code snippets without re-running transcription/vision. Reuses the exact
same node the graph uses. Usage:

    python augment_lesson.py --slug w6l5-p8
"""
from __future__ import annotations

import argparse
import json

from app.config import settings
from app.nodes.synthesize_code import synthesize_code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    args = parser.parse_args()

    path = settings.tmp_dir / f"{args.slug}.json"
    lesson = json.loads(path.read_text())

    before = sum(len(s.get("code_snippets", [])) for s in lesson["sections"])
    result = synthesize_code({"sections": lesson["sections"]})
    lesson["sections"] = result["sections"]
    after = sum(len(s.get("code_snippets", [])) for s in lesson["sections"])

    path.write_text(json.dumps(lesson, indent=2, ensure_ascii=False))
    print(f"Snippets: {before} -> {after}")
    for s in lesson["sections"]:
        print(f"  - {s['title']}: {len(s['code_snippets'])} snippet(s)")
    print(f"Saved: {path}")


if __name__ == "__main__":
    main()
