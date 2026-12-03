import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const legacyHandler = require("../handler.cjs");

export default async function handler(request) {
  const url = new URL(request.url);
  const headers = Object.fromEntries(request.headers.entries());
  let body;
  if (request.method !== "GET" && request.method !== "HEAD") {
    const raw = await request.text();
    if (raw.length > 0) {
      const contentType = request.headers.get("content-type") || "";
      if (contentType.includes("application/x-www-form-urlencoded")) {
        body = Object.fromEntries(new URLSearchParams(raw));
      } else {
        try { body = JSON.parse(raw); }
        catch { return new Response(JSON.stringify({error:"invalid_json_body"}), {status:400,headers:{"content-type":"application/json","cache-control":"no-store"}}); }
      }
    }
  }
  const req = {
    method: request.method,
    url: url.pathname + url.search,
    headers,
    body
  };
  const responseHeaders = new Headers();
  const state = { statusCode: 200, body: "" };
  const res = {
    get statusCode() { return state.statusCode; },
    set statusCode(value) { state.statusCode = value; },
    setHeader(name, value) { responseHeaders.set(name, String(value)); },
    end(value = "") { state.body = value == null ? "" : String(value); }
  };
  await legacyHandler(req, res);
  if (!responseHeaders.has("content-type")) responseHeaders.set("content-type", "application/json; charset=utf-8");
  if (!responseHeaders.has("cache-control")) responseHeaders.set("cache-control", "no-store");
  return new Response(state.body || null, {status: state.statusCode, headers: responseHeaders});
}
