#!/usr/bin/env python3
"""Generate ligipaas/index.html from doc 25 (access routes philosophy+tech).
Publish-by-default + AI-radar rule (owner 2026-12-28): chat copy may stay,
never the only copy. Regenerate + redeploy when doc 25 changes.
Secret-scans doc 25 first; refuses to build on token shapes."""
import html, pathlib, re, sys

ROOT = pathlib.Path.home() / "workspace"
DOC = ROOT / "goals/startupideas-idee-catalogue-build/files/25-ligipaasuteede-filosoofia-ja-tehnoloogia.md"
OUT = ROOT / "startupideas-idee/zip-tests/ligipaas/index.html"
doc = DOC.read_text(encoding="utf-8")
E = html.escape

SECRET = [r"gh[pousr]_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}",
          r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}",
          r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"]
hits = sum(len(re.findall(p, doc)) for p in SECRET)
if hits:
    sys.exit(f"REFUSING: {hits} secret shapes in doc 25")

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
            if in_list and out and out[-1].endswith("</li>"):
                out[-1] = out[-1][:-5] + " " + md_inline(line.strip()) + "</li>"
            elif out and out[-1].startswith("<p>") and out[-1].endswith("</p>"):
                out[-1] = out[-1][:-4] + " " + md_inline(line.strip()) + "</p>"
            else:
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
    hero = " hero" if parts[i].startswith("## 7.") else ""
    cards.append(f'<section class="card{hero}" data-search>{md_block(parts[i] + body)}</section>')

page = f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Ligipääsuteed ja AI-radarid — iDee</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:1120px;margin:0 auto;padding:14px 20px;line-height:1.55;font-size:17px;letter-spacing:.01em;word-spacing:normal;text-align:left}}
body.big{{font-size:23px;line-height:1.95;letter-spacing:.04em;word-spacing:.08em}}
.card{{border:2px solid #333;border-radius:16px;padding:12px 16px;margin:10px 0}}
.hero{{border-width:4px;background:#fffbe8}}
button,input{{font-size:18px;padding:12px 16px;border-radius:10px}}
input{{width:100%;box-sizing:border-box;margin:10px 0}}
a{{font-weight:600}} .links a{{margin-right:16px}} .small{{color:#4c5540;font-size:.88em}}
.verbar{{position:static;background:#fffbe8;border:2px solid #333;border-radius:12px;padding:8px 14px;z-index:5}}
table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #999;padding:8px;vertical-align:top;text-align:left}}

body{{background:#f6f1e3;color:#26301f;max-width:1120px;}}
h1{{background:#2f6b3a;color:#fff8e6;padding:12px 18px;border-radius:8px 32px 8px 32px;font-size:1.55em;margin:8px 0;box-shadow:6px 6px 0 #e07a2f}}
.card{{background:#fffdf4;border:2px dashed #2f6b3a;border-radius:14px;box-shadow:0 4px 0 #d8cfae}}
.hero{{background:#fff3d6;border:3px solid #e07a2f}}
a{{color:#1d5c8a}}.verbar{{background:#26301f;color:#ffe9b8;border-color:#e07a2f}}.verbar a{{color:#ffb26b}}
input{{background:#fff;border:2px solid #2f6b3a}}
button{{background:#a64e0f;color:#fff;border:0;font-weight:700}}
td,th{{border-color:#b9ac7f}}tr:nth-child(even) td{{background:#f1ead2}}
.links{{position:static;background:#f6f1e3ee;padding:10px;border:2px dashed #e07a2f;border-radius:12px;z-index:4}}
h2{{color:#2f6b3a}}h3{{color:#9c4a0e}}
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
<h1>🧭 Ligipääsuteed ja AI-radarid</h1>
<p class="verbar"><b>Versioon 10 · uuendusi 10</b> · 2026-12-28 · <a href="vana-v9.html">vana v9</a> · <a href="#top">↑ üles</a></p>
<p>Filosoofia ↔ tehnoloogia paarid: kuidas info liigub punktist A punkti B läbi AI-de ja hoppide, mis on olemas, mis jäljed eelmistest arvutitest, kus on lüngad — ja millised AI-radarid meil juba signaale sondavad. Chatikoopia võib jääda, aga kunagi mitte ainsa koopiana: see leht + GitHub + Drive on koopiad.</p>
<p class="links"><b>Seotud infolehed:</b>
<a href="https://idee-info-eesti1.vercel.app/">🗺️ Info koondleht + Kuidas paremaks?</a>
<a href="https://idee-uuringud-eesti1.vercel.app/">Süvauuringud</a>
<a href="https://idee-tere-eesti1.vercel.app/">Tere, uus AI (taustakiri)</a>
<a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside ja bugid</a>
<a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata ideed</a>
<a href="https://idee-zip-tests-eesti1.vercel.app/">Zip-tests (Kindad, Meigo)</a></p>
<p><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button> <button onclick="document.body.classList.toggle('fancy')">Ilukiri serif (valikuline)</button></p>
<input id="q" type="search" placeholder="Otsi: radar, Zulip, mesh, SWORD, hop, lünk..." oninput="f()">
<div data-search>{intro}</div>
{''.join(cards)}
<p class="small">Allikas: dokument 25 (ligipääsuteede filosoofia ja tehnoloogia). Leht genereeritakse sellest skriptiga build_ligipaas.py; uuendatakse dokumendi muutumisel. Avalik, aga noindex. Saladusi siin ei ole — võtmed elavad mujal.</p>
<script>
function f(){{const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('[data-search]').forEach(el=>{{el.style.display=el.textContent.toLowerCase().includes(q)?'':'none'}})}}
</script></body></html>
"""
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; sections", len(cards), "; secret shapes 0")
