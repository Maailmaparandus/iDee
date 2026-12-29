#!/usr/bin/env python3
"""Snapshot harvester for public registry metadata bases.

Downloads only public metadata where licence/ToS allows, polite rates.
MCP registry: official aggregator docs expect downstream copies synced
infrequently (hourly) via cursor pagination + updated_since. Default mode
harvests search exports (not full 109k); --full does full paginated sync
at 1 req/s and resumes via checkpoint file.
"""
import argparse, hashlib, json, pathlib, time, urllib.parse, urllib.request, datetime, shutil, sys

ROOT = pathlib.Path(__file__).parent
DATA = ROOT.parent
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}
TODAY = datetime.date.today().isoformat()

def fetch(url, timeout=60):
    import subprocess
    r = subprocess.run(["curl","-sS","--compressed","-A",UA["User-Agent"],"--max-time",str(timeout),url],
                       capture_output=True, timeout=timeout+10)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"curl failed {url}: {r.stderr[:200]}")
    return r.stdout

def save(name, data: bytes):
    p = ROOT / name
    p.write_bytes(data)
    return {"file": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def count_jsonl_zst(path):
    # count via zstd if available
    import subprocess
    try:
        out = subprocess.run(["zstd","-dc",str(path)], capture_output=True, timeout=120)
        if out.returncode == 0:
            return out.stdout.count(b"\n")
    except Exception:
        pass
    return None

def mcp_searches():
    queries = ["estonia", "ee.", "eu.", "gov", "data", "startupideas", "varavad"]
    all_servers, per_query = {}, {}
    for q in queries:
        cursor, got = None, 0
        for page in range(10):  # max 1000 per query, polite
            params = {"limit": 100, "search": q}
            if cursor: params["cursor"] = cursor
            url = "https://registry.modelcontextprotocol.io/v0.1/servers?" + urllib.parse.urlencode(params)
            d = json.loads(fetch(url))
            for s in d.get("servers", []):
                name = s.get("server", {}).get("name")
                if name: all_servers[name] = s
                got += 1
            cursor = d.get("metadata", {}).get("nextCursor")
            time.sleep(1.0)
            if not cursor: break
        per_query[q] = got
        print("mcp search", q, got)
    payload = {"harvested": TODAY, "mode": "search-exports", "queries": per_query,
               "unique_servers": len(all_servers),
               "note": "Full registry ~109k servers; official aggregator docs allow full paginated sync infrequently. Use --full for complete copy, then updated_since increments.",
               "servers": sorted(all_servers.values(), key=lambda s: s["server"]["name"])}
    return save("mcp-registry-search-exports.json", json.dumps(payload, ensure_ascii=False).encode()), len(all_servers)

def mcp_full():
    ckpt = ROOT / "mcp-full-checkpoint.json"
    state = json.loads(ckpt.read_text()) if ckpt.exists() else {"cursor": None, "servers": {}}
    while True:
        params = {"limit": 100}
        if state["cursor"]: params["cursor"] = state["cursor"]
        url = "https://registry.modelcontextprotocol.io/v0.1/servers?" + urllib.parse.urlencode(params)
        d = json.loads(fetch(url))
        for s in d.get("servers", []):
            n = s.get("server", {}).get("name")
            if n: state["servers"][n + "@" + s["server"].get("version","")] = s
        state["cursor"] = d.get("metadata", {}).get("nextCursor")
        ckpt.write_text(json.dumps(state))
        print("mcp full", len(state["servers"]), "cursor", state["cursor"])
        if not state["cursor"]: break
        time.sleep(1.0)
    payload = {"harvested": TODAY, "mode": "full", "records": len(state["servers"]),
               "servers": list(state["servers"].values())}
    return save("mcp-registry-full.json", json.dumps(payload).encode()), len(state["servers"])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    entries = []
    # 1 MCP
    if not args.full and (ROOT/"mcp-registry-search-exports.json").exists():
        data=(ROOT/"mcp-registry-search-exports.json").read_bytes()
        info=save("mcp-registry-search-exports.json",data); n=json.loads(data)["unique_servers"]
    else:
        info, n = (mcp_full() if args.full else mcp_searches())
    entries.append({**info, "base": "MCP official registry", "records": n,
        "source": "https://registry.modelcontextprotocol.io/v0.1/servers",
        "licence": "Public metadata, preview registry; aggregator docs expect downstream copies, infrequent sync",
        "update": "updated_since incremental after first full sync"})
    # 2 dataportals
    for fname, url in [
        ("dataportals-catalogs.jsonl.zst", "https://raw.githubusercontent.com/datenoio/dataportals-registry/main/data/datasets/catalogs.jsonl.zst"),
        ("dataportals-software.jsonl", "https://raw.githubusercontent.com/datenoio/dataportals-registry/main/data/datasets/software.jsonl")]:
        data = (ROOT/fname).read_bytes() if (ROOT/fname).exists() else fetch(url, timeout=180)
        info = save(fname, data)
        rec = count_jsonl_zst(ROOT/fname) if fname.endswith(".zst") else data.count(b"\n")
        entries.append({**info, "base": "dataportals-registry", "records": rec, "source": url,
            "licence": "CC-BY-4.0 (registry citation)", "update": "git pull / re-download export, releases versioned"})
        print(fname, len(data), rec)
    # 3 data.europa catalogues + details
    ids = json.loads(fetch("https://data.europa.eu/api/hub/search/catalogues"))
    details = []
    for cid in ids:
        try:
            details.append(json.loads(fetch(f"https://data.europa.eu/api/hub/search/catalogues/{urllib.parse.quote(cid)}")))
        except Exception as e:
            details.append({"id": cid, "error": str(e)})
        time.sleep(0.2)
    info = save("data-europa-catalogues.json", json.dumps(
        {"harvested": TODAY, "count": len(ids), "ids": ids, "details": details}, ensure_ascii=False).encode())
    entries.append({**info, "base": "data.europa.eu catalogues", "records": len(ids),
        "source": "https://data.europa.eu/api/hub/search/catalogues",
        "licence": "EU portal metadata; reuse per data.europa.eu terms, attribute source",
        "update": "re-fetch catalogue list + details"})
    print("data.europa", len(ids))
    # 4 APIs.guru
    data = fetch("https://api.apis.guru/v2/list.json", timeout=180)
    info = save("apis-guru-list.json", data)
    entries.append({**info, "base": "APIs.guru OpenAPI directory", "records": len(json.loads(data)),
        "source": "https://api.apis.guru/v2/list.json",
        "licence": "API definitions CC0 per directory contributing docs",
        "update": "re-download list.json"})
    print("apis.guru", len(data))
    # 5 own registers index (copies stay in data/, manifest points there)
    own = []
    for p in sorted(DATA.glob("*.json")):
        if p.parent == ROOT: continue
        own.append({"file": f"../{p.name}", "bytes": p.stat().st_size,
                    "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    info = save("own-registers-index.json", json.dumps(
        {"harvested": TODAY, "count": len(own), "registers": own}, indent=1).encode())
    entries.append({**info, "base": "Our own registers index", "records": len(own),
        "source": "workspace/startupideas-idee/data/*.json",
        "licence": "Ours; CC BY 4.0 proposed for public registers",
        "update": "regenerate index each harvest"})
    manifest = {"generated": TODAY, "bases": entries,
                "total_bytes": sum(e["bytes"] for e in entries)}
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(json.dumps(manifest, indent=1)[:3000])

if __name__ == "__main__":
    main()
