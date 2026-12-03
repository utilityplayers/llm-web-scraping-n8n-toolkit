#!/usr/bin/env node
import { request, docsUrl } from "./_rapidapi.js";

const url = process.argv[2];
const asJson = process.argv.includes("--json");
const metadataOnly = process.argv.includes("--metadata-only");
if (!url) {
  console.error("Usage: node web-to-markdown.js <url> [--metadata-only] [--json]");
  process.exit(1);
}
if (metadataOnly) {
  const data = await request("webToMarkdown", "GET", "/v1/metadata", { query: { url } });
  console.log(JSON.stringify(data, null, 2));
  process.exit(0);
}
const data = await request("webToMarkdown", "GET", "/v1/extract", {
  query: { url, includeLinks: "true", includeImages: "false", maxChars: "50000" },
});
if (asJson) {
  console.log(JSON.stringify(data, null, 2));
  process.exit(0);
}
const meta = data.metadata || {};
console.log(`# ${meta.title || data.url || "Extracted page"}\n`);
console.log(`- Source: ${data.url}`);
console.log(`- Words: ${data.wordCount}  |  Estimated tokens: ${data.estimatedTokens}  |  Reading time: ${data.readingTimeMinutes} min\n`);
console.log(data.markdown || "");
console.error("API docs:", docsUrl("webToMarkdown"));
