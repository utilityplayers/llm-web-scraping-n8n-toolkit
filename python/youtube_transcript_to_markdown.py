#!/usr/bin/env python3
"""Fetch a YouTube transcript and print LLM-ready Markdown."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rapidapi import docs_url, request  # noqa: E402


def to_markdown(payload: dict) -> str:
    meta = payload.get("metadata") or {}
    title = meta.get("title") or "Untitled YouTube video"
    channel = meta.get("channelName") or "Unknown channel"
    url = payload.get("canonicalUrl") or payload.get("url") or ""
    lang = payload.get("languageName") or payload.get("languageCode") or ""
    transcript = payload.get("transcript") or ""
    segments = payload.get("segments") or []
    bullets = []
    for seg in segments:
        text = (seg.get("text") or "").strip()
        start = seg.get("start")
        bullets.append(f"- [{start}] {text}" if start is not None else f"- {text}")
    parts = [
        f"# {title}",
        "",
        f"- Channel: {channel}",
        f"- URL: {url}",
        f"- Language: {lang}",
        f"- Words: {payload.get('wordCount')}",
        f"- Segments: {payload.get('segmentCount')}",
        "",
        "## Transcript",
        "",
        transcript,
        "",
        "## Timestamped segments",
        "",
        "\n".join(bullets) if bullets else "_No segments returned._",
        "",
        "## LLM prompt",
        "",
        "Summarize this video for a busy professional. Return: (1) a 5-bullet executive summary, (2) key claims with timestamps, (3) quotable lines, (4) suggested follow-up questions.",
    ]
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="YouTube URL or video ID -> transcript Markdown")
    parser.add_argument("url", help="Watch URL, youtu.be, Shorts URL, or 11-character video ID")
    parser.add_argument("--lang", default="en", help="Preferred language code (default: en)")
    parser.add_argument("--srt", action="store_true", help="Also request an SRT string (includeSrt / srt=true)")
    parser.add_argument("--json", action="store_true", help="Print the raw JSON response instead of Markdown")
    args = parser.parse_args()
    query = {"url": args.url, "lang": args.lang, "timestamps": "true", "srt": "true" if args.srt else "false"}
    data = request("youtubeTranscript", "GET", "/v1/transcript", query=query)
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    print(to_markdown(data))
    print("\n---\nAPI docs:", docs_url("youtubeTranscript"), file=sys.stderr)


if __name__ == "__main__":
    main()
