#!/usr/bin/env python3
"""Enrich website URLs with contacts, companyMeta, techStackSignals, and MX/SPF/DMARC scores."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _rapidapi import docs_url, request  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Website URL -> verified emails, socials, company meta, tech stack")
    parser.add_argument("url", nargs="+", help="One or more website URLs (each calls GET /v1/extract-contacts)")
    parser.add_argument("--max-pages", type=int, default=3, help="maxPages (default 3)")
    parser.add_argument("--no-verify", action="store_true", help="Set verifyEmails=false")
    args = parser.parse_args()
    rows = []
    for url in args.url:
        data = request(
            "contactVerifier",
            "GET",
            "/v1/extract-contacts",
            query={
                "url": url,
                "maxPages": args.max_pages,
                "verifyEmails": "false" if args.no_verify else "true",
            },
        )
        rows.append(data)
        meta = data.get("companyMeta") or {}
        emails = data.get("emails") or []
        print(f"== {data.get('domain') or url} ==")
        print(f"title: {meta.get('title')}")
        print(f"og:site_name: {meta.get('ogSiteName')}")
        print(f"techStackSignals: {', '.join(data.get('techStackSignals') or []) or '(none)'}")
        print(f"pages crawled: {data.get('pageCount')}")
        for ev in emails:
            print(
                f"  email {ev.get('email')}: {ev.get('deliverability')} "
                f"score={ev.get('confidenceScore')} mx={ev.get('hasMx')} "
                f"spf={ev.get('hasSpf')} dmarc={ev.get('hasDmarc')} "
                f"disposable={ev.get('isDisposable')} role={ev.get('isRoleBased')}"
            )
        print(f"phones: {data.get('phones')}")
        print(f"socials: {data.get('socials')}")
        print()
    if len(rows) > 1:
        Path("enrichment-results.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("Wrote enrichment-results.json", file=sys.stderr)
    print("API docs:", docs_url("contactVerifier"), file=sys.stderr)


if __name__ == "__main__":
    main()
