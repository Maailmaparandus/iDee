#!/usr/bin/env python3
"""Generate ligipaas/index.html from doc 25 (access routes philosophy+tech).
v11 (2026-12-28, owner screenshot anger): FULL screen width, TWO columns desktop,
dense 15px/1.45, compact route-map sections (no huge sparse dashed cards),
FULL doc 25 text (nothing dropped), visible version history v1..current with
honest labels incl. bad versions as õppetund (intermediate no-info-change
versions stay and are shown). v1 restored from GitHub Maailmaparandus/iDee
earliest docs/ligipaas commit 3c4b147458 (was missing on disk/live/Drive).
Publish-by-default + AI-radar rule: chat copy may stay, never the only copy.
Secret-scans doc 25 first; refuses to build on token shapes."""
import html, pathlib, re, sys

ROOT = pathlib.Path.home() / "workspace"
DOC = ROOT / "goals/startupideas-idee-catalogue-build/files/25-ligipaasuteede-filosoofia-ja-tehnoloogia.md"
OUT = ROOT / "startupideas-idee/zip-tests/ligipaas/index.html"
VERSION = 12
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
                out.append('<div class="tw"><table>'); in_table, first_row = True, True
            tag = "th" if first_row else "td"; first_row = False
            out.append("<tr>" + "".join(f"<{tag}>{md_inline(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table></div>"); in_table = False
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
    if in_table: out.append("</table></div>")
    return "\n".join(out)

parts = re.split(r"(?m)^(## .*)$", doc)
intro = md_block(parts[0])
sections = []
for i in range(1, len(parts), 2):
    body = parts[i + 1] if i + 1 < len(parts) else ""
    wide = " wide" if parts[i].startswith("## 7.") else ""
    sections.append(f'<section class="sec{wide}" data-search>{md_block(parts[i] + body)}</section>')

# Honest version history, derived 2026-12-28 from file diffs + GitHub commits.
# Intermediate versions where INFO did not change stay and are shown (owner rule):
# they are evidence of how bad design/mess was produced. Never hide/delete them.
HISTORY = [
 (1, "info + disain", "esma-deploy, doc 25 täistekst esimest korda lehel",
  "õppetund: 900px kitsas veerg, versioonimärk puudus; fail oli kettalt/live'ist/Drive'ist kadunud, taastatud 2026-12-28 GitHubi varaseimast commitist 3c4b147458"),
 (2, "info", "tere-lehe link lisandus",
  "õppetund: ikka 900px kitsas, parem pool ekraanist tühi"),
 (3, "info + disain", "versioonimärk + render-check + loendamisreegel (iga deploy = +1)",
  "õppetund: kleepuv riba võis sisu katta, ikka 900px kitsas"),
 (4, "ainult disain", "maksimum-disain, marsruudikaardi ilme",
  "õppetund: suured hõredad katkendjoonega kaardid, kleepuv riba, kitsas"),
 (5, "info", "info-koondlehe link lisandus, CSS jäi samaks",
  "õppetund: disaini vead parandamata, ainult link juurde"),
 (6, "ainult disain", "düsleksia-esikohal: sans, mõõdukas vahe 0.01em, kleepuvaid ribasid ei ole, serif ainult valikuna",
  "õppetund: ikka 900px kitsas, pool ekraani tühi"),
 (7, "ainult disain", "tihedus tasakaalu: 16.5px/1.55, laius 1120px",
  "õppetund: ikka kitsas keskel, suured hõredad kaardid jäid"),
 (8, "disain, info kadus", "versiooniriba lühendati üheks reaks",
  "õppetund: loendamis- ja ajaloo-info kadus uuest versioonist (1411 → 1363 sõna) — uus versioon ei tohi vana infot maha jätta"),
 (9, "ainult disain, info muutuseta", "kiri 17px, reavahe ja rea laius kohendatud",
  "õppetund: vaheversioon ilma info muutuseta; kitsas ja hõre jäi alles"),
 (10, "ainult disain, info muutuseta", "tihedam päis, taustapunktid maha, kontrast parandatud",
  "õppetund: omaniku ekraanipildil ikka kitsas sisu, parem pool tühi, suured hõredad kaardid, versiooniajalugu lehel nähtamatu — sellest sai v11"),
 (11, "disain + info", "täislaius, kaks veergu, tihe 15px/1.45, doc 25 täistekst, versiooniajalugu v1..v11 nähtav, v1 taastatud",
  "parandus v10 õppetunnile; vanad versioonid kõik alles ja lingitud"),
 (12, "disain (critic-loop)", "PRAEGUNE: sissejuhatuse sein (~750 märki) kärbitud 2 reaks peasisu ees, v11 paranduse selgitus tõstetud esimesse sektsiooni, mobiilinavigatsioon tihedam, üle 1800px kolm veergu",
  "õppetund: PASS-lehtki võib alata tekstiseinaga — sisu peab kohe algama, selgitus kuulub sektsiooni/ajalukku, mitte ukse ette"),
]
def hist_row(n, kind, what, lesson):
    cell = f"<b>v{n} praegune</b>" if n == VERSION else f'<a href="vana-v{n}.html">v{n}</a>'
    return f"<tr><td>{cell}</td><td>{E(kind)}</td><td>{E(what)}</td><td>{E(lesson)}</td></tr>"
hist_rows = "".join(hist_row(*h) for h in HISTORY)

page = f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Ligipääsuteed ja AI-radarid — iDee</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:#eef2e2;color:#22301c;margin:0;padding:8px 14px 20px;font-size:15px;line-height:1.45;letter-spacing:.01em;word-spacing:normal;text-align:left}}
body.big{{font-size:21px;line-height:1.8;letter-spacing:.03em}}
header{{border-bottom:3px solid #2f6b3a;padding-bottom:6px;margin-bottom:8px}}
h1{{font-size:1.35em;margin:0;color:#1e4d27;display:inline}}
.ver{{font-size:.85em;color:#40512f;margin-left:10px}}
.ver a{{color:#9c4a0e;font-weight:700}}
nav{{font-size:.88em;margin:4px 0}}
nav a{{color:#1d5c8a;font-weight:600;margin-right:14px;white-space:nowrap}}
.tools{{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:4px 0 2px}}
button{{font-size:14px;padding:5px 12px;border:0;border-radius:6px;background:#a64e0f;color:#fff;font-weight:700;cursor:pointer}}
input{{font-size:15px;padding:6px 10px;border:2px solid #2f6b3a;border-radius:6px;flex:1;min-width:220px;background:#fff}}
main{{columns:2;column-gap:26px;column-rule:1px solid #b9c69a}}
@media(max-width:860px){{main{{columns:1}}nav a{{margin-right:8px}}nav{{line-height:1.75;font-size:.84em}}.ver{{display:block;margin:2px 0}}}}
@media(min-width:1800px){{main{{columns:3}}}}
.sec{{break-inside:avoid;border-left:4px solid #2f6b3a;background:#fbfcf4;padding:2px 12px 8px;margin:0 0 14px}}
.sec.wide{{column-span:all;border-left-color:#e07a2f;background:#fff8ea}}
h2{{font-size:1.12em;color:#1e4d27;margin:.55em 0 .3em;line-height:1.3}}
h3{{font-size:1em;color:#9c4a0e;margin:.6em 0 .2em;line-height:1.3}}
p{{margin:0 0 .55em}} ul{{margin:.25em 0 .55em;padding-left:1.25em}} li{{margin-bottom:.28em}}
a{{color:#1d5c8a}} code{{background:#e4ead2;padding:0 3px;border-radius:3px;font-size:.92em}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.93em}}
td,th{{border:1px solid #a9b98a;padding:4px 7px;vertical-align:top;text-align:left}}
th{{background:#2f6b3a;color:#fff8e6}} tr:nth-child(even) td{{background:#f0f3e0}}
.hist{{column-span:all;border:2px solid #2f6b3a;background:#fbfcf4;padding:2px 12px 10px;margin:14px 0}}
.small{{color:#4c5540;font-size:.88em}} :focus-visible{{outline:3px solid #e07a2f;outline-offset:2px}}
</style></head><body id="top">
<header>
<h1>🧭 Ligipääsuteed ja AI-radarid</h1><span class="ver"><b>Versioon {VERSION} · uuendusi {VERSION}</b> · 2026-12-28 · <a href="#versioonid">versioonid v1–v{VERSION}</a> · <a href="#top">↑ üles</a></span>
<nav><b>Seotud infolehed:</b>
<a href="https://idee-info-eesti1.vercel.app/">🗺️ Info koondleht + Kuidas paremaks?</a>
<a href="https://idee-uuringud-eesti1.vercel.app/">Süvauuringud</a>
<a href="https://idee-tere-eesti1.vercel.app/">Tere, uus AI (taustakiri)</a>
<a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside ja bugid</a>
<a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata ideed</a>
<a href="https://idee-zip-tests-eesti1.vercel.app/">Zip-tests (Kindad, Meigo)</a></nav>
<div class="tools"><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button>
<input id="q" type="search" placeholder="Otsi: radar, Zulip, mesh, SWORD, hop, lünk, versioon..." oninput="f()" aria-label="Otsi lehelt"></div>
</header>
<p data-search>Filosoofia ↔ tehnoloogia paarid: kuidas info liigub punktist A punkti B läbi AI-de ja hoppide, kus on lüngad ja millised AI-radarid signaale sondavad. Chatikoopia võib jääda, aga kunagi mitte ainsa koopiana: see leht + GitHub + Drive on koopiad.</p>
<main>
<section class="sec" data-search><h2>25 — Ligipääsuteede filosoofia ja tehnoloogia (paarlehed)</h2><p data-search>Mis on olemas, mis jäljed eelmistest arvutitest, kus on lüngad — ja millised AI-radarid meil juba signaale sondavad. V11 parandus omaniku ekraanipildi peale: sisu enam kitsas ei ole ega parem pool ekraanist tühi — täislaius ja kaks veergu (v12: üle 1800px kolm veergu); suured hõredad kaardid on asendatud tihedate sektsioonide ja tabelitega; versiooniajalugu v1–v{VERSION} on lehel nähtav ja iga vana versioon lingitud, ka need vaheversioonid, kus info ei muutunud ja ainult disain liikus — need on tõend ja õppetund, kuidas halb disain ja segadus tekkis, neid ei peideta ega kustutata. Uus versioon ei jäta vana infot maha: doc 25 täistekst on allpool tervikuna.</p>{intro}</section>
{''.join(sections)}
</main>
<section class="hist" id="versioonid" data-search>
<h2>Versiooniajalugu — kõik versioonid v1–v{VERSION}, igaüks lingitud</h2>
<p>Loendamine: iga deploy = +1 uuendus. Iga versioon jääb alles ja nähtavaks, ka vaheversioonid, kus info ei muutunud — need näitavad ausalt, kuidas halb disain ja segadus tekkis. Halvad versioonid on märgitud õppetunnina, neid ei peideta ega kustutata kunagi. Sildid on tuletatud failide erinevustest ja GitHubi ajaloost 2026-12-28; mida ei teata, seda ei mõelda välja.</p>
<div class="tw"><table><tr><th>Versioon</th><th>Muutuse liik</th><th>Mis muutus</th><th>Õppetund / märge</th></tr>{hist_rows}</table></div>
</section>
<p class="small">Allikas: dokument 25 (ligipääsuteede filosoofia ja tehnoloogia), täistekst tervikuna ülal, sh §7 AI-radarid ja Review-Advance. Leht genereeritakse sellest skriptiga build_ligipaas.py; uuendatakse dokumendi muutumisel ja iga uus versioon lisatakse ajalukku, vana jääb alles. Koopiad: GitHub Maailmaparandus/iDee docs/ligipaas/ ja Drive Startupideas-mirror. Avalik, aga noindex. Saladusi siin ei ole — võtmed elavad mujal.</p>
<script>
function f(){{const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('[data-search]').forEach(el=>{{el.style.display=el.textContent.toLowerCase().includes(q)?'':'none'}})}}
</script></body></html>
"""
# secret scan of final page too
hits = sum(len(re.findall(p, page)) for p in SECRET)
if hits:
    sys.exit(f"REFUSING: {hits} secret shapes in generated page")
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; sections", len(sections), "; version", VERSION, "; secret shapes 0")
