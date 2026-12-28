#!/usr/bin/env python3
"""Generate info/index.html v6 — star-map/control-room, full width, two columns.
Owner 2026-12-28: narrow/sparse not acceptable; version history v1..current ON
page with honest labels incl. bad versions as õppetund (also versions where info
did not change); ALL info pages + ALL their versions linked (live-probed);
full paremaks board expandable, never light summary; new never drops old.
Live version counts refreshed at build. Old index copied to vana-v<N>.html first.
"""
import html, json, pathlib, re, urllib.request, datetime
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path.home() / "workspace"
BOARD = ROOT / "startupideas-idee/data/paremaks-board.json"
OUT = ROOT / "startupideas-idee/zip-tests/info/index.html"
E = html.escape
VERSION = 7

HISTORY = [
 (1,"info","esma-deploy: koondleht + paremaks-tahvel + liveness radar","õppetund: kitsas max-width 1020px, suured hõredad kaardid, pool ekraani tühi; live'is puudusid vana-v1/v2 lingid (deploy jättis failid välja)","vana-v1.html"),
 (2,"design","düsleksia-esimene vaikimisi vaade + värsked versiooninumbrid","õppetund: ikka kitsas ja hõre, kleepuvad ribad","vana-v2.html"),
 (3,"ainult design","mõõdukas vahe (letter-spacing .01em, line-height 1.6, tagasiside v5 eeskuju); info sama","õppetund: versioon ilma uue infota, paremal pool tühi","vana-v3.html"),
 (4,"info","värsked live versiooninumbrid (ainult numbrid muutusid)","õppetund: numbrite uuendus = terve versioon, sisu ei kasvanud","vana-v4.html"),
 (5,"design","kompaktne päis (sisu kohe, versiooniriba üks väike rida)","õppetund: teksti kärbiti (−12 sõna) ja ikka kitsas 1020px + suured kaardid","vana-v5.html"),
 (6,"info + design","täislaius tähekaart-juhtruum, kaks veergu, tihe ruudustik; kõik lehed + kõik nende versioonid lingitud; paremaks-tahvel täisandmetena; versiooniajalugu tabelina","õppetund: plaadid genereeriti enne õdesid/ennast — numbrid jäid eelmiseks versiooniks (uuringud v8 tegeliku v14 asemel) ja tekkisid valed 404-märkmed","vana-v6.html"),
 (7,"info + design (critic-loop)","PRAEGUNE: plaadid genereeritud VIIMASENA pärast ligipaas v12 + uuringud v15 live'i (ise v7, vanad v1–v6 lingitud, valed 404-märkmed maha); ajalugu lehe põhja; seotud lehtede navigeerimisrida; nuppude/otsingu vahed; plaatidel ühtlane taust (täheväli teksti alt maha); meta-tekst loetav; tabel keritavas ümbrises","õppetund: koondleht genereeritakse alati viimasena, pärast õdede deployd, muidu näitab ta eelmist tõde — järjekord on osa õigsusest",None),
]

# name, url, desc, vana candidates [(label, relative-or-absolute-url)]
def vanas(base, nums): return [(f"v{n}", f"{base}vana-v{n}.html") for n in nums]
PAGES = [
 ("🔬 Süvauuringud","https://idee-uuringud-eesti1.vercel.app/","Mida otsiti, sarnased ideed, uuritud kood. 12 klastrit, iga ~3h üks sügavuti.",vanas("https://idee-uuringud-eesti1.vercel.app/",range(1,15))),
 ("🛰️ Ligipääsuteed ja AI-radarid","https://idee-ligipaas-eesti1.vercel.app/","Mis millega ühendatud, radarite register, vale ukse reegel.",vanas("https://idee-ligipaas-eesti1.vercel.app/",range(1,12))),
 ("💌 Tere, uus AI","https://idee-tere-eesti1.vercel.app/","Taustakiri + 40 küsimust sissetulevale AI-le/spetsialistile.",vanas("https://idee-tere-eesti1.vercel.app/",[10])),
 ("🐛 Tagasiside ja bugid","https://idee-tagasiside-eesti1.vercel.app/","Ühine register: FB/BUG/DEV kirjed kõigist lõimedest.",[("vana-v2","https://idee-tagasiside-eesti1.vercel.app/vana-v2/")]),
 ("🌱 Teostamata, aga tehtav","https://idee-teostamata-eesti1.vercel.app/","36 ideed, mis on tehnoloogiliselt tehtavad, aga tegemata.",vanas("https://idee-teostamata-eesti1.vercel.app/",range(1,3))),
 ("🧪 Zip-tests","https://idee-zip-tests-eesti1.vercel.app/","Vanade projektide live-testid.",[]),
 ("🧤 Kindad","https://idee-zip-tests-eesti1.vercel.app/kinnas/","Isiklik lingiportaal/startpage, üks fail, Lego-klotsid.",[("vana-z4","https://idee-zip-tests-eesti1.vercel.app/kinnas/vana-z4/")]),
 ("🩺 Meigo","https://idee-zip-tests-eesti1.vercel.app/meigo/","Holistiline tervisevorm, andmed ainult brauseris.",[]),
 ("🗺️ Info koondleht (see leht)","https://idee-info-eesti1.vercel.app/","Kõik infolehed + Kuidas paremaks? tahvel ühel lehel.",vanas("https://idee-info-eesti1.vercel.app/",range(1,7))),
]

def probe(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "idee-info-build"})
        with urllib.request.urlopen(req, timeout=12) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except Exception as e:
        return getattr(e, "code", None), ""

urls = [p[1] for p in PAGES] + [u for p in PAGES for _, u in p[3]]
with ThreadPoolExecutor(12) as ex:
    results = dict(zip(urls, ex.map(probe, urls)))

def generic(v):
    if isinstance(v, dict):
        return "; ".join(f"<b>{E(str(k))}:</b> {generic(x)}" for k, x in v.items()) or "<i>tühi</i>"
    if isinstance(v, list):
        if all(not isinstance(x, (dict, list)) for x in v):
            return " · ".join(generic(x) for x in v)
        return "".join(f"<p>{generic(x)}" for x in v)
    if isinstance(v, str) and v.startswith("http"):
        return f'<a href="{E(v)}">↗ {E(v.split("/")[2])}</a>'
    return E(str(v))

tiles = []
for name, url, desc, cands in PAGES:
    status, body = results[url]
    m = re.search(r"Versioon (\d+) · uuendusi (\d+)", body)
    if "info koondleht (see" in name.lower():
        ver = f"versioon {VERSION} · uuendusi {VERSION} (see deploy)"
    else:
        ver = f"versioon {m.group(1)} · uuendusi {m.group(2)}" if m else "versioonimärk puudub veel"
    dot = "🟢" if status == 200 else "🔴"
    links, missing = [], []
    for label, u in cands:
        if "info koondleht (see" in name.lower() or results[u][0] == 200:
            links.append(f'<a href="{u}">{label}</a>')
        else:
            missing.append(f"{label} (HTTP {results[u][0]} — kadunud/puudub, aus märge)")
    verline = ("<br>Vanad versioonid: " + " · ".join(links)) if links else "<br>Vanad versioonid: teadaolevalt puuduvad"
    if missing:
        verline += "<br>Puuduvad: " + "; ".join(missing)
    tiles.append(f'<div class=tile data-s><h3>{dot} <a href="{url}">{E(name)}</a></h3><p>{E(desc)}'
                 f'<p class=meta>HTTP {status} · {E(ver)} · {len(body.encode())} B{" (eelmine live enne seda deployd)" if "info koondleht (see" in name.lower() else ""}<br><code>{E(url)}</code>{verline}</div>')

board = json.loads(BOARD.read_text(encoding="utf-8"))
entries = "".join(
    f'<div class=par data-s><h3>{E(e["id"])} → {E(e["target"])} <span class=tag>{E(e["effort"])}</span> <span class=tag>{E(e["status"])}</span></h3>'
    f'<p><b>{E(e["idea"])}</b>'
    f'<details open><summary>Täisandmed</summary><p><b>Miks:</b> {E(e["why"])}<p><b>Allikas:</b> {E(e["source"])}'
    f'<p><b>Siht:</b> {E(e["target"])} · <b>Maht:</b> {E(e["effort"])} · <b>Seis:</b> {E(e["status"])} · <b>ID:</b> {E(e["id"])}</details></div>'
    for e in board["entries"])
meta = {k: v for k, v in board.items() if k != "entries"}
hist_rows = "".join(
    f'<tr data-s class="{"u" if v==VERSION else ""}"><td><b>v{v}</b>{" ⭐ praegune" if v==VERSION else ""}</td><td>{E(t)}</td>'
    f'<td>{(f"<a href={href}>vana v{v}</a> · " if href else "")}{E(label)}</td><td>{E(lesson)}</td></tr>'
    for v, t, label, lesson, href in HISTORY)
today = datetime.date.today().isoformat()
alive = sum(1 for p in PAGES if results[p[1]][0] == 200)

page = """<!DOCTYPE html><html lang=et><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<meta name=robots content=noindex,nofollow>
<title>iDee info koondleht — kõik lehed + Kuidas paremaks?</title>
<style>
*{box-sizing:border-box}
body{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:15px;line-height:1.45;letter-spacing:.01em;text-align:left;margin:0;padding:8px 14px 20px;color:#e6e9f5;background:#070b1a;background-image:radial-gradient(2px 2px at 12% 22%,#fff9,transparent),radial-gradient(1.5px 1.5px at 78% 12%,#fff8,transparent),radial-gradient(2px 2px at 55% 68%,#ffe9a888,transparent),radial-gradient(1.5px 1.5px at 30% 85%,#fff7,transparent),radial-gradient(1.5px 1.5px at 90% 55%,#bfe3ff88,transparent),linear-gradient(#6b1b8f22 1px,transparent 1px),linear-gradient(90deg,#6b1b8f22 1px,transparent 1px);background-size:auto,auto,auto,auto,auto,36px 36px,36px 36px}
body.big{font-size:21px;line-height:1.8;letter-spacing:.04em}
h1{font-size:1.35em;margin:2px 0;color:#ffd76b}h2{font-size:1.15em;color:#ffd76b;border-bottom:2px solid #6b1b8f;padding-bottom:3px;margin:14px 0 8px}
h3{font-size:1.02em;margin:3px 0;color:#cdb8ff}p{margin:0 0 .5em}
a{color:#8fd3ff;font-weight:600}code{font-family:ui-monospace,Consolas,monospace;font-size:.9em;background:#141c38;padding:1px 6px;border-radius:5px}
.v{background:#ffd76b;color:#191104;border-radius:6px;padding:3px 10px;font-size:.85em;margin:2px 0 6px}.v a{color:#4a2c00}
.meta{font-size:.95em;color:#c9d4ff}nav a{margin-right:14px;white-space:nowrap}.tools{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.tw{overflow-x:auto}
button,input{font-size:15px;padding:7px 12px;border-radius:8px}
button{background:#6b1b8f;color:#fff;border:1px solid #cdb8ff;font-weight:700;cursor:pointer}
input{width:min(640px,100%);background:#0a1028;color:#fff;border:1px solid #2c3a7a}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;align-items:start}
@media(max-width:900px){.grid{grid-template-columns:1fr}}
.tile,.par{border:1px solid #2c3a7a;border-top:4px solid #6b1b8f;background:#101736;border-radius:6px;padding:7px 11px;min-width:0;overflow-wrap:anywhere}
.par{border-top-color:#0e7c86}
.tag{display:inline-block;padding:0 8px;border-radius:999px;font-size:.82em;border:1px solid #0e7c86;color:#a8ecf2}
table{border-collapse:collapse;width:100%;background:#101736}td{border:1px solid #2c3a7a;padding:5px 8px;vertical-align:top;overflow-wrap:anywhere}
tr:nth-child(even) td{background:#141c42}tr.u td{background:#2a2410;color:#fff3c4}
details{margin:3px 0}summary{cursor:pointer;font-weight:700;color:#8fd3ff}
:focus-visible{outline:3px solid #ffd76b;outline-offset:2px}
</style></head><body id=top>
<h1>🗺️ iDee info koondleht — tähekaart / juhtruum</h1>
<p class=v><b>Versioon __V__ · uuendusi __V__</b> · uuendatud __TODAY__ · loendamine: iga deploy = +1 · kõik versioonid v1–v__V__ allpool tabelis lingitud, ka halvad õppetunnina · <a href=#ajalugu>versiooniajalugu</a> · <a href=#top>↑ üles</a>
<nav><b>Seotud infolehed:</b> <a href="https://idee-uuringud-eesti1.vercel.app/">Süvauuringud</a> <a href="https://idee-ligipaas-eesti1.vercel.app/">Ligipääsuteed ja AI-radarid</a> <a href="https://idee-tere-eesti1.vercel.app/">Tere, uus AI</a> <a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside ja bugid</a> <a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata ideed</a> <a href="https://idee-zip-tests-eesti1.vercel.app/">Zip-tests</a></nav>
<p>Kõik infolehed ühe pilguga, versioonid live'ist. <b>__NP__ lehte · __ALIVE__ elus (HTTP 200) · __NB__ paremaks-ideed tahvlil.</b></p>
<details><summary>Kuidas lehte lugeda (täistekst)</summary><p> Põhjatäht: igaüks postitab otse, usaldus ees. Kõik infolehed ühe pilguga — et ükski URL ei kaoks ja keegi ei peaks meeles pidama. Versioonid ja elusolek kontrollitakse iga genereerimise ajal live'ist; iga lehe kõik vanad versioonid on lingitud, puuduvad on ausalt märgitud kadunuks. Uus versioon ei kustuta kunagi vana infot — ainult lisab ja laiendab; ka versioonid, kus info ei muutunud, jäävad alles tõendina kuidas halb disain/mess tekkis. <b>__NP__ lehte · __ALIVE__ elus (HTTP 200) · __NB__ paremaks-ideed tahvlil.</b>
</details>
<p class=tools><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button>
<button onclick="document.querySelectorAll('details').forEach(x=>x.open=true)">Ava kõik</button>
<button onclick="document.querySelectorAll('details').forEach(x=>x.open=false)">Sulge kõik</button>
<input id=q type=search placeholder="Otsi: radar, bug, versioon, paremaks, PAR-..." oninput=f()>
<h2>⭐ Kõik infolehed (__NP__) + kõik nende versioonid</h2>
<div class=grid>__TILES__</div>
<h2>🛠️ Kuidas paremaks? (__NB__ ideed tahvlil, täisandmed)</h2>
<p>Ekstra töötaja kammib vana ja muud materjali ning küsib iga süsteemi kohta: kuidas paremaks? Tahvel elab masinloetavalt failis <code>data/paremaks-board.json</code>, töötaja on <code>zip-tests/paremaks_worker.py</code> (kammib dokke/registreid, kontrollib lehtede elusolekut ja versioonimärke, lisab deduplitseeritud kandidaate). Uus versioon või uus leht on alati lubatud — vana jääb alles.
<div class=grid>__ENTRIES__
<div class=par data-s><h3>Tahvli metaandmed (täisandmed)</h3>__META__</div></div>
<h2 id=ajalugu>📜 Versiooniajalugu v1–v__V__ (kõik lingitud, halvad õppetunnina — midagi ei peideta)</h2>
<div class=tw><table><tr><td><b>Versioon</b><td><b>Tüüp</b><td><b>Mis muutus</b><td><b>Õppetund / aus märge</b>
__HIST__</table></div>
<p class=meta>Allikad: live-lehed (versioonid ja vanad versioonid kontrollitud genereerimisel) + paremaks-board.json (kõik väljad). Avalik, aga noindex. Duubeldatud GitHubi (Maailmaparandus/iDee docs/info/) ja Drive'i (Startupideas-mirror).
<script>
function f(){const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('[data-s]').forEach(el=>{const hit=el.textContent.toLowerCase().includes(q);el.style.display=hit?'':'none';if(q&&hit)el.querySelectorAll('details').forEach(x=>x.open=true)})}
</script>
"""
page = (page.replace("__V__", str(VERSION)).replace("__TODAY__", today)
        .replace("__NP__", str(len(PAGES))).replace("__ALIVE__", str(alive))
        .replace("__NB__", str(len(board["entries"]))).replace("__HIST__", hist_rows)
        .replace("__TILES__", "".join(tiles)).replace("__ENTRIES__", entries)
        .replace("__META__", generic(meta)))
page = re.sub(r"</(li|p|td|tr)>", "", page)
page = re.sub(r">\s+<", "><", page)
assert not re.search(r"(ghp_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9]{20,})", page), "secret shape!"
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; version", VERSION, "pages", len(PAGES), "alive", alive, "board", len(board["entries"]))
