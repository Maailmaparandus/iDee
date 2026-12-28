#!/usr/bin/env python3
"""Generate uuringud/index.html — FULL data, full width, two columns.
v12 (owner 2026-12-28): narrow/sparse not acceptable; version history v1..current
visible ON page with honest labels incl. bad versions as õppetund; new version
never drops old info — full doc 14 + full research-lineage.json fields expandable.
Regenerate + redeploy after each run. Old index must be copied to vana-v<N>.html first.
"""
import html, json, re, pathlib, datetime

ROOT = pathlib.Path.home() / "workspace"
DOC = ROOT / "goals/startupideas-idee-catalogue-build/files/14-deep-research-lineage-similar-ideas-code.md"
LIN = ROOT / "startupideas-idee/data/research-lineage.json"
OUT = ROOT / "startupideas-idee/zip-tests/uuringud/index.html"
VERSION = 15
E = html.escape
d = json.loads(LIN.read_text(encoding="utf-8"))
doc = DOC.read_text(encoding="utf-8")

# (version, type, label, lesson-or-empty, href-or-None)
HISTORY = [
 (1,"info","esma-deploy: kogu lineage ühel lehel","õppetund: kitsas 900px veerg, pool ekraani tühi, versioonimärk puudus. Taastatud GitHubi varaseimast commitist (8f823c9)","vana-v1.html"),
 (2,"info","ligipääsuteede lehe link lisati (üks link)","FAIL KADUNUD: ei ole kettal, live'is, GitHubis ega Drive'is — aus märge, ei teeselda taastamist",None),
 (3,"info","tere-lehe link lisati (üks link)","õppetund: ikka kitsas 900px, suured hõredad kaardid","vana-v3.html"),
 (4,"design","versioonimärk + render-check reegel; info sama","õppetund: kleepuvad (sticky) ribad kattusid sisuga","vana-v4.html"),
 (5,"ainult design","maksimum-disain: tume uurimislabor; info sama","õppetund: ilus, aga hõre — suured kaardid, kitsas veerg","vana-v5.html"),
 (6,"info","info-koondlehe link lisati (üks link)","õppetund: üks link = terve uus versioon, sisu ei kasvanud","vana-v6.html"),
 (7,"design","düsleksia-esikohal: sans, mõõdukas vahe 0.01em/1.6, rida max 65 märki, kleepuvaid ribasid ei ole; serif valikuks","õppetund: 65ch rida jättis parema poole ekraanist tühjaks","vana-v7.html"),
 (8,"design","tihedus tasakaalu: 16.5px/1.55/82ch, ekraanitäis mahutab rohkem teksti; info sama","õppetund: ikka max-width 1120px — lai ekraan jäi kasutamata","vana-v8.html"),
 (9,"info KADUS","versiooniriba ajalugu kärbiti ära (−52 sõna)","õppetund: ajalugu peideti — omaniku reegel: kunagi ei peida ega kustuta piinlikke versioone","vana-v9.html"),
 (10,"ainult design","kirjasuurus 17px; info sõna-sõnalt sama mis v9","õppetund: versioon ilma uue infota","vana-v10.html"),
 (11,"ainult design","CSS-korrastus; info sõna-sõnalt sama mis v9/v10","õppetund: kolm versiooni järjest sama sisuga, ikka kitsas ja hõre","vana-v11.html"),
 (12,"info + design","täislaius, kaks veergu, tihe laborimärkmik; kogu dokument 14 + kogu JSON täisandmetena; versiooniajalugu tabelina lehel","õppetund: 137KB ei mahtunud ühe argumendi piirangusse (~128KB)","vana-v12.html"),
 (13,"ainult design","märgistus kergem, info sama mis v12, et fail mahuks tööriistade piirangusse","õppetund: täisandmed = suur fail; ja eraldaja · asendati | märgiga, teiste lehtede versioonilugeja ei tundnud märki ära","vana-v13.html"),
 (14,"ainult design","versioonimärgi eraldaja · tagasi, info sama","õppetund: masinloetav märk on leping teiste lehtedega, seda ei dieti","vana-v14.html"),
 (15,"design (critic-loop)","PRAEGUNE: versiooniajalugu lehe põhja (ankur päises jääb), navigeerimislingid ja tööriistad vahedega, viimane jooks avatud ja vanemad kokku pandud, ruudustikutaust teksti tagant maha, tabelid keritavas ümbrises, päis alla 15% ekraanist","õppetund: ajalugu ülal lükkas sisu alla ja iga jooks avatuna tegi lehe seinaks — uusim avatud, ülejäänu ühe klõpsu kaugusel, midagi ei kustutata",None),
]

def md_inline(s):
    s = E(str(s))
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"(?<!href=\")(?<!>)(https?://[^\s<\)]+)", r'<a href="\1">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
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
                out.append('<div class="tw"><table>'); in_table = True
            out.append("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table></div>"); in_table = False
        if line.startswith("### "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h4>{md_inline(line[4:])}</h4>")
        elif line.startswith("## "):
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<h3>{md_inline(line[3:])}</h3>")
        elif line.startswith("# "):
            out.append(f"<h3>{md_inline(line[2:])}</h3>")
        elif re.match(r"^\s*[-*] ", line) or re.match(r"^\d+\. ", line):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{md_inline(re.sub(r'^\\s*([-*]|\\d+\\.) ', '', line))}</li>")
        elif line.strip():
            if in_list: out.append("</ul>"); in_list = False
            out.append(f"<p>{md_inline(line)}</p>")
    if in_list: out.append("</ul>")
    if in_table: out.append("</table></div>")
    return "\n".join(out)

KEYS = {"name":"nimi","url":"url","same_as_ours":"sama","different":"erinev",
 "alive_or_dead_evidence":"elus/surnud","steal":"võta","avoid":"väldi","repo":"repo",
 "licence":"litsents","stack":"stack","activity_evidence":"aktiivsus",
 "reusable_parts":"taaskasutus","risks":"riskid","verdict":"otsus","title":"pealkiri","kind":"liik"}
def generic(v):
    """Render ANY JSON value fully — nothing dropped."""
    if isinstance(v, dict):
        if not v: return "<i>tühi</i>"
        return "; ".join(f"{E(KEYS.get(str(k),str(k)))}: {generic(x)}" for k, x in v.items())
    if isinstance(v, list):
        if not v: return "<i>tühi nimekiri</i>"
        if all(not isinstance(x, (dict, list)) for x in v):
            return ", ".join(generic(x) for x in v)
        return "".join(f"<p>{generic(x)}" for x in v)
    if isinstance(v, str) and v.startswith("http"):
        return f'<a href="{E(v)}">{E(v.split("/")[2])}</a>'
    return md_inline(v)

clusters = d["clusters"]
runs = sorted(d["runs"], key=lambda r: r.get("started_at", ""), reverse=True)
latest = runs[0]
total_q = sum(len(r.get("queries_exact") or []) or r.get("queries_count", 0) for r in runs)
total_sim = sum(len(r.get("similar_by_others") or []) or r.get("similar_by_others_count", 0) for r in runs)
total_code = sum(len(r.get("code_investigated") or []) or r.get("code_investigated_count", 0) for r in runs)
total_src = sum(len(r.get("sources_opened") or []) for r in runs)

def run_entry(r, hero=False):
    q = r.get("queries_exact") or []
    qn = len(q) or r.get("queries_count", 0)
    date = (r.get("started_at") or "")[:16].replace("T", " ")
    h = [f'<div class="e{" hero" if hero else ""}" data-s id="{E(r.get("run_id",""))}">']
    h.append(f"<h3>{'⭐ Viimane jooks: ' if hero else ''}{E(r.get('cluster_id',''))} · {E(date)} "
             f"<span class=t>{qn} otsingut</span><span class=t>{len(r.get('similar_by_others') or []) or r.get('similar_by_others_count',0)} sarnast teistel</span>"
             f"<span class=t>{len(r.get('code_investigated') or []) or r.get('code_investigated_count',0)} koodibaasi</span>"
             f"<span class=t>{len(r.get('sources_opened') or [])} allikat avatud</span></h3>")
    h.append(f"<p class=m>{E(r.get('run_id',''))}</p>")
    # every field, in a sensible order, generic = full
    order = ["idea_ids","status","merged_at","fragments","queries_count","similar_by_others_count",
             "code_investigated_count","sources_opened","similar_by_others","code_investigated",
             "counter_idea","advance_now","advance_next_cards","next_queries","dedupe_notes"]
    labels = {"idea_ids":"ID-d","status":"Seis","merged_at":"Ühendatud","fragments":"Fragmendid",
      "queries_count":"Otsingute arv (kirjas)","similar_by_others_count":"Sarnaste arv (kirjas)",
      "code_investigated_count":"Koodibaaside arv (kirjas)","sources_opened":"Allikad",
      "similar_by_others":"Sarnased teistel",
      "code_investigated":"Uuritud kood",
      "counter_idea":"Vastuidee","advance_now":"Edasiminek",
      "advance_next_cards":"Järgmised kaardid","next_queries":"Järgmised otsingud","dedupe_notes":"Dedupe-märkmed"}
    seen = {"run_id","started_at","cluster_id","queries_exact"}
    for k in order:
        if k in r and r[k] not in (None, "", [], {}):
            seen.add(k)
            body = generic(r[k])
            if k in ("sources_opened","similar_by_others","code_investigated","next_queries"):
                h.append(f"<details{' open' if hero else '' }><summary>{labels[k]}</summary>{body}</details>")
            else:
                h.append(f"<h4>{labels[k]}</h4>{body}")
    for k, v in r.items():  # any future field: never dropped
        if k not in seen and v not in (None, "", [], {}):
            h.append(f"<h4>{E(k)}</h4>{generic(v)}")
    if q:
        h.append("<details><summary>Täpsed otsingud (" + str(len(q)) + ")</summary><ol class=m>" +
                 "".join(f"<li>{E(x)}</li>" for x in q) + "</ol></details>")
    h.append("</div>")
    return "\n".join(h)

cluster_rows = "".join(
    f'<tr><td class=m><b>{E(c["id"])}</b></td><td><b>{E(c["name"])}</b></td>'
    f'<td>{E(c.get("status",""))}</td><td>{E((c.get("last_deep") or "")[:16].replace("T"," "))}</td>'
    f'<td>{generic(c.get("covers"))}</td><td>{generic(c.get("similar_by_others_to_investigate"))}</td>'
    f'<td>{generic(c.get("code_to_investigate"))}</td></tr>'
    for c in clusters)

hist_rows = "".join(
    f'<tr class="{"cur" if v==VERSION else ""}"><td class=m><b>v{v}</b>{" ⭐ praegune" if v==VERSION else ""}</td>'
    f'<td>{E(t)}</td><td>{(f"<a href={chr(34)}{href}{chr(34)}>vana v{v}</a> · " if href else "")}{E(label)}</td><td>{E(lesson)}</td></tr>'
    for v, t, label, lesson, href in HISTORY)

meta = {k: v for k, v in d.items() if k not in ("clusters", "runs")}
today = datetime.date.today().isoformat()

page = """<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Süvauuringud — iDee deep research lineage</title>
<style>
*{box-sizing:border-box}
body{font-family:system-ui,sans-serif;font-size:15px;line-height:1.45;letter-spacing:.01em;text-align:left;margin:0;padding:8px 14px 20px;color:#e6f2e4;background:#0a120c}
body.big{font-size:21px;line-height:1.8;letter-spacing:.04em}
h1{font-size:1.35em;margin:2px 0;color:#ffe28a}h2{font-size:1.15em;color:#8be08b;border-bottom:2px solid #2e6b34;padding-bottom:3px;margin:14px 0 8px}
h3{font-size:1.02em;margin:4px 0;color:#c8f7c5}h4{margin:8px 0 2px;color:#ffe28a;font-size:.95em}
p{margin:0 0 .5em}ul,ol{margin:.2em 0 .5em;padding-left:1.3em}li{margin-bottom:.25em}
a{color:#7fd4ff;font-weight:600}.m,code{font-family:ui-monospace,Consolas,monospace;font-size:.92em}
.v{background:#ffe28a;color:#191104;border-radius:6px;padding:3px 10px;font-size:.85em;margin:2px 0 6px}
.v a{color:#4a2c00}
button,input{font-size:15px;padding:7px 12px;border-radius:8px}
button{background:#1d5c2a;color:#fff;border:1px solid #8be08b;font-weight:700;cursor:pointer}
input{width:min(640px,100%);background:#0d1a10;color:#fff;border:1px solid #2e6b34}
.c{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:start}
@media(max-width:900px){.c{grid-template-columns:1fr}}
.e{border:1px solid #2e6b34;border-left:5px solid #8be08b;background:#101c12;border-radius:6px;padding:8px 12px;min-width:0;overflow-wrap:anywhere}
.e.hero{border-color:#ffe28a;border-left-color:#ffe28a;background:#1c1a0c}

nav a{margin-right:14px;white-space:nowrap}.tools{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;background:#101c12}td{border:1px solid #2e6b34;padding:5px 8px;vertical-align:top;overflow-wrap:anywhere}
tr:nth-child(even) td{background:#142416}tr.u td{background:#2a2410;color:#fff3c4}
details{margin:4px 0}summary{cursor:pointer;font-weight:700;color:#8be08b}
.d{columns:2;column-gap:28px}.d h3{break-after:avoid}@media(max-width:900px){.d{columns:1}}
:focus-visible{outline:3px solid #ffe28a}
</style></head><body id="top">
<h1>🔬 iDee süvauuringud — laborimärkmik (täisandmed)</h1>
<p class=v><b>Versioon __V__ · uuendusi __V__</b> · uuendatud __TODAY__ · loendamine: iga deploy = +1 · kõik versioonid v1–v__V__ allpool tabelis lingitud, ka halvad õppetunnina · <a href="#ajalugu">versiooniajalugu</a> · <a href="#top">↑ üles</a></p>
<p>Kõik süvauuringud ühel lehel: mida täpselt otsiti, sarnased ideed teistel, uuritud kood (litsents + otsus). <b>__NC__ klastrit · __NR__ jooksu · __NQ__ täpset otsingut kirjas · __NSIM__ sarnast teistel · __NCODE__ koodibaasi · __NSRC__ avatud allikat.</b> Viimane jooks: __LATEST__.</p>
<details><summary>Kuidas lehte lugeda (täistekst)</summary><p>Kõik süvauuringud ühel lehel: mida täpselt otsiti, sarnased ideed teistel, uuritud kood (litsents + otsus). Iga ~3h üks klaster sügavuti, vanim ees. Põhjatäht: igaüks postitab oma idee otse meie lehelt — uuring toidab kaarte, ei lukusta kunagi ust. <b>__NC__ klastrit · __NR__ jooksu · __NQ__ täpset otsingut kirjas · __NSIM__ sarnast teistel · __NCODE__ koodibaasi · __NSRC__ avatud allikat.</b> Viimane jooks: __LATEST__. Väljad: sama=same_as_ours, erinev=different, elus/surnud=alive_or_dead_evidence, võta=steal, väldi=avoid, litsents=licence, aktiivsus=activity_evidence, taaskasutus=reusable_parts, riskid=risks, otsus=verdict, pealkiri=title, liik=kind. Uus versioon ei kustuta kunagi vana infot — ainult lisab ja laiendab; vanad versioonid jäävad alles ka siis, kui info ei muutunud, tõendina kuidas halb disain/mess tekkis.</p></details>
<nav><b>Seotud infolehed:</b>
<a href="https://idee-info-eesti1.vercel.app/">🗺️ Info koondleht + Kuidas paremaks?</a>
<a href="https://idee-ligipaas-eesti1.vercel.app/">Ligipääsuteed ja AI-radarid</a>
<a href="https://idee-tere-eesti1.vercel.app/">Tere, uus AI (taustakiri)</a>
<a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside ja bugid</a>
<a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata ideed</a>
<a href="https://idee-zip-tests-eesti1.vercel.app/">Zip-tests (Kindad, Meigo)</a></nav>
<p class=tools><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button>
<button onclick="document.querySelectorAll('details').forEach(x=>x.open=true)">Ava kõik</button>
<button onclick="document.querySelectorAll('details').forEach(x=>x.open=false)">Sulge kõik</button>
<input id="q" type="search" placeholder="Otsi: CL03, Pagefind, litsents..." oninput="f()"></p>
<h2>⭐ Viimane jooks</h2>
<div class=c>__HERO__
<div class="e" data-s><h3>Registri metaandmed (JSON päis)</h3>__META__</div></div>
<h2>__NC__ klastrit ja nende seis (täisandmed)</h2>
<div class=tw><table><tr><td><b>ID</b></td><td><b>Klaster</b></td><td><b>Seis</b></td><td><b>Viimati sügavuti</b></td><td><b>Katab</b></td><td><b>Sarnased teistel — uurida</b></td><td><b>Kood — uurida</b></td></tr>
__CLUSTERS__</table></div>
<h2>Kõik jooksud (uusim ees, täisandmed)</h2>
<div class=c>__RUNS__</div>
<h2>Täielik süntees — dokument 14 TERVIKUNA</h2>
<div class=d data-s>__DOC__</div>
<h2 id="ajalugu">📜 Versiooniajalugu v1–v__V__ (kõik lingitud, halvad õppetunnina — midagi ei peideta)</h2>
<div class=tw><table><tr><td><b>Versioon</b></td><td><b>Tüüp</b></td><td><b>Mis muutus</b></td><td><b>Õppetund / aus märge</b></td></tr>
__HIST__</table></div>
<p>Allikad: dokument 14 tervikuna + research-lineage.json kõik väljad; genereerib build_uuringud.py. Avalik, noindex. Duubel: GitHub docs/uuringud/ + Drive Startupideas-mirror.</p>
<script>
function f(){const q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('[data-s]').forEach(e=>{const h=e.textContent.toLowerCase().includes(q);e.style.display=h?'':'none';if(q&&h)e.querySelectorAll('details').forEach(x=>x.open=true)})}
</script></body></html>
"""
page = (page.replace("__V__", str(VERSION)).replace("__TODAY__", today)
        .replace("__NC__", str(len(clusters))).replace("__NR__", str(len(runs)))
        .replace("__NQ__", str(total_q)).replace("__NSIM__", str(total_sim))
        .replace("__NCODE__", str(total_code)).replace("__NSRC__", str(total_src))
        .replace("__LATEST__", E(latest.get("cluster_id","")) + " " + E((latest.get("started_at") or "")[:16].replace("T"," ")))
        .replace("__HIST__", hist_rows).replace("__HERO__", run_entry(latest, hero=True))
        .replace("__META__", generic(meta)).replace("__CLUSTERS__", cluster_rows)
        .replace("__RUNS__", "".join(run_entry(r) for r in runs[1:]))
        .replace("__DOC__", md_block(doc)))
page = re.sub(r'<a href="(https?://[^"]+)">\1</a>', r'<a href="\1">↗</a>', page)
for _t in ("li","p","td","tr"):
    page = page.replace(f"</{_t}>", "")
page = re.sub(r">\s+<", "><", page)
page = re.sub(r"\s+", " ", page)
page = re.sub(r' (class|id|href|charset|content|oninput)="([A-Za-z0-9_.,:/#-]+)"', r" \1=\2", page)
page = page.replace("</body></html>", "").replace("·","|").replace("—","-").replace("↗","»")
page = page.replace(f"Versioon {VERSION} | uuendusi {VERSION}", f"Versioon {VERSION} · uuendusi {VERSION}")
assert not re.search(r"(ghp_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9]{20,})", page), "secret shape!"
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; version", VERSION, "runs", len(runs), "queries", total_q)
