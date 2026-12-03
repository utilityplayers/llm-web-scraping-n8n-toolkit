#!/usr/bin/env python3
"""Convert a web page to clean, LLM-ready Markdown."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rapidapi import docs_url, request  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="URL -> clean Markdown for RAG / LangChain")
    parser.add_argument("url", help="Public http(s) page URL")
    parser.add_argument("--no-links", action="store_true", help="Set includeLinks=false")
    parser.add_argument("--images", action="store_true", help="Set includeImages=true")
    parser.add_argument("--max-chars", type=int, default=50000, help="maxChars (200-200000, default 50000)")
    parser.add_argument("--metadata-only", action="store_true", help="Call GET /v1/metadata instead")
    parser.add_argument("--json", action="store_true", help="Print the raw JSON response")
    args = parser.parse_args()
    if args.metadata_only:
        data = request("webToMarkdown", "GET", "/v1/metadata", query={"url": args.url})
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    data = request(
        "webToMarkdown",
        "GET",
        "/v1/extract",
        query={
            "url": args.url,
            "includeLinks": "false" if args.no_links else "true",
            "includeImages": "true" if args.images else "false",
            "maxChars": args.max_chars,
        },
    )
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    md = data.get("markdown") or ""
    meta = data.get("metadata") or {}
    print(f"# {meta.get('title') or data.get('url') or 'Extracted page'}\n")
    print(f"- Source: {data.get('url')}")
    print(f"- Words: {data.get('wordCount')}  |  Estimated tokens: {data.get('estimatedTokens')}  |  Reading time: {data.get('readingTimeMinutes')} min")
    if data.get("truncated"):
        print("- Note: output was truncated at maxChars")
    print()
    print(md)
    print("\n---\nAPI docs:", docs_url("webToMarkdown"), file=sys.stderr)


if __name__ == "__main__":
    main()
