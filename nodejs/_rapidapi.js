/**
 * Shared RapidAPI helper — Node.js 18+ (built-in fetch, no dependencies).
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CONFIG_PATH = path.join(ROOT, "config", "rapidapi.json");

export function loadDotenv() {
  const envPath = path.join(ROOT, ".env");
  if (!fs.existsSync(envPath)) return;
  for (const line of fs.readFileSync(envPath, "utf8").split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#") || !trimmed.includes("=")) continue;
    const idx = trimmed.indexOf("=");
    const name = trimmed.slice(0, idx).trim();
    const value = trimmed.slice(idx + 1).trim().replace(/^['"]|['"]$/g, "");
    if (!(name in process.env)) process.env[name] = value;
  }
}

export function loadConfig() {
  return JSON.parse(fs.readFileSync(CONFIG_PATH, "utf8"));
}

export function ownerSlug(cfg = loadConfig()) {
  return process.env.RAPIDAPI_OWNER_SLUG || cfg.ownerSlug;
}

export function apiEntry(apiKey) {
  return loadConfig().apis[apiKey];
}

export function docsUrl(apiKey) {
  const cfg = loadConfig();
  return `https://rapidapi.com/${ownerSlug(cfg)}/api/${cfg.apis[apiKey].slug}`;
}

export function gatewayHost(apiKey) {
  return `${apiEntry(apiKey).slug}.p.rapidapi.com`;
}

export function requireKey() {
  const key = (process.env.RAPIDAPI_KEY || "").trim();
  if (!key || key === "YOUR_RAPIDAPI_KEY") {
    console.error(
      "Set RAPIDAPI_KEY in your environment or in a local .env file (see .env.example). Get a free key from the RapidAPI page linked in the README."
    );
    process.exit(1);
  }
  return key;
}

export async function request(apiKey, method, pathname, { query, body } = {}) {
  loadDotenv();
  const key = requireKey();
  const host = gatewayHost(apiKey);
  const url = new URL(`https://${host}${pathname}`);
  if (query) {
    for (const [k, v] of Object.entries(query)) {
      if (v !== undefined && v !== null) url.searchParams.set(k, String(v));
    }
  }
  const headers = {
    "X-RapidAPI-Key": key,
    "X-RapidAPI-Host": host,
    Accept: "application/json",
    "User-Agent": "toolman98-oss-examples/1.0",
  };
  const init = { method: method.toUpperCase(), headers };
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(body);
  }
  const res = await fetch(url, init);
  const text = await res.text();
  let payload = {};
  try {
    payload = text ? JSON.parse(text) : {};
  } catch {
    payload = { error: "Invalid JSON", message: text, status: res.status };
  }
  if (!res.ok) {
    payload.status = payload.status || res.status;
    console.error(JSON.stringify(payload, null, 2));
    process.exit(1);
  }
  return payload;
}
