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
*{{box-sizing:border-box}}
body{{margin:0;background:#f4f1e6;color:#17251c;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:17px;line-height:1.55;letter-spacing:.01em;text-align:left;
background-image:linear-gradient(90deg,#14342a 0 14px,transparent 14px)}}
body.big{{font-size:22px;line-height:1.85;letter-spacing:.04em}}
body>*{{max-width:980px;margin-left:56px;margin-right:24px}}
h1{{font-family:ui-monospace,Consolas,monospace;font-size:1.5em;text-transform:uppercase;letter-spacing:.02em;border-bottom:4px solid #14342a;padding:14px 0 8px;margin-top:10px;margin-bottom:6px}}
.verbar{{font-family:ui-monospace,Consolas,monospace;font-size:.85em;background:#14342a;color:#e8f2e4;padding:5px 10px;margin-top:0;margin-bottom:8px}}
.verbar a{{color:#ffd76a}}
.links{{font-size:.92em;border:1px dashed #14342a;padding:6px 10px;background:#fffdf4}}
.links a{{margin-right:14px;color:#0b5cad;font-weight:600}}
.card{{background:transparent;border:0;border-left:6px solid #c98a1b;border-radius:0;box-shadow:none;padding:4px 0 4px 18px;margin:18px 24px 18px 56px}}
.hero{{border-left-color:#14342a;background:#e9e2c8;padding:10px 14px}}
h2{{font-family:ui-monospace,Consolas,monospace;font-size:1.25em;color:#14342a;text-transform:uppercase;border-bottom:1px solid #14342a;padding-bottom:4px;margin-top:1.2em}}
h3{{color:#7a4d00;font-size:1.05em}}
p,li{{max-width:75ch}}p{{margin:0 0 .55em}}li{{margin-bottom:.2em}}
a{{color:#0b5cad;text-underline-offset:3px}}
button{{background:#14342a;color:#fff;border:0;padding:8px 14px;font:inherit;font-weight:700;cursor:pointer}}
input{{font:inherit;padding:8px;border:2px solid #14342a;background:#fffdf4;width:min(520px,90%)}}
table{{border-collapse:collapse}}td,th{{border:1px solid #8a8464;padding:6px 8px;text-align:left;vertical-align:top}}
.small{{color:#4c5548;font-size:.88em}}
@media(max-width:700px){{body>*{{margin-left:28px}}.card{{margin-left:28px}}}}
</style></head><body id="top">
<h1>👋 Tere tulemast, uus AI</h1>
<p class="verbar"><b>Versioon 7 · uuendusi 7</b> · 2026-12-28 · <a href="vana-v6.html">vana v6</a> · <a href="#top">↑ üles</a></p>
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
