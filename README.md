# LLM Web Scraping & n8n Toolkit

Open-source starters for turning public web pages and YouTube videos into **LLM-ready Markdown**, plus a **B2B lead-enrichment** workflow that returns verified emails, `companyMeta`, and `techStackSignals`.

This repository is the distribution companion to three live RapidAPI products (Cloudflare Workers backends). It ships runnable Python and Node.js scripts, cURL commands, **real (abridged) sample JSON**, and **three importable n8n workflows** — with **zero secrets**.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![n8n](https://img.shields.io/badge/n8n-workflow-orange.svg)](n8n/)
[![RapidAPI](https://img.shields.io/badge/RapidAPI-free%20tier-00B8A9.svg)](#get-your-free-rapidapi-key)

## APIs covered

| API | RapidAPI docs | Gateway host | Endpoints used here |
| --- | --- | --- | --- |
| YouTube Transcript & Metadata API | [docs](https://rapidapi.com/toolman98-toolman98-default/api/youtube-transcript-metadata-api) | `youtube-transcript-metadata-api.p.rapidapi.com` | `GET /v1/transcript`, `POST /v1/transcript`, `GET /v1/metadata` |
| Web to Markdown & LLM Content Extractor API | [docs](https://rapidapi.com/toolman98-toolman98-default/api/web-to-markdown-llm-content-extractor-api) | `web-to-markdown-llm-content-extractor-api.p.rapidapi.com` | `GET/POST /v1/extract`, `GET /v1/metadata`, `POST /v1/batch-extract` |
| Website Contact Extractor & Email Verifier API | [docs](https://rapidapi.com/toolman98-toolman98-default/api/website-contact-extractor-email-verifier-api) | `website-contact-extractor-email-verifier-api.p.rapidapi.com` | `GET/POST /v1/extract-contacts` |

Need domain WHOIS/RDAP, DNS, SEO audits, or standalone MX/SPF/DMARC verification? See the sister repo: [domain-seo-osint-api-examples](https://github.com/utilityplayers/domain-seo-osint-api-examples).

## Get your free RapidAPI key

1. Open one of the docs links above and subscribe to the **Basic (free)** plan.
2. Copy your `X-RapidAPI-Key` from the RapidAPI dashboard / Code Snippets panel.
3. `cp .env.example .env` and paste the key. **Never commit `.env`.**

```bash
export RAPIDAPI_KEY=YOUR_RAPIDAPI_KEY
```

### Updating RapidAPI Hub links (one-line replace)

All documentation URLs are built from a single field:

```jsonc
// config/rapidapi.json
"ownerSlug": "toolman98-toolman98-default"
```

The live Hub owner slug is `toolman98-toolman98-default`. Gateway hosts (`*.p.rapidapi.com`) already use the API slug only and do **not** include the owner. If the Hub path ever moves again, search-and-replace that single `ownerSlug` value. You can also override the owner at runtime with `RAPIDAPI_OWNER_SLUG`.

## Architecture

```mermaid
flowchart LR
  subgraph Clients
    PY[Python scripts]
    ND[Node.js scripts]
    N8[n8n workflows]
    CURL[cURL]
  end
  RAPID[RapidAPI Gateway<br/>X-RapidAPI-Key]
  subgraph Workers["Cloudflare Workers (origin)"]
    YT[YouTube Transcript API]
    MD[Web to Markdown API]
    CV[Contact + Tech Stack API]
  end
  LLM[Your LLM / RAG / CRM]
  PY --> RAPID
  ND --> RAPID
  N8 --> RAPID
  CURL --> RAPID
  RAPID --> YT
  RAPID --> MD
  RAPID --> CV
  YT --> LLM
  MD --> LLM
  CV --> LLM
```

## Quickstart

Python 3.9+ (standard library only) or Node.js 18+ (built-in `fetch`).

```bash
cp .env.example .env   # then paste RAPIDAPI_KEY

# YouTube video or Shorts -> clean Markdown + summarization prompt
python3 python/youtube_transcript_to_markdown.py dQw4w9WgXcQ
# or: node nodejs/youtube-transcript-to-markdown.js dQw4w9WgXcQ

# Any public page -> LLM-ready Markdown (RAG / LangChain / LlamaIndex)
python3 python/web_to_markdown.py https://example.com
# or: node nodejs/web-to-markdown.js https://example.com

# Website -> emails, socials, companyMeta, techStackSignals
python3 python/b2b_lead_enrichment.py https://apify.com
```

## Import the n8n workflows

Importable JSON lives in [`n8n/`](n8n/). These templates contain **no secrets** — only the placeholder `YOUR_RAPIDAPI_KEY`.

| File | What it does |
| --- | --- |
| [`n8n/youtube-transcript-to-llm-markdown.json`](n8n/youtube-transcript-to-llm-markdown.json) | Paste a YouTube / Shorts URL and get title, channel, full transcript, timestamped bullets, and a ready-made summarization prompt. |
| [`n8n/b2b-lead-enrichment-website-contacts-techstack.json`](n8n/b2b-lead-enrichment-website-contacts-techstack.json) | One URL per line → extracted emails / phones / socials, plus `companyMeta` and `techStackSignals`. Verification is zero-latency DNS/MX/SPF/DMARC (no SMTP port-25 ping). |
| [`n8n/competitor-youtube-channel-monitor-to-sheets.json`](n8n/competitor-youtube-channel-monitor-to-sheets.json) | Daily job: read a channel’s public YouTube RSS feed, pull transcripts, append to Google Sheets or Notion. No Google Cloud YouTube API key is required for the RSS step. |

In n8n: **Workflows → ⋯ → Import from File**. Open **Set Input**, replace `YOUR_RAPIDAPI_KEY`, then **Test workflow**. For the channel monitor, connect your own Sheets / Notion credentials (those nodes ship unconnected on purpose) and activate the schedule.

## Endpoint reference (do not guess)

Query and body parameters below are taken from the production OpenAPI 3.0.3 documents. Protected routes require `X-RapidAPI-Key` and `X-RapidAPI-Host` when you call the RapidAPI gateway.

### YouTube Transcript & Metadata API

| Method | Path | Parameters |
| --- | --- | --- |
| `GET` | `/v1/transcript` | **Required** `url` (watch URL, `youtu.be`, Shorts, embed, or 11-character video ID). Optional `lang` (default `en`), `timestamps` (default `true`), `srt` (default `false`). |
| `POST` | `/v1/transcript` | JSON body: `url`, optional `preferredLanguages` (array), `includeTimestamps` (default `true`), `includeSrt` (default `false`), `includeMetadata` (default `true`). |
| `GET` | `/v1/metadata` | **Required** `url`. Metadata only; captions are not required. |

Successful `GET /v1/transcript` fields include `success`, `videoId`, `url`, `canonicalUrl`, `languageCode`, `languageName`, `isAutoGenerated`, `source`, `cached`, `wordCount`, `segmentCount`, `transcript`, `segments[]` (`start`, `duration`, `text`), optional `srt`, and `metadata` (`title`, `channelName`, `channelId`, `durationSeconds`, `viewCount`, `publishDate`, `description`, `thumbnailUrl`, `isShort`, `keywords`, `availableLanguages[]`).

### Web to Markdown & LLM Content Extractor API

| Method | Path | Parameters |
| --- | --- | --- |
| `GET` | `/v1/extract` | **Required** `url`. Optional `includeLinks` (default `true`), `includeImages` (default `false`), `maxChars` (default `50000`, min `200`, max `200000`). |
| `POST` | `/v1/extract` | Same fields as a JSON body. |
| `GET` | `/v1/metadata` | **Required** `url`. Title, description, canonical, Open Graph, Twitter Card, JSON-LD, favicon, RSS. |
| `POST` | `/v1/batch-extract` | **Required** `urls` (array, **maximum 5**). Optional `includeLinks`, `includeImages`, `maxChars`. Response: `success`, `count`, `succeeded`, `failed`, `results[]`. |

A successful extract includes `markdown`, `wordCount`, `characterCount`, `estimatedTokens`, `readingTimeMinutes`, `truncated`, `metadata`, and `links`.

### Website Contact Extractor & Email Verifier API

| Method | Path | Parameters |
| --- | --- | --- |
| `GET` | `/v1/extract-contacts` | **Required** `url`. Optional `maxPages` (default `3`), `verifyEmails` (default `true`). |
| `POST` | `/v1/extract-contacts` | Same fields as a JSON body. |

The extract response includes `companyMeta` (`title`, `description`, `ogSiteName`), `techStackSignals` (string array, e.g. Shopify, HubSpot, Next.js), `emails[]` (each an `EmailVerification` object with `syntaxValid`, `isFreeProvider`, `isDisposable`, `isRoleBased`, `hasMx`, `mxRecords`, `hasSpf`, `hasDmarc`, `deliverability` = `deliverable` \| `risky` \| `undeliverable`, `confidenceScore` 0–100, `reasons`), plus `phones`, `socials[]` (`network`, `url`), `crawledPages`, `contactPages`, and `pageCount`.

Email scoring is **zero-latency DNS/MX/SPF/DMARC and role/disposable risk** — domain mail readiness, not a slow SMTP port-25 ping.

`GET /health` and `GET /openapi.json` are public on the origin Workers and do not require a key.

## Sample responses

Abridged JSON from the **2026-12-03 (Asia/Shanghai)** production smoke tests is in [`examples/`](examples/). Full transcripts and some nested arrays are omitted from the public samples on purpose (copyright / brevity). Field names match the live API.

- [`examples/youtube-transcript-sample.json`](examples/youtube-transcript-sample.json) — `dQw4w9WgXcQ`, 487 words / 61 segments, source `direct/ANDROID/20.10.38`.
- [`examples/web-to-markdown-sample.json`](examples/web-to-markdown-sample.json) — `example.com`, 25 words, 40 estimated tokens.
- [`examples/contact-extract-sample.json`](examples/contact-extract-sample.json) — `companyMeta` + `techStackSignals` plus a representative `EmailVerification` (`hello@apify.com` scored `risky` / 80 in the smoke test).

## Safety

- This repo never contains API keys, Cloudflare `PROXY_SECRET` values, or Apify tokens.
- Call the **RapidAPI gateway**, not the origin Worker, from these starters. The Workers authenticate RapidAPI via a proxy secret that is not used in client examples.
- Keep keys in environment variables or n8n credentials. If you republish a customized n8n export, strip keys first.

## License

MIT. See [LICENSE](LICENSE).
