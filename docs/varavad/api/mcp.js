// Väravate kataloog MCP endpoint — read-only, anonymous, streamable HTTP.
// Tools: search_gates, get_gate, list_access_cards. No secrets, no writes.
// Owner approved live 2026-12-29; MCP registry publishing is a later step.
const _a = require("./gates-data-1.json"), _b = require("./gates-data-2.json");
const data = { gates: [..._a.gates, ..._b.gates], access_cards: _b.access_cards, approval_classes: _b.approval_classes };

const TOOLS = [
  {
    name: "search_gates",
    description: "Search 35 verified data gates by text, country, machine mode (MCP/API/SPARQL/RSS) or anonymous read. Returns summaries with id, name, country, url, machine modes, licence, checked date.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Free text matched against name, country, what, machine modes" },
        country: { type: "string", description: "Country code e.g. EE, FI, EU, GLOBAL" },
        machine: { type: "string", description: "Machine mode substring e.g. MCP, API, SPARQL, RSS" },
        anonymous_read: { type: "boolean", description: "Only gates with anonymous read" },
        limit: { type: "integer", minimum: 1, maximum: 35, default: 10 }
      }
    }
  },
  {
    name: "get_gate",
    description: "Get the full deep-matrix record for one gate by id (from search_gates), including operator, allows, modes, counts, history, cross-registry, passive fingerprint, evidence.",
    inputSchema: {
      type: "object",
      properties: { id: { type: "string", description: "Gate id e.g. ee-andmed-eesti" } },
      required: ["id"]
    }
  },
  {
    name: "list_access_cards",
    description: "List access cards: which account/AI has what access to which gate (level, scope, status, where credential lives by name only, never values). Optionally filter by account or gate_id.",
    inputSchema: {
      type: "object",
      properties: {
        account: { type: "string" },
        gate_id: { type: "string" }
      }
    }
  }
];

const fold = s => String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");

function summary(g) {
  return {
    id: g.id, name: g.name, country: g.country, url: g.url,
    catalogue_what: g.catalogue_what, machine: g.machine, api_url: g.api_url || null,
    anonymous_read: g.anonymous_read, auth_write: g.auth_write,
    licence: g.licence, languages: g.languages, offline_export: g.offline_export,
    checked: g.checked, operator: g.operator || null
  };
}

function callTool(name, args) {
  args = args || {};
  if (name === "search_gates") {
    const q = fold(args.query), limit = Math.min(35, Math.max(1, args.limit || 10));
    const hits = data.gates.filter(g => {
      const hay = fold([g.id, g.name, g.country, g.catalogue_what, (g.machine || []).join(" "), g.operator].join(" "));
      return (!q || q.split(/\s+/).every(t => hay.includes(t)))
        && (!args.country || fold(g.country) === fold(args.country))
        && (!args.machine || (g.machine || []).some(m => fold(m).includes(fold(args.machine))))
        && (args.anonymous_read !== true || g.anonymous_read === true);
    });
    return { total: hits.length, gates: hits.slice(0, limit).map(summary) };
  }
  if (name === "get_gate") {
    const g = data.gates.find(x => x.id === args.id);
    if (!g) return { error: "gate not found", id: args.id, hint: "use search_gates to find ids" };
    return g;
  }
  if (name === "list_access_cards") {
    const cards = data.access_cards.filter(c =>
      (!args.account || fold(c.account).includes(fold(args.account)))
      && (!args.gate_id || c.gate_id === args.gate_id));
    return { total: cards.length, approval_classes: data.approval_classes, cards };
  }
  return { error: "unknown tool", name };
}

// basic in-memory rate limit: 60 req/min per IP (per warm instance)
const hits = new Map();
function rateLimited(ip) {
  const now = Date.now(), win = 60000;
  const arr = (hits.get(ip) || []).filter(t => now - t < win);
  arr.push(now); hits.set(ip, arr);
  if (hits.size > 5000) hits.clear();
  return arr.length > 60;
}

module.exports = (req, res) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type, Accept, Mcp-Session-Id, MCP-Protocol-Version");
  res.setHeader("Access-Control-Expose-Headers", "Mcp-Session-Id");
  if (req.method === "OPTIONS") return res.status(204).end();

  if (req.method === "GET") {
    if ((req.headers.accept || "").includes("text/event-stream"))
      return res.status(405).setHeader("Allow", "POST").json({ error: "SSE stream not offered; use POST JSON-RPC" });
    return res.status(200).json({
      name: "varavad", version: "0.1.0", transport: "streamable-http",
      description: "Read-only anonymous MCP over 35 verified data gates. POST JSON-RPC: initialize, tools/list, tools/call.",
      tools: TOOLS.map(t => t.name),
      catalogue: "https://idee-varavad-eesti1.vercel.app/",
      usage: "https://idee-varavad-kasutus-eesti1.vercel.app/"
    });
  }
  if (req.method !== "POST") return res.status(405).setHeader("Allow", "GET, POST, OPTIONS").end();

  const ip = String(req.headers["x-forwarded-for"] || req.socket?.remoteAddress || "unknown").split(",")[0].trim();
  if (rateLimited(ip)) return res.status(429).json({ jsonrpc: "2.0", id: null, error: { code: -32000, message: "rate limit 60/min" } });

  let body = req.body;
  if (typeof body === "string") { try { body = JSON.parse(body); } catch { body = null; } }
  if (!body || typeof body !== "object")
    return res.status(400).json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "parse error" } });

  const one = msg => {
    const { id, method, params } = msg || {};
    if (method && method.startsWith("notifications/")) return null;
    const ok = result => ({ jsonrpc: "2.0", id: id ?? null, result });
    const err = (code, message) => ({ jsonrpc: "2.0", id: id ?? null, error: { code, message } });
    switch (method) {
      case "initialize":
        res.setHeader("Mcp-Session-Id", "varavad-stateless");
        return ok({
          protocolVersion: (params && params.protocolVersion) || "2025-03-26",
          capabilities: { tools: { listChanged: false } },
          serverInfo: { name: "varavad", title: "Väravate kataloog", version: "0.1.0" },
          instructions: "Read-only catalogue of 35 verified data gates. search_gates first, then get_gate for the deep matrix. list_access_cards shows who has what access (no secret values)."
        });
      case "ping": return ok({});
      case "tools/list": return ok({ tools: TOOLS });
      case "tools/call": {
        const out = callTool(params && params.name, params && params.arguments);
        return ok({
          content: [{ type: "text", text: JSON.stringify(out, null, 1) }],
          structuredContent: out,
          isError: !!out.error
        });
      }
      default: return err(-32601, "method not found: " + method);
    }
  };

  if (Array.isArray(body)) {
    const replies = body.map(one).filter(Boolean);
    if (!replies.length) return res.status(202).end();
    return res.status(200).json(replies);
  }
  const reply = one(body);
  if (!reply) return res.status(202).end();
  return res.status(200).json(reply);
};
