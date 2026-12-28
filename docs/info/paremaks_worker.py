#!/usr/bin/env python3
"""Kuidas paremaks? extra worker + liveness radar (owner rule 2026-12-28).

Combs old/other material (docs 12/14/25/28, DEV-008 note, registers),
checks info-page liveness + version badges, appends deduped
"how better?" candidates to data/paremaks-board.json. Quality > volume:
max 6 new candidates per run, each with source line. No secrets, no
cracking — only our own pages/files (AI-radar philosophy: only necessary
connections; wrong door = step back).

Timer proposal (NOT created, owner yes needed): idee-paremaks-worker
every ~6h Europe/Tallinn, quiet when nothing new; after run, if board
changed, regenerate+redeploy idee-info and mirror board to Drive/GitHub.
"""
import hashlib, json, pathlib, re, sys, urllib.request, datetime

ROOT = pathlib.Path.home() / "workspace"
BOARD = ROOT / "startupideas-idee/data/paremaks-board.json"
PAGES = {
    "info": "https://idee-info-eesti1.vercel.app/",
    "uuringud": "https://idee-uuringud-eesti1.vercel.app/",
    "ligipaas": "https://idee-ligipaas-eesti1.vercel.app/",
    "tere": "https://idee-tere-eesti1.vercel.app/",
    "tagasiside": "https://idee-tagasiside-eesti1.vercel.app/",
    "teostamata": "https://idee-teostamata-eesti1.vercel.app/",
    "zip-tests": "https://idee-zip-tests-eesti1.vercel.app/",
    "kinnas": "https://idee-zip-tests-eesti1.vercel.app/kinnas/",
    "meigo": "https://idee-zip-tests-eesti1.vercel.app/meigo/",
}
COMB = [
    "goals/startupideas-idee-catalogue-build/files/12-registry-overview-done-todo-audit.md",
    "goals/startupideas-idee-catalogue-build/files/14-deep-research-lineage-similar-ideas-code.md",
    "goals/startupideas-idee-catalogue-build/files/25-ligipaasuteede-filosoofia-ja-tehnoloogia.md",
    "goals/startupideas-idee-catalogue-build/files/28-taustakiri-uuele-aile-kusimustik-ja-suvainfo.md",
    "startupideas-idee/zip-tests/DEV-008-render-check-note.md",
]
MARKERS = re.compile(r"(PENDING|lünk|blokeer)", re.I)  # tight: fragments are noise, quality>volume
SECRET = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN)")

def check_pages():
    out = {}
    for name, url in PAGES.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "idee-paremaks-worker"})
            with urllib.request.urlopen(req, timeout=15) as r:
                body = r.read().decode("utf-8", "ignore")
            m = re.search(r"Versioon (\d+) · uuendusi (\d+)", body)
            out[name] = {"url": url, "status": r.status, "bytes": len(body.encode()),
                         "version": int(m.group(1)) if m else None,
                         "updates": int(m.group(2)) if m else None}
        except Exception as e:
            out[name] = {"url": url, "status": None, "error": str(e)[:120]}
    return out

def comb():
    hits = []
    for rel in COMB:
        p = ROOT / rel
        if not p.exists():
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            line = line.strip(" |-")
            if line.startswith("#") or line.count("|") >= 2 or line.endswith(";") or line[:1].islower():
                continue  # headings/table rows/sentence fragments are noise
            if 25 < len(line) < 220 and MARKERS.search(line) and not SECRET.search(line):
                hits.append((rel.split("/")[-1], i, line))
    return hits

def main():
    board = json.loads(BOARD.read_text(encoding="utf-8"))
    entries = board["entries"]
    seen = {hashlib.sha1((e["target"] + e["idea"]).encode()).hexdigest()[:10] for e in entries}
    pages = check_pages()
    print("== liveness radar ==")
    for n, p in pages.items():
        print(f"{n}: HTTP {p['status']} version={p.get('version')} updates={p.get('updates')} bytes={p.get('bytes')}")
    new = []
    # Candidate 1: any live page without version badge
    for n, p in pages.items():
        if p["status"] == 200 and p.get("version") is None and n not in ("kinnas", "meigo"):
            idea = f"Versioonimärk lehele {n} (live-kontroll: märki pole)"
            h = hashlib.sha1((n + idea).encode()).hexdigest()[:10]
            if h not in seen and not any(n in e["target"] and "Versioonimärk" in e["idea"] for e in entries):
                new.append({"target": n, "idea": idea, "why": "render-check reegel: igal lehel versioon+uuenduste arv",
                            "effort": "S", "source": "paremaks_worker liveness"})
    # Candidate 2: combed pending/gap lines not already on board
    hits = comb()
    print(f"== comb: {len(hits)} pending/gap lines in {len(COMB)} docs ==")
    board_text = " ".join(e["idea"] + e["why"] for e in entries).lower()
    for fname, lineno, line in hits:
        if len(new) >= 6:
            break
        key = re.sub(r"[^a-zõäöü0-9 ]", "", line.lower())[:60]
        if key[:40] in board_text:
            continue
        idea = f"Vaata üle: {line[:140]}"
        h = hashlib.sha1(("comb" + idea).encode()).hexdigest()[:10]
        if h in seen:
            continue
        seen.add(h)
        new.append({"target": "comb", "idea": idea, "why": "vanast materjalist kammitud ootel/lünk rida",
                    "effort": "?", "source": f"{fname}:{lineno}"})
    nxt = max((int(e["id"].split("-")[1]) for e in entries), default=0) + 1
    for c in new:
        c2 = {"id": f"PAR-{nxt:03d}", **c, "status": "inbox",
              "added": datetime.date.today().isoformat(), "added_by": "paremaks_worker"}
        entries.append(c2); nxt += 1
        print("NEW", c2["id"], c2["target"], "-", c2["idea"][:100])
    board["last_worker_run"] = datetime.datetime.now().isoformat(timespec="seconds")
    board["last_liveness"] = pages
    BOARD.write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"board: {len(entries)} entries ({len(new)} new this run) -> {BOARD}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
