#!/usr/bin/env node
import { request, docsUrl } from "./_rapidapi.js";

const url = process.argv[2];
const asJson = process.argv.includes("--json");
const lang = (process.argv.find((a) => a.startsWith("--lang=")) || "--lang=en").slice(7);
if (!url) {
  console.error("Usage: node youtube-transcript-to-markdown.js <youtube-url-or-id> [--lang=en] [--json]");
  process.exit(1);
}

const data = await request("youtubeTranscript", "GET", "/v1/transcript", {
  query: { url, lang, timestamps: "true", srt: "false" },
});
if (asJson) {
  console.log(JSON.stringify(data, null, 2));
  process.exit(0);
}
const meta = data.metadata || {};
const segments = Array.isArray(data.segments) ? data.segments : [];
const bullets = segments.map((seg) => {
  const text = (seg.text || "").trim();
  return seg.start === undefined || seg.start === null ? `- ${text}` : `- [${seg.start}] ${text}`;
});
const markdown = [
  `# ${meta.title || "Untitled YouTube video"}`,
  "",
  `- Channel: ${meta.channelName || "Unknown channel"}`,
  `- URL: ${data.canonicalUrl || data.url || ""}`,
  `- Language: ${data.languageName || data.languageCode || ""}`,
  `- Words: ${data.wordCount ?? ""}`,
  "",
  "## Transcript",
  "",
  data.transcript || "",
  "",
  "## Timestamped segments",
  "",
  bullets.join("\n") || "_No segments returned._",
  "",
  "## LLM prompt",
  "",
  "Summarize this video for a busy professional. Return: (1) a 5-bullet executive summary, (2) key claims with timestamps, (3) quotable lines, (4) suggested follow-up questions.",
].join("\n");
console.log(markdown);
console.error("API docs:", docsUrl("youtubeTranscript"));
