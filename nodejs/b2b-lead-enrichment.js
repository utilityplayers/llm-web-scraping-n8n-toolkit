#!/usr/bin/env node
import { request, docsUrl } from "./_rapidapi.js";

const urls = process.argv.slice(2).filter((a) => !a.startsWith("--"));
if (!urls.length) {
  console.error("Usage: node b2b-lead-enrichment.js <url> [url...]");
  process.exit(1);
}
for (const url of urls) {
  const data = await request("contactVerifier", "GET", "/v1/extract-contacts", {
    query: { url, maxPages: "3", verifyEmails: "true" },
  });
  const meta = data.companyMeta || {};
  console.log(`== ${data.domain || url} ==`);
  console.log(`title: ${meta.title || ""}`);
  console.log(`og:site_name: ${meta.ogSiteName || ""}`);
  console.log(`techStackSignals: ${(data.techStackSignals || []).join(", ") || "(none)"}`);
  console.log(`pages crawled: ${data.pageCount}`);
  for (const ev of data.emails || []) {
    console.log(
      `  email ${ev.email}: ${ev.deliverability} score=${ev.confidenceScore} mx=${ev.hasMx} spf=${ev.hasSpf} dmarc=${ev.hasDmarc} disposable=${ev.isDisposable} role=${ev.isRoleBased}`
    );
  }
  console.log("phones:", data.phones);
  console.log("socials:", data.socials);
  console.log("");
}
console.error("API docs:", docsUrl("contactVerifier"));
