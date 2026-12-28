#!/usr/bin/env python3
"""Generate uuringud/index.html from doc 14 + research-lineage.json.
Publish-by-default rule (owner 2026-12-28): interesting info gets a findable
web page, never left only in chat/files. Regenerate + redeploy after each run.
"""
import html, json, re, pathlib

ROOT = pathlib.Path.home() / "workspace"
DOC = ROOT / "goals/startupideas-idee-catalogue-build/files/14-deep-research-lineage-similar-ideas-code.md"
LIN = ROOT / "startupideas-idee/data/research-lineage.json"
OUT = ROOT / "startupideas-idee/zip-tests/uuringud/index.html"

d = json.loads(LIN.read_text(encoding="utf-8"))
doc = DOC.read_text(encoding="utf-8")
E = html.escape

def md_inline(s):
    s = E(s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"(?<!href=\")(?<!>)(https?://[^\s<\)]+)", r'<a href="\1">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

def md_block(text):
    out, in_list, in_table = [], False, False
    for line in text.splitlines():
        line = line.rstrip()
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                out.append("<table>"); in_table = True
            out.append("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table>"); in_table = False
        if line.startswith("## "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h3>{md_inline(line[3:])}</h3>")
        elif line.startswith("# "):
            continue
        elif re.match(r"^\s*[-*] ", line) or re.match(r"^\d+\. ", line):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{md_inline(re.sub(r'^\\s*([-*]|\\d+\\.) ', '', line))}</li>")
        elif line.strip():
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<p>{md_inline(line)}</p>")
    if in_list: out.append("</ul>")
    if in_table: out.append("</table>")
    return "\n".join(out)

clusters = d["clusters"]
runs = sorted(d["runs"], key=lambda r: r.get("started_at", ""), reverse=True)
latest = runs[0]
total_q = sum(len(r.get("queries_exact") or []) or r.get("queries_count", 0) for r in runs)

def run_card(r, hero=False):
    q = r.get("queries_exact") or []
    qn = len(q) or r.get("queries_count", 0)
    sim = r.get("similar_by_others") or []
    code = r.get("code_investigated") or []
    sim_n = len(sim) or r.get("similar_by_others_count", 0)
    code_n = len(code) or r.get("code_investigated_count", 0)
    date = (r.get("started_at") or "")[:16].replace("T", " ")
    h = [f'<section class="card{" hero" if hero else ""}" data-search>']
    h.append(f"<h3>{'⭐ Viimane jooks: ' if hero else ''}{E(r.get('cluster_id',''))} — {E(date)} "
             f"<span class=tag>{qn} otsingut</span> <span class=tag>{sim_n} sarnast teistel</span> "
             f"<span class=tag>{code_n} koodibaasi</span></h3>")
    h.append(f"<p class=small>{E(r.get('run_id',''))}</p>")
    if sim:
        h.append("<h4>Sarnased ideed teistel</h4><ul>")
        for s in sim:
            name = E(s.get("name", "?")); url = s.get("url", "")
            link = f'<a href="{E(url)}">{name}</a>' if url.startswith("http") else name
            bits = "; ".join(E(s[k]) for k in ("same_as_ours", "alive_or_dead_evidence", "steal") if s.get(k))
            h.append(f"<li>{link} — {bits}</li>")
        h.append("</ul>")
    if code:
        h.append("<h4>Uuritud kood</h4><ul>")
        for c in code:
            name = E(c.get("repo") or c.get("name", "?")); url = c.get("url", "")
            link = f'<a href="{E(url)}">{name}</a>' if url.startswith("http") else name
            h.append(f"<li>{link} — litsents: {E(c.get('licence','?'))}; otsus: <b>{E(c.get('verdict','?'))}</b>"
                     + (f"; {E(c['activity_evidence'])}" if c.get("activity_evidence") else "") + "</li>")
        h.append("</ul>")
    if r.get("counter_idea"):
        h.append(f"<h4>Vastuidee / aus hoiatus</h4><p>{md_inline(r['counter_idea'])}</p>")
    if r.get("advance_now"):
        h.append(f"<h4>Edasiminek</h4><p>{md_inline(r['advance_now'])}</p>")
    if r.get("advance_next_cards"):
        h.append("<h4>Järgmised sammud</h4><ul>" +
                 "".join(f"<li>{md_inline(x)}</li>" for x in r["advance_next_cards"]) + "</ul>")
    if q:
        h.append("<details><summary>Täpsed otsingud (" + str(len(q)) + ")</summary><ol>" +
                 "".join(f"<li>{E(x)}</li>" for x in q) + "</ol></details>")
    h.append("</section>")
    return "\n".join(h)

cluster_rows = "".join(
    f'<tr data-search><td><b>{E(c["id"])}</b></td><td>{E(c["name"])}</td>'
    f'<td>{E(c.get("status",""))}</td><td>{E((c.get("last_deep") or "")[:16].replace("T"," "))}</td></tr>'
    for c in clusters)

# doc 14 sections after the lineage log, for full detail
detail = doc.split("## Merged 2026-12-27", 1)
detail_html = md_block("## Merged 2026-12-27" + detail[1]) if len(detail) > 1 else ""

page = f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Süvauuringud — iDee deep research lineage</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:1120px;margin:0 auto;padding:14px 20px;line-height:1.55;font-size:17px;letter-spacing:.01em;word-spacing:normal;text-align:left}}
body.big{{font-size:23px;line-height:1.95;letter-spacing:.04em;word-spacing:.08em}}
.card{{border:2px solid #333;border-radius:16px;padding:12px 16px;margin:10px 0}}
.hero{{border-width:4px;background:#fffbe8}}
.tag{{display:inline-block;padding:2px 12px;border-radius:999px;font-weight:700;font-size:.85em;border:2px solid #333;margin:2px}}
button,input{{font-size:18px;padding:12px 16px;border-radius:10px}}
input{{width:100%;box-sizing:border-box;margin:10px 0}}
a{{font-weight:600}} .links a{{margin-right:16px}} .small{{color:#c7d5ea;font-size:.88em}}
.verbar{{position:static;background:#fffbe8;border:2px solid #333;border-radius:12px;padding:8px 14px;z-index:5}}
table{{border-collapse:collapse;width:100%}} td{{border:1px solid #999;padding:8px;vertical-align:top}}
details{{margin:10px 0}} summary{{cursor:pointer;font-weight:700}}

body{{background:#0e1626;color:#e8eef7;max-width:1120px}}
h1{{background:linear-gradient(120deg,#123a6d,#0e7c86);color:#fff;padding:12px 18px;border-radius:20px;font-size:1.55em;margin:8px 0;box-shadow:0 10px 30px #0008}}
.card{{background:#16233c;border-color:#2e4a73;border-radius:18px;box-shadow:0 6px 18px #0006}}
.hero{{background:#2a2410;border-color:#f2b705;color:#fff3c4}}
a{{color:#7fd4ff}}.verbar{{background:#f2b705;color:#111;border-color:#111}}.verbar a{{color:#123a6d}}
input{{background:#0b1220;color:#fff;border:2px solid #2e4a73}}
button{{background:#0a6b74;color:#fff;border:0;font-weight:700}}
td{{border-color:#2e4a73}}tr:nth-child(even) td{{background:#1b2c49}}
.tag{{background:#123a6d;color:#bfe3ff;border-color:#7fd4ff}}
.links{{position:static;background:#0e1626ee;padding:10px;border-radius:12px;z-index:4}}
h2{{color:#f2b705;border-bottom:3px solid #0e7c86;padding-bottom:6px}}
/* dyslexia-first default v2026-12-28 */
body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif!important;letter-spacing:.01em;word-spacing:normal;line-height:1.55;text-align:left}}
body.fancy{{font-family:Georgia,serif!important}}
p,li{{max-width:75ch}}
p{{margin:0 0 .7em}}
li{{margin-bottom:.45em}}
h1,h2,h3{{line-height:1.3;letter-spacing:.01em;text-align:left}}
h2{{margin-top:1em}} ul{{margin:.4em 0}} li{{margin-bottom:.3em}}
.verbar,.links{{position:static!important}}
.verbar{{display:inline-block;font-size:.8em;padding:2px 8px;margin:2px 0;border:0;background:none}}
.links{{padding:4px 8px;margin:4px 0;font-size:.88em}} h1{{font-size:1.3em!important;padding:6px 10px!important;margin:0!important}} button,input{{font-size:16px;padding:7px 12px}} input{{margin:4px 0}} :focus-visible{{outline:3px solid currentColor;outline-offset:2px}}
</style></head><body id="top">
<h1>🔬 iDee süvauuringud</h1>
<p class="verbar"><b>Versioon 11 · uuendusi 11</b> · 2026-12-28 · <a href="vana-v10.html">vana v10</a> · <a href="#top">↑ üles</a></p>
<p>Kõik süvauuringud ühel lehel: mida täpselt otsiti, milliseid sarnaseid ideid teised juba mõtlesid ja millist koodi uuriti (litsents + otsus). Iga ~3 tunni tagant üks klaster sügavuti, vanim ees. Põhjatäht: igaüks postitab oma idee otse meie lehelt — uuring toidab kaarte, ei lukusta kunagi ust.</p>
<p><b>{len(clusters)} klastrit · {len(runs)} jooksu · {total_q} täpset otsingut kirjas.</b> Viimane jooks: {E(latest.get('cluster_id',''))} {E((latest.get('started_at') or '')[:16].replace('T',' '))}.</p>
<p class="links"><b>Seotud infolehed:</b>
<a href="https://idee-info-eesti1.vercel.app/">🗺️ Info koondleht + Kuidas paremaks?</a>
<a href="https://idee-ligipaas-eesti1.vercel.app/">Ligipääsuteed ja AI-radarid</a>
<a href="https://idee-tere-eesti1.vercel.app/">Tere, uus AI (taustakiri)</a>
<a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside ja bugid</a>
<a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata ideed</a>
<a href="https://idee-zip-tests-eesti1.vercel.app/">Zip-tests (Kindad, Meigo)</a></p>
<p><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button> <button onclick="document.body.classList.toggle('fancy')">Ilukiri serif (valikuline)</button></p>
<input id="q" type="search" placeholder="Otsi: CL03, allkiri, Pagefind, litsents, ASiC-E..." oninput="f()">
<h2>⭐ Viimane jooks</h2>
{run_card(latest, hero=True)}
<h2>12 klastrit ja nende seis</h2>
<table><tr><td><b>ID</b></td><td><b>Klaster</b></td><td><b>Seis</b></td><td><b>Viimati sügavuti</b></td></tr>
{cluster_rows}</table>
<h2>Kõik jooksud (uusim ees)</h2>
{''.join(run_card(r) for r in runs[1:])}
<h2>Täielik süntees (dokument 14)</h2>
<div data-search>{detail_html}</div>
<p class="small">Allikad: dokument 14 (deep research lineage) + research-lineage.json. Leht genereeritakse neist; uuendatakse iga jooksuga. Avalik, aga noindex.</p>
<script>
function f(){{const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('[data-search]').forEach(el=>{{el.style.display=el.textContent.toLowerCase().includes(q)?'':'none'}})}}
</script></body></html>
"""
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; runs", len(runs), "queries", total_q)
