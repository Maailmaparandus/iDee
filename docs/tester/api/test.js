// Allowlisted read-only proxy so browser RUN button works despite CORS.
// Only GET/POST to known public endpoints; no credentials forwarded.
const ALLOW = [
  /^idee-[a-z0-9-]+\.vercel\.app$/,
  /^andmed\.eesti\.ee$/,
  /^registry\.modelcontextprotocol\.io$/,
];
export default async function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  const { url, method = "GET", body = null } = req.body || {};
  let u;
  try { u = new URL(url); } catch { return res.status(400).json({ error: "bad url" }); }
  if (u.protocol !== "https:" || !ALLOW.some((r) => r.test(u.hostname)))
    return res.status(403).json({ error: "host not allowlisted: " + u.hostname });
  if (!["GET", "POST"].includes(method)) return res.status(400).json({ error: "GET/POST only" });
  const t0 = Date.now();
  try {
    const r = await fetch(u, {
      method,
      headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream, text/xml, text/plain, */*" },
      body: method === "POST" ? JSON.stringify(body ?? {}) : undefined,
      signal: AbortSignal.timeout(20000),
    });
    let text = await r.text();
    const size = text.length;
    if (text.length > 200000) text = text.slice(0, 200000) + "\n...[truncated by tester proxy]";
    return res.status(200).json({ status: r.status, ms: Date.now() - t0, size, contentType: r.headers.get("content-type"), body: text });
  } catch (e) {
    return res.status(200).json({ status: 0, ms: Date.now() - t0, size: 0, error: String(e && e.message || e) });
  }
}
