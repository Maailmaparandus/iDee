#!/usr/bin/env python3
"""Generate tere/index.html from doc 28 (background letter for incoming AI).
Publish-by-default + AI-radar rule (owner 2026-12-28): chat copy may stay,
never the only copy. Regenerate + redeploy when doc 28 changes.
Secret-scans doc 28 first; refuses to build on token shapes."""
import html, pathlib, re, sys

ROOT = pathlib.Path.home() / "workspace"
DOC = ROOT / "goals/startupideas-idee-catalogue-build/files/28-taustakiri-uuele-aile-kusimustik-ja-suvainfo.md"
OUT = ROOT / "startupideas-idee/zip-tests/tere/index.html"
doc = DOC.read_text(encoding="utf-8")
E = html.escape

SECRET = [r"gh[pousr]_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}",
          r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}",
          r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"]
hits = sum(len(re.findall(p, doc)) for p in SECRET)
if hits:
    sys.exit(f"REFUSING: {hits} secret shapes in doc 28")

def md_inline(s):
    s = E(s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"(?<!href=\")(?<!>)(https?://[^\s<\)]+)", r'<a href="\1">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

def md_block(text):
    out, in_list, in_table, first_row = [], False, False, False
    for line in text.splitlines():
        line = line.rstrip()
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                out.append("<table>"); in_table, first_row = True, True
            tag = "th" if first_row else "td"; first_row = False
            out.append("<tr>" + "".join(f"<{tag}>{md_inline(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table>"); in_table = False
        m = re.match(r"^(#{2,3}) (.*)", line)
        if m:
            if in_list: out.append("</ul>"); in_list = False
            lvl = "h2" if len(m.group(1)) == 2 else "h3"
            out.append(f"<{lvl}>{md_inline(m.group(2))}</{lvl}>")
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

# wrap each ## section in a searchable card
parts = re.split(r"(?m)^(## .*)$", doc)
intro = md_block(parts[0])
cards = []
for i in range(1, len(parts), 2):
    body = parts[i + 1] if i + 1 < len(parts) else ""
    hero = " hero" if parts[i].startswith("## F.") else ""
    cards.append(f'<section class="card{hero}" data-search>{md_block(parts[i] + body)}</section>')

page = f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Tere tulemast, uus AI — taustakiri ja küsimustik</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:1120px;margin:0 auto;padding:14px 20px;line-height:1.55;font-size:16.5px;letter-spacing:.01em;word-spacing:normal;text-align:left}}
body.big{{font-size:23px;line-height:1.95;letter-spacing:.04em;word-spacing:.08em}}
.card{{border:2px solid #333;border-radius:14px;padding:12px 16px;margin:12px 0}}
.hero{{border-width:4px;background:#fffbe8}}
button,input{{font-size:18px;padding:12px 16px;border-radius:10px}}
input{{width:100%;box-sizing:border-box;margin:10px 0}}
a{{font-weight:600}} .links a{{margin-right:16px}} .small{{opacity:.75;font-size:.85em}}
.verbar{{position:static;background:#fffbe8;border:2px solid #333;border-radius:12px;padding:8px 14px;z-index:5}}
table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #999;padding:8px;vertical-align:top;text-align:left}}

body{{background:#f3eafd;color:#2c2145;max-width:1120px;font-family:system-ui,sans-serif}}
h1{{background:linear-gradient(120deg,#6d3bd1,#b04fd8);color:#fff;padding:18px 22px;border-radius:20px;font-size:1.9em;box-shadow:0 12px 28px #6d3bd155}}
.card{{background:#fff;border:2px solid #c9b3f2;border-radius:24px;box-shadow:0 8px 20px #6d3bd122}}
.hero{{background:#fff7e0;border-color:#f2b705}}
a{{color:#6d3bd1}}.verbar{{background:#fff;border-color:#6d3bd1;color:#2c2145}}
input{{background:#fff;border:2px solid #c9b3f2;font-family:inherit}}
button{{background:#6d3bd1;color:#fff;border:0;font-weight:700;font-family:inherit}}
.links{{position:static;background:#f3eafdee;padding:10px;border-radius:16px;z-index:4}}
h2{{color:#6d3bd1;font-size:1.6em}}h3{{color:#8a2fb8}}
/* dyslexia-first default v2026-12-28 */
body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif!important;letter-spacing:.01em;word-spacing:normal;line-height:1.55;text-align:left}}
body.fancy{{font-family:Georgia,serif!important}}
p,li{{max-width:82ch}}
p{{margin:0 0 1.1em}}
li{{margin-bottom:.45em}}
h1,h2,h3{{line-height:1.3;letter-spacing:.01em;text-align:left}}
h2{{margin-top:1.6em}}
.verbar,.links{{position:static!important}}
</style></head><body id="top">
<h1>👋 Tere tulemast, uus AI</h1>
<p class="verbar"><b>Versioon 6 · uuendusi 6</b> · uuendatud 2026-12-28 · loendamine: iga deploy = +1 (v1 esma-deploy + v2 versioonimärk/render-check + v3 maksimum-disain (kiri sõbrale) + v4 info-koondlehe link + v5 düsleksia-esikohal: sans, mõõdukas vahe (0.01em/1.6), rida max 65 märki, kleepuvaid ribasid ei ole + v6 tihedam: rohkem teksti ekraanitäie kohta, 16.5px/1.55, laiem veerg) · <a href="vana-v5.html">vana versioon v5</a> · <a href="#top">↑ üles</a></p>
<p>Taustakiri, küsimustik ja süvainfo sissetulevale AI-le: omanik ja kuidas teda lugeda, mis olemas ja kus, mis millega ühendatud, olulised leiud ja tapetud suunad, avatud klikid — ja 40 küsimust, millele vastata ja osi valmis ehitada. Eesmärk: AI-d otse ühenduses, mitte ümber nurga.</p>
<p class="links"><b>Seotud infolehed:</b>
<a href="https://idee-info-eesti1.vercel.app/">🗺️ Info koondleht + Kuidas paremaks?</a>
<a href="https://idee-uuringud-eesti1.vercel.app/">Süvauuringud</a>
<a href="https://idee-ligipaas-eesti1.vercel.app/">Ligipääsuteed ja AI-radarid</a>
<a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside ja bugid</a>
<a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata ideed</a>
<a href="https://idee-zip-tests-eesti1.vercel.app/">Zip-tests (Kindad, Meigo)</a></p>
<p><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button> <button onclick="document.body.classList.toggle('fancy')">Ilukiri serif (valikuline)</button></p>
<input id="q" type="search" placeholder="Otsi: küsimus, radar, C02, trial, MCP, vale uks..." oninput="f()">
<div data-search>{intro}</div>
{''.join(cards)}
<p class="small">Allikas: dokument 28 (taustakiri uuele AI-le). Leht genereeritakse sellest skriptiga build_tere.py; uuendatakse dokumendi muutumisel. Avalik, aga noindex. Saladusi siin ei ole — võtmed elavad mujal.</p>
<script>
function f(){{const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('[data-search]').forEach(el=>{{el.style.display=el.textContent.toLowerCase().includes(q)?'':'none'}})}}
</script></body></html>
"""
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; sections", len(cards), "; secret shapes 0")
