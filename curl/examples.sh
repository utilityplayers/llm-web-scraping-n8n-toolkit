#!/usr/bin/env bash
# cURL examples for the LLM / n8n toolkit APIs.
# Usage:
#   export RAPIDAPI_KEY=YOUR_RAPIDAPI_KEY
#   ./curl/examples.sh
set -euo pipefail

if [[ -z "${RAPIDAPI_KEY:-}" || "${RAPIDAPI_KEY}" == "YOUR_RAPIDAPI_KEY" ]]; then
  echo "Set RAPIDAPI_KEY first (see .env.example)." >&2
  exit 1
fi

YT_HOST="youtube-transcript-metadata-api.p.rapidapi.com"
MD_HOST="web-to-markdown-llm-content-extractor-api.p.rapidapi.com"
CV_HOST="website-contact-extractor-email-verifier-api.p.rapidapi.com"

echo "== GET /v1/transcript (YouTube) =="
curl -sS "https://${YT_HOST}/v1/transcript?url=dQw4w9WgXcQ&lang=en&timestamps=true&srt=false" \
  -H "X-RapidAPI-Key: ${RAPIDAPI_KEY}" \
  -H "X-RapidAPI-Host: ${YT_HOST}" | python3 -m json.tool | head -n 40

echo
echo "== GET /v1/extract (Web to Markdown) =="
curl -sS "https://${MD_HOST}/v1/extract?url=https%3A%2F%2Fexample.com&includeLinks=true&includeImages=false&maxChars=50000" \
  -H "X-RapidAPI-Key: ${RAPIDAPI_KEY}" \
  -H "X-RapidAPI-Host: ${MD_HOST}" | python3 -m json.tool | head -n 40

echo
echo "== POST /v1/batch-extract (up to 5 URLs) =="
curl -sS -X POST "https://${MD_HOST}/v1/batch-extract" \
  -H "X-RapidAPI-Key: ${RAPIDAPI_KEY}" \
  -H "X-RapidAPI-Host: ${MD_HOST}" \
  -H "Content-Type: application/json" \
  -d '{"urls":["https://example.com","https://www.cloudflare.com"],"includeLinks":true,"maxChars":20000}' | python3 -m json.tool | head -n 40

echo
echo "== GET /v1/extract-contacts (companyMeta + techStackSignals + verified emails) =="
curl -sS "https://${CV_HOST}/v1/extract-contacts?url=https%3A%2F%2Fapify.com&maxPages=3&verifyEmails=true" \
  -H "X-RapidAPI-Key: ${RAPIDAPI_KEY}" \
  -H "X-RapidAPI-Host: ${CV_HOST}" | python3 -m json.tool | head -n 60
