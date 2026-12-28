#!/usr/bin/env python3
"""Generate info/index.html — koondleht of ALL iDee info pages + Kuidas paremaks? board.
Live version/update counts fetched at build time. Publish-by-default, render-check,
version+update count, old stays. Regenerate after board/page changes."""
import html, json, pathlib, re, urllib.request, datetime

ROOT = pathlib.Path.home() / "workspace"
BOARD = ROOT / "startupideas-idee/data/paremaks-board.json"
OUT = ROOT / "startupideas-idee/zip-tests/info/index.html"
E = html.escape
VERSION, UPDATES = 4, 4
HISTORY = "v1 esma-deploy (koondleht + paremaks-tahvel + liveness radar) + v2 düsleksia-esimene vaikimisi vaade + v3 mõõdukas vahe (letter-spacing .01em, line-height 1.6, tagasiside v5 eeskuju) + v4 värsked live versiooninumbrid"

PAGES = [
    ("🔬 Süvauuringud", "https://idee-uuringud-eesti1.vercel.app/", "Mida otsiti, sarnased ideed, uuritud kood. 12 klastrit, iga ~3h üks sügavuti.", "vana-v4.html"),
    ("🛰️ Ligipääsuteed ja AI-radarid", "https://idee-ligipaas-eesti1.vercel.app/", "Mis millega ühendatud, radarite register, vale ukse reegel.", "vana-v3.html"),
    ("💌 Tere, uus AI", "https://idee-tere-eesti1.vercel.app/", "Taustakiri + 40 küsimust sissetulevale AI-le/spetsialistile.", "vana-v2.html"),
    ("🐛 Tagasiside ja bugid", "https://idee-tagasiside-eesti1.vercel.app/", "Ühine register: FB/BUG/DEV kirjed kõigist lõimedest.", "vana-v2/"),
    ("🌱 Teostamata, aga tehtav", "https://idee-teostamata-eesti1.vercel.app/", "36 ideed, mis on tehnoloogiliselt tehtavad, aga tegemata.", None),
    ("🧪 Zip-tests", "https://idee-zip-tests-eesti1.vercel.app/", "Vanade projektide live-testid.", None),
    ("🧤 Kindad", "https://idee-zip-tests-eesti1.vercel.app/kinnas/", "Isiklik lingiportaal/startpage, üks fail, Lego-klotsid.", "kinnas/vana-z4/"),
    ("🩺 Meigo", "https://idee-zip-tests-eesti1.vercel.app/meigo/", "Holistiline tervisevorm, andmed ainult brauseris.", None),
]

def live(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "idee-info-build"})
        with urllib.request.urlopen(req, timeout=15) as r:
            body = r.read().decode("utf-8", "ignore"); status = r.status
        m = re.search(r"Versioon (\d+) · uuendusi (\d+)", body)
        return status, (f"versioon {m.group(1)} · uuendusi {m.group(2)}" if m else "versioonimärk puudub veel")
    except Exception as e:
        return None, f"ei vastanud ({str(e)[:60]})"

cards = []
for name, url, desc, old in PAGES:
    status, ver = live(url)
    dot = "🟢" if status == 200 else "🔴"
    oldlink = f' · <a href="{url}{old}">vana versioon</a>' if old else ""
    cards.append(f'<div class="card" data-search><h3>{dot} <a href="{url}">{E(name)}</a></h3>'
                 f'<p>{E(desc)}</p><p class="meta">HTTP {status} · {E(ver)}{oldlink}<br><code>{E(url)}</code></p></div>')

board = json.loads(BOARD.read_text(encoding="utf-8"))
rows = "".join(
    f'<tr data-search><td><b>{E(e["id"])}</b></td><td>{E(e["target"])}</td><td>{E(e["idea"])}'
    f'<div class="meta">{E(e["why"])} · allikas: {E(e["source"])}</div></td>'
    f'<td>{E(e["effort"])}</td><td>{E(e["status"])}</td></tr>'
    for e in board["entries"])
today = datetime.date.today().isoformat()

page = f"""<!DOCTYPE html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>iDee info koondleht — kõik lehed + Kuidas paremaks?</title>
<style>
body{{font-family:system-ui,sans-serif;letter-spacing:.01em;text-align:left;background:#070b1a;color:#e6e9f5;max-width:1020px;margin:auto;padding:20px;line-height:1.6;
background-image:radial-gradient(2px 2px at 12% 22%,#fff9,transparent),radial-gradient(1.5px 1.5px at 78% 12%,#fff8,transparent),radial-gradient(2px 2px at 55% 68%,#ffe9a88,transparent),radial-gradient(1.5px 1.5px at 30% 85%,#fff7,transparent),radial-gradient(1.5px 1.5px at 90% 55%,#bfe3ff88,transparent)}}
body.big{{font-size:1.35em;letter-spacing:.06em;line-height:1.9}}
h1{{background:linear-gradient(120deg,#1b2a6b,#6b1b8f 55%,#0e7c86);color:#fff;padding:30px;border-radius:22px;font-size:2.2em;box-shadow:0 12px 34px #000a}}
h2{{color:#ffd76b;border-bottom:3px solid #6b1b8f;padding-bottom:6px}}
a{{color:#8fd3ff}} .meta{{opacity:.8;font-size:.88em}} code{{background:#141c38;padding:2px 7px;border-radius:7px}}
.verbar{{position:sticky;top:0;background:#ffd76b;color:#191104;border:2px solid #191104;border-radius:13px;padding:9px 15px;z-index:5;font-weight:600}}
.verbar a{{color:#4a2c00}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:16px}}
p{{max-width:65ch}} .card{{background:#101736ee;border:2px solid #2c3a7a;border-radius:18px;padding:18px;box-shadow:0 8px 22px #0007}}
.card h3{{margin-top:0}}
table{{border-collapse:collapse;width:100%;background:#101736ee}} td{{border:1px solid #2c3a7a;padding:9px;vertical-align:top}}
input{{width:100%;padding:13px;font-size:1.05em;border-radius:12px;border:2px solid #2c3a7a;background:#0a1028;color:#fff;box-sizing:border-box}}
button{{background:#6b1b8f;color:#fff;border:0;padding:11px 18px;border-radius:12px;font-weight:700;cursor:pointer}}
</style></head><body id="top">
<h1>🗺️ iDee info koondleht</h1>
<p class="verbar">Versioon {VERSION} · uuendusi {UPDATES} · uuendatud {today} · loendamine: iga deploy = +1 ({HISTORY}) · <a href="vana-v3.html">vana versioon v3</a> · <a href="#top">↑ üles</a></p>
<p>Kõik infolehed ühe pilguga — et ükski URL ei kaoks ja keegi ei peaks meeles pidama. Versioonid ja elusolek kontrolliti lehe ehitamise hetkel live'ist. Põhjatäht: igaüks postitab oma idee otse meie lehelt, usaldus ees.</p>
<p><button onclick="document.body.classList.toggle('big')">Suur kiri / düsleksia-vahed</button></p>
<input id="q" type="search" placeholder="Otsi: radar, bug, versioon, paremaks, PAR-..." oninput="f()">
<h2>⭐ Kõik infolehed ({len(PAGES)})</h2>
<div class="grid">{''.join(cards)}</div>
<h2>🛠️ Kuidas paremaks? ({len(board['entries'])} ideed tahvlil)</h2>
<p>Ekstra töötaja kammib vana ja muud materjali ning küsib iga süsteemi kohta: kuidas paremaks? Tahvel elab masinloetavalt failis <code>data/paremaks-board.json</code>, töötaja on <code>zip-tests/paremaks_worker.py</code> (kammib dokke/registreid, kontrollib lehtede elusolekut ja versioonimärke, lisab deduplitseeritud kandidaate). Uus versioon või uus leht on alati lubatud — vana jääb alles.</p>
<table><tr><td><b>ID</b></td><td><b>Siht</b></td><td><b>Idee + miks</b></td><td><b>Maht</b></td><td><b>Seis</b></td></tr>{rows}</table>
<p class="meta">Allikad: live-lehed + paremaks-board.json. Avalik, aga noindex. Duubeldatud GitHubi (docs/info) ja Drive'i.</p>
<script>
function f(){{const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('[data-search]').forEach(el=>{{el.style.display=el.textContent.toLowerCase().includes(q)?'':'none'}})}}
</script></body></html>
"""
assert not re.search(r"(ghp_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9]{20,})", page), "secret shape!"
OUT.write_text(page, encoding="utf-8")
print("wrote", OUT, len(page.encode()), "bytes; pages", len(PAGES), "board", len(board["entries"]))
