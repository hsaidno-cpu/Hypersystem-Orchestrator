import { createClient } from "npm:@supabase/supabase-js@2.57.0";

const NOTION_VERSION = Deno.env.get("NOTION_API_VERSION") ?? "2025-09-03";
const MAX_PAGES = 1000;
const MAX_BLOCKS = 20000;
const MAX_BODY_CHARS = 150000;

const SOURCES = {
  resources: { key: "notion-atlas-resources", dataSource: "42499868-397f-8129-9a3b-000b40a29c98", table: "hso_atlas_resources" },
  conversations: { key: "notion-atlas-conversations", dataSource: "42499868-397f-8135-a82b-000ba81786f1", table: "hso_atlas_conversation_captures" },
  relationships: { key: "notion-atlas-relationships", dataSource: "42499868-397f-818b-bab0-000b08842f74", table: "hso_atlas_relationships" },
};

function response(body: unknown, status = 200) {
  return Response.json(body, { status, headers: { "cache-control": "no-store" } });
}
function constantTimeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}
function stableStringify(value: unknown): string {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return "[" + value.map(stableStringify).join(",") + "]";
  const obj = value as Record<string, unknown>;
  return "{" + Object.keys(obj).sort().map(k => JSON.stringify(k) + ":" + stableStringify(obj[k])).join(",") + "}";
}
async function sha256(value: unknown): Promise<string> {
  const bytes = new TextEncoder().encode(typeof value === "string" ? value : stableStringify(value));
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(hash)].map(b => b.toString(16).padStart(2, "0")).join("");
}
function textValue(value: any): string | null {
  if (value == null) return null;
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(x => x?.plain_text ?? x?.text?.content ?? "").join("");
  if (typeof value === "object") return value.plain_text ?? value.name ?? value.url ?? null;
  return String(value);
}
function prop(properties: Record<string, any>, name: string): any {
  const p = properties?.[name];
  if (!p) return null;
  if (p.title) return textValue(p.title);
  if (p.rich_text) return textValue(p.rich_text);
  if (p.select) return p.select.name ?? null;
  if (p.status) return p.status.name ?? null;
  if (p.multi_select) return p.multi_select.map((x: any) => x.name).filter(Boolean);
  if (p.url !== undefined) return p.url;
  if (p.number !== undefined) return p.number;
  if (p.date?.start) return p.date.start;
  if (p.checkbox !== undefined) return p.checkbox;
  if (p.unique_id) return String(p.unique_id.prefix ?? "") + "-" + String(p.unique_id.number ?? "");
  if (p.relation) return p.relation.map((x: any) => x.id).filter(Boolean);
  if (p.people) return p.people.map((x: any) => x.id).filter(Boolean);
  return null;
}
function titleOf(properties: Record<string, any>): string {
  for (const [name, value] of Object.entries(properties ?? {})) {
    if ((value as any)?.type === "title" || (value as any)?.title) return textValue((value as any).title) ?? name;
  }
  return "Untitled";
}
function enumValue(value: unknown, fallback = "unknown"): string {
  const s = String(value ?? "").trim();
  return s ? s.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || fallback : fallback;
}
function stringArray(value: unknown): string[] {
  if (Array.isArray(value)) return value.map(x => String(x).trim()).filter(Boolean);
  if (typeof value !== "string" || !value.trim()) return [];
  try {
    const parsed = JSON.parse(value);
    if (Array.isArray(parsed)) return parsed.map(x => String(x).trim()).filter(Boolean);
  } catch { /* plain text */ }
  return value.split(/[\r\n,;]+/).map(x => x.trim()).filter(Boolean);
}
function redact(input: string): string {
  let value = input;
  const patterns: Array<[RegExp, string]> = [
    [/-----BEGIN [^-]*PRIVATE KEY-----[\s\S]*?-----END [^-]*PRIVATE KEY-----/gi, "[REDACTED_PRIVATE_KEY]"],
    [/\bgithub_pat_[A-Za-z0-9_]{20,}\b/g, "[REDACTED_TOKEN]"],
    [/\bgh[pousr]_[A-Za-z0-9_]{20,}\b/g, "[REDACTED_TOKEN]"],
    [/\bxox[baprs]-[A-Za-z0-9-]{10,}\b/g, "[REDACTED_TOKEN]"],
    [/\b(?:secret_|ntn_)[A-Za-z0-9_-]{20,}\b/g, "[REDACTED_TOKEN]"],
    [/\bAKIA[0-9A-Z]{16}\b/g, "[REDACTED_AWS_KEY]"],
    [/\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b/g, "[REDACTED_API_KEY]"],
    [/(authorization\s*:\s*bearer\s+)[^\s"'<>]+/gi, "$1[REDACTED]"],
    [/\b(api[_-]?key|access[_-]?token|refresh[_-]?token|password|client[_-]?secret)\s*[:=]\s*([^\s,;]+)/gi, "$1=[REDACTED]"],
  ];
  for (const [pattern, replacement] of patterns) value = value.replace(pattern, replacement);
  return value;
}
async function notionJson(url: string, token: string, method = "GET", body?: unknown): Promise<any> {
  const result = await fetch(url, {
    method,
    headers: { "Authorization": "Bearer " + token, "Notion-Version": NOTION_VERSION, "Content-Type": "application/json" },
    ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    signal: AbortSignal.timeout(20000),
  });
  if (!result.ok) throw new Error("Notion API HTTP " + result.status + " at " + new URL(url).pathname);
  return await result.json();
}
async function queryDataSource(dataSource: string, token: string) {
  const records: any[] = [];
  const seen = new Set<string>();
  let cursor: string | undefined;
  let pages = 0;
  while (pages < MAX_PAGES) {
    const page = await notionJson(
      "https://api.notion.com/v1/data_sources/" + dataSource + "/query",
      token, "POST", { page_size: 100, ...(cursor ? { start_cursor: cursor } : {}) },
    );
    pages++;
    records.push(...(page.results ?? []));
    if (!page.has_more) return { records, pages, complete: true };
    if (!page.next_cursor) throw new Error("Pagination incomplete: has_more without next_cursor");
    if (seen.has(page.next_cursor)) throw new Error("Pagination cursor repeated; refusing partial source snapshot");
    seen.add(page.next_cursor);
    cursor = page.next_cursor;
  }
  throw new Error("Pagination exceeded " + MAX_PAGES + " pages; refusing to mark source complete");
}
function blockText(block: any): string {
  const item = block?.[block?.type] ?? {};
  const rich = item.rich_text ?? item.title ?? item.caption ?? [];
  const text = textValue(rich) ?? "";
  if (block?.type === "bookmark" || block?.type === "embed" || block?.type === "link_preview") return [text, item.url ?? ""].filter(Boolean).join(" ");
  if (block?.type === "table_row" && Array.isArray(item.cells)) return item.cells.map((cell: any) => textValue(cell) ?? "").join(" | ");
  if (block?.type === "child_page" || block?.type === "child_database") return item.title ?? "";
  return text;
}
async function readBlockTree(blockId: string, token: string) {
  let total = 0;
  async function walk(id: string, depth: number): Promise<string[]> {
    if (depth > 20) throw new Error("Conversation block nesting exceeded 20 levels");
    const out: string[] = [];
    const seen = new Set<string>();
    let cursor: string | undefined;
    let pageCount = 0;
    while (pageCount < MAX_PAGES) {
      const url = new URL("https://api.notion.com/v1/blocks/" + id + "/children");
      url.searchParams.set("page_size", "100");
      if (cursor) url.searchParams.set("start_cursor", cursor);
      const page = await notionJson(url.toString(), token);
      pageCount++;
      for (const block of page.results ?? []) {
        total++;
        if (total > MAX_BLOCKS) throw new Error("Conversation exceeds " + MAX_BLOCKS + " blocks");
        const line = blockText(block);
        if (line.trim()) out.push(line);
        if (block.has_children) out.push(...await walk(block.id, depth + 1));
      }
      if (!page.has_more) return out;
      if (!page.next_cursor || seen.has(page.next_cursor)) throw new Error("Conversation block pagination incomplete");
      seen.add(page.next_cursor);
      cursor = page.next_cursor;
    }
    throw new Error("Conversation block pagination exceeded limit");
  }
  const lines = await walk(blockId, 0);
  const joined = lines.join("\n").slice(0, MAX_BODY_CHARS);
  return { body: redact(joined), blocksRead: total, truncated: joined.length >= MAX_BODY_CHARS };
}
async function fetchAllRows(db: any, table: string, sourceKey: string) {
  const all: any[] = [];
  let offset = 0;
  while (true) {
    const { data, error } = await db.from(table).select("id,external_id")
      .eq("source_key", sourceKey).is("deleted_at", null).range(offset, offset + 999);
    if (error) throw error;
    all.push(...(data ?? []));
    if (!data || data.length < 1000) return all;
    offset += 1000;
    if (offset > 1000000) throw new Error("Existing Atlas record scan exceeded safety limit");
  }
}
async function upsertRows(db: any, table: string, rows: any[]) {
  const result: any[] = [];
  for (let offset = 0; offset < rows.length; offset += 250) {
    const { data, error } = await db.from(table).upsert(rows.slice(offset, offset + 250), { onConflict: "source_key,external_id" }).select("id,external_id");
    if (error) throw error;
    result.push(...(data ?? []));
  }
  return result;
}
async function saveSnapshot(db: any, sourceKey: string, runId: string, records: any[], pageCount: number, sourceName: string) {
  const ids = records.map((p: any) => String(p.id)).sort();
  const scopeHash = await sha256(ids);
  const snapshot = {
    source_key: sourceName, record_count: records.length, page_count: pageCount,
    pagination_complete: true, is_complete: true, completeness_state: "COMPLETE",
    scope_hash: scopeHash, page_ids: ids,
  };
  const { error } = await db.from("hso_source_snapshots").insert({
    source_key: sourceKey, sync_run_id: runId, content_hash: await sha256(snapshot),
    freshness: "FRESH", record_count: records.length, page_count: pageCount,
    pagination_pages: pageCount, source_total_count: records.length,
    pagination_complete: true, is_complete: true, completeness_state: "COMPLETE",
    scope_hash: scopeHash, snapshot,
  });
  if (error) throw error;
  await db.from("hso_sources").update({
    enabled: true, status: "connected", last_sync_at: new Date().toISOString(),
    last_success_at: new Date().toISOString(), last_complete_at: new Date().toISOString(),
    last_record_count: records.length, last_scope_hash: scopeHash, last_error: null,
  }).eq("source_key", sourceKey);
  await db.from("hso_atlas_source_cursors").upsert({
    source_key: sourceKey, last_attempted_at: new Date().toISOString(),
    last_successful_at: new Date().toISOString(), pagination_complete: true,
    records_seen: records.length, records_upserted: records.length, scope_hash: scopeHash,
    run_status: "complete", page_cursor: null, last_error: null,
  }, { onConflict: "source_key" });
  return scopeHash;
}
async function mapResource(page: any) {
  const p = page.properties ?? {};
  const selected = {
    resource_name: prop(p, "Resource Name") ?? titleOf(p),
    resource_type: prop(p, "Resource Type") ?? "Other",
    layer: prop(p, "Layer"),
    canonical_url: prop(p, "Canonical URL"),
    alternate_urls: stringArray(prop(p, "Alternate URLs")),
    authority_system: prop(p, "Authority System"),
    authority_record_id: prop(p, "Authority Record ID"),
    repository_url: prop(p, "Repository URL"),
    branch_ref: prop(p, "Branch / Ref"),
    commit_sha: prop(p, "Commit SHA"),
    source_path_symbol: prop(p, "Source Path / Symbol"),
    version: prop(p, "Version"),
    platform_scope: stringArray(prop(p, "Platform Scope")),
    lifecycle_status: enumValue(prop(p, "Lifecycle Status")),
    index_status: enumValue(prop(p, "Index Status"), "pending"),
    capture_depth: enumValue(prop(p, "Capture Depth"), "not_attempted"),
    source_revision: prop(p, "Source Revision"),
    source_updated_at: page.last_edited_time ?? null,
    owner_maintainer: prop(p, "Owner / Maintainer"),
    confidence: enumValue(prop(p, "Confidence"), "unverified"),
    tags: stringArray(prop(p, "Tags")),
    notes_limitations: prop(p, "Notes / Limitations"),
  };
  return {
    source_key: SOURCES.resources.key, external_id: String(page.id), ...selected,
    indexed_at: new Date().toISOString(), reconciled_at: new Date().toISOString(),
    content_hash: await sha256({ id: String(page.id), selected, source_updated_at: page.last_edited_time ?? null }),
    payload: { notion_page_url: page.url, source_updated_at: page.last_edited_time ?? null, selected },
  };
}
async function mapConversation(page: any, token: string) {
  const p = page.properties ?? {};
  let body = "", blocksRead = 0, truncated = false, bodyReadError: string | null = null;
  try {
    const read = await readBlockTree(String(page.id), token);
    body = read.body; blocksRead = read.blocksRead; truncated = read.truncated;
  } catch (error) {
    bodyReadError = error instanceof Error ? error.message : "Conversation body read failed";
  }
  const selected: any = {
    capture_title: prop(p, "Capture Title") ?? titleOf(p),
    capture_type: enumValue(prop(p, "Capture Type"), "other"),
    source_platform: prop(p, "Source Platform") ?? "Other",
    conversation_url: prop(p, "Conversation URL"),
    session_id: prop(p, "Session ID"),
    occurred_at: prop(p, "Occurred At"),
    captured_at: page.created_time ?? new Date().toISOString(),
    summary: prop(p, "Summary"),
    detail_level: enumValue(prop(p, "Detail Level"), "detailed_structured"),
    decision_state: enumValue(prop(p, "Decision State"), "discussed"),
    evidence_class: enumValue(prop(p, "Evidence Class"), "unverified"),
    confidence: enumValue(prop(p, "Confidence"), "unverified"),
    capture_status: enumValue(prop(p, "Capture Status"), "needs_review"),
    raw_content_ref: prop(p, "Raw Content Ref"),
    follow_up_actions: prop(p, "Follow-up Actions"),
    tags: stringArray(prop(p, "Tags")),
    redaction_status: enumValue(prop(p, "Redaction Status"), "unknown"),
  };
  if (!["high","medium","low","unverified"].includes(selected.confidence)) selected.confidence = "unverified";
  if (!["captured","needs_review","partial","redacted","failed"].includes(selected.capture_status)) selected.capture_status = "needs_review";
  if (!["proposal","discussed","accepted","rejected","superseded","open","not_a_decision"].includes(selected.decision_state)) selected.decision_state = "discussed";
  if (!["reviewed","not_needed","required","unknown"].includes(selected.redaction_status)) selected.redaction_status = "unknown";
  const safeBody = body || (bodyReadError ? "[BODY_READ_INCOMPLETE] " + bodyReadError : "");
  const contentHash = await sha256({ selected, safeBody, blocksRead, truncated, bodyReadError });
  return {
    source_key: SOURCES.conversations.key, external_id: String(page.id), ...selected,
    content_hash: contentHash,
    structured_content: {
      selected, notion_page_url: page.url, related_resources: prop(p, "Related Resources") ?? [],
      related_relationships: prop(p, "Related Relationships") ?? [],
      blocks_read: blocksRead, body_truncated: truncated, body_read_error: bodyReadError,
    },
    redacted_body: safeBody,
  };
}
function mapRelationship(page: any, resourceIds: Map<string, string>, captureIds: Map<string, string>) {
  const p = page.properties ?? {};
  const fromIds = stringArray(prop(p, "From Resource"));
  const toIds = stringArray(prop(p, "To Resource"));
  const captureRefs = stringArray(prop(p, "Source Conversation"));
  if (fromIds.length !== 1 || toIds.length !== 1) {
    return { conflict: true, pageId: String(page.id), reason: "Expected exactly one From Resource and one To Resource", missing: [...fromIds, ...toIds] };
  }
  const fromId = resourceIds.get(fromIds[0]);
  const toId = resourceIds.get(toIds[0]);
  if (!fromId || !toId) {
    return { conflict: true, pageId: String(page.id), reason: "Relationship endpoint is absent from the current Resource Registry index", missing: [!fromId ? fromIds[0] : null, !toId ? toIds[0] : null].filter(Boolean) };
  }
  const selected: any = {
    relationship_name: prop(p, "Relationship") ?? titleOf(p),
    relationship_type: enumValue(prop(p, "Relationship Type")),
    from_resource_id: fromId, to_resource_id: toId,
    evidence_url: prop(p, "Evidence URL"), evidence_note: prop(p, "Evidence Note"),
    evidence_type: enumValue(prop(p, "Evidence Type"), "unverified"),
    confidence: enumValue(prop(p, "Confidence"), "unverified"),
    relationship_status: enumValue(prop(p, "Relationship Status"), "unverified"),
    discovery_method: enumValue(prop(p, "Discovery Method"), "source_scan"),
    source_conversation_id: captureRefs.length ? captureIds.get(captureRefs[0]) ?? null : null,
    valid_from: prop(p, "Valid From"), valid_until: prop(p, "Valid Until"),
    last_verified_at: prop(p, "Last Verified"),
  };
  if (!["high","medium","low","unverified"].includes(selected.confidence)) selected.confidence = "unverified";
  if (!["active","proposed","invalid","superseded","unverified"].includes(selected.relationship_status)) selected.relationship_status = "unverified";
  return {
    source_key: SOURCES.relationships.key, external_id: String(page.id), ...selected,
    content_hash: await sha256({ id: page.id, selected }),
    payload: { notion_page_url: page.url, endpoint_page_ids: { from: fromIds[0], to: toIds[0] } },
  };
}

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") return response({ error: "method_not_allowed" }, 405);
  const syncToken = Deno.env.get("HSO_SYNC_TOKEN");
  const supplied = req.headers.get("x-hso-sync-token") ?? "";
  if (!syncToken) return response({ error: "integration_not_configured", missing: "HSO_SYNC_TOKEN" }, 503);
  if (!constantTimeEqual(supplied, syncToken)) return response({ error: "unauthorized" }, 401);

  const supabaseUrl = Deno.env.get("SUPABASE_URL");
  const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const notionToken = Deno.env.get("NOTION_API_TOKEN");
  if (!supabaseUrl || !serviceKey) return response({ error: "backend_not_configured" }, 503);
  if (!notionToken) return response({ error: "integration_not_configured", missing: "NOTION_API_TOKEN" }, 503);

  const db = createClient(supabaseUrl, serviceKey, { auth: { persistSession: false } });
  let triggerKind = "manual";
  try {
    const body = await req.json();
    if (["manual","scheduled","webhook","initial","recovery"].includes(body?.trigger_kind)) triggerKind = body.trigger_kind;
  } catch { /* Empty body is permitted. */ }

  const { data: run, error: runError } = await db.from("hso_sync_runs")
    .insert({ trigger_kind: triggerKind, status: "running", started_at: new Date().toISOString(), correlation_id: "atlas" })
    .select("id").single();
  if (runError || !run) return response({ error: "sync_run_create_failed" }, 500);

  const results: Record<string, any> = {};
  let recordsSeen = 0, recordsUpserted = 0;

  try {
    // Resources must be fully paginated before they are considered complete.
    const resourceQuery = await queryDataSource(SOURCES.resources.dataSource, notionToken);
    const resourceRows = await Promise.all(resourceQuery.records.map(mapResource));
    const resourceWrites = await upsertRows(db, SOURCES.resources.table, resourceRows);
    const resourceIds = new Map(resourceWrites.map(row => [String(row.external_id), String(row.id)]));
    if (resourceIds.size !== resourceRows.length) throw new Error("Resource upsert read-back did not return every resource ID");
    const oldResources = await fetchAllRows(db, SOURCES.resources.table, SOURCES.resources.key);
    const currentResourceIds = new Set(resourceRows.map(row => row.external_id));
    const staleResources = oldResources.filter(row => !currentResourceIds.has(String(row.external_id))).map(row => row.id);
    for (let i = 0; i < staleResources.length; i += 250) {
      const { error } = await db.from(SOURCES.resources.table).update({
        index_status: "stale",
        notes_limitations: "Not returned by a pagination-complete source query; preserved for review, not deleted.",
      }).in("id", staleResources.slice(i, i + 250));
      if (error) throw error;
    }
    const resourceHash = await saveSnapshot(db, SOURCES.resources.key, run.id, resourceQuery.records, resourceQuery.pages, SOURCES.resources.key);
    results[SOURCES.resources.key] = {
      status: "connected", complete: true, records_seen: resourceRows.length,
      records_upserted: resourceWrites.length, stale_marked: staleResources.length,
      pages: resourceQuery.pages, scope_hash: resourceHash,
    };
    recordsSeen += resourceRows.length; recordsUpserted += resourceWrites.length;

    // Conversation content is redacted before being stored in the private operational index.
    const captureQuery = await queryDataSource(SOURCES.conversations.dataSource, notionToken);
    const captureRows: any[] = [];
    for (const page of captureQuery.records) captureRows.push(await mapConversation(page, notionToken));
    const captureWrites = await upsertRows(db, SOURCES.conversations.table, captureRows);
    const captureIds = new Map(captureWrites.map(row => [String(row.external_id), String(row.id)]));
    if (captureIds.size !== captureRows.length) throw new Error("Conversation upsert read-back did not return every capture ID");
    const oldCaptures = await fetchAllRows(db, SOURCES.conversations.table, SOURCES.conversations.key);
    const currentCaptureIds = new Set(captureRows.map(row => row.external_id));
    const staleCaptures = oldCaptures.filter(row => !currentCaptureIds.has(String(row.external_id))).map(row => row.id);
    for (let i = 0; i < staleCaptures.length; i += 250) {
      const { error } = await db.from(SOURCES.conversations.table).update({
        capture_status: "needs_review", redaction_status: "unknown",
      }).in("id", staleCaptures.slice(i, i + 250));
      if (error) throw error;
    }
    const captureHash = await saveSnapshot(db, SOURCES.conversations.key, run.id, captureQuery.records, captureQuery.pages, SOURCES.conversations.key);
    results[SOURCES.conversations.key] = {
      status: "connected", complete: true, records_seen: captureRows.length,
      records_upserted: captureWrites.length, stale_marked: staleCaptures.length,
      pages: captureQuery.pages, scope_hash: captureHash,
    };
    recordsSeen += captureRows.length; recordsUpserted += captureWrites.length;

    // Relationship endpoints are resolved only against the canonical resource page IDs.
    const relationshipQuery = await queryDataSource(SOURCES.relationships.dataSource, notionToken);
    const edgeRows: any[] = [];
    const conflicts: any[] = [];
    for (const page of relationshipQuery.records) {
      const mapped: any = mapRelationship(page, resourceIds, captureIds);
      if (mapped.conflict) {
        conflicts.push({
          conflict_key: await sha256({ source: SOURCES.relationships.key, page: page.id, missing: mapped.missing }),
          conflict_type: "unresolved_relationship_endpoint",
          source_key: SOURCES.relationships.key,
          external_id: String(page.id),
          status: "open",
          summary: mapped.reason,
          candidate_values: mapped.missing,
        });
      } else {
        edgeRows.push(mapped);
      }
    }
    const edgeWrites = edgeRows.length ? await upsertRows(db, SOURCES.relationships.table, edgeRows) : [];
    if (conflicts.length) {
      const { error } = await db.from("hso_atlas_conflicts").upsert(conflicts, { onConflict: "conflict_key" });
      if (error) throw error;
    }
    const oldEdges = await fetchAllRows(db, SOURCES.relationships.table, SOURCES.relationships.key);
    const currentEdgeIds = new Set(edgeRows.map(row => row.external_id));
    const staleEdges = oldEdges.filter(row => !currentEdgeIds.has(String(row.external_id))).map(row => row.id);
    for (let i = 0; i < staleEdges.length; i += 250) {
      const { error } = await db.from(SOURCES.relationships.table).update({
        relationship_status: "unverified",
      }).in("id", staleEdges.slice(i, i + 250));
      if (error) throw error;
    }
    const edgeHash = await saveSnapshot(db, SOURCES.relationships.key, run.id, relationshipQuery.records, relationshipQuery.pages, SOURCES.relationships.key);
    await db.from("hso_atlas_source_cursors").update({
      run_status: conflicts.length ? "needs_attention" : "complete",
      last_error: conflicts.length ? String(conflicts.length) + " unresolved relationships" : null,
    }).eq("source_key", SOURCES.relationships.key);
    results[SOURCES.relationships.key] = {
      status: conflicts.length ? "needs_attention" : "connected",
      complete: true, records_seen: relationshipQuery.records.length,
      records_upserted: edgeWrites.length, unresolved_edges: conflicts.length,
      stale_marked: staleEdges.length, pages: relationshipQuery.pages, scope_hash: edgeHash,
    };
    recordsSeen += relationshipQuery.records.length; recordsUpserted += edgeWrites.length;

    const runStatus = conflicts.length ? "partial" : "succeeded";
    const { error: finishError } = await db.from("hso_sync_runs").update({
      status: runStatus, finished_at: new Date().toISOString(),
      source_results: results, records_seen: recordsSeen, records_upserted: recordsUpserted,
      error_summary: conflicts.length ? String(conflicts.length) + " unresolved relationship endpoints" : null,
    }).eq("id", run.id);
    if (finishError) throw finishError;
    return response({
      run_id: run.id, status: runStatus, records_seen: recordsSeen,
      records_upserted: recordsUpserted, sources: results, unresolved_relationships: conflicts.length,
    });
  } catch (error) {
    const message = redact(error instanceof Error ? error.message : "unexpected atlas reconciliation failure");
    await db.from("hso_sync_runs").update({
      status: "failed", finished_at: new Date().toISOString(), error_summary: message.slice(0, 4000),
    }).eq("id", run.id);
    for (const source of Object.values(SOURCES)) {
      await db.from("hso_atlas_source_cursors").upsert({
        source_key: source.key, last_attempted_at: new Date().toISOString(),
        run_status: "failed", pagination_complete: false, last_error: message.slice(0, 1000),
      }, { onConflict: "source_key" });
      await db.from("hso_sources").update({
        status: "degraded", last_sync_at: new Date().toISOString(), last_error: message.slice(0, 1000),
      }).eq("source_key", source.key);
    }
    return response({ run_id: run.id, status: "failed", error: message }, 500);
  }
});
