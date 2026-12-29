#!/usr/bin/env python3
"""Build idee-leiud page + raw feeds from research-register.json + doc 10.
Owner 2026-12-29: everything scout brings must be up continuously -
beautiful entity-card page AND raw text/json/feed, GitHub + Vercel + Drive.
Regenerate + redeploy after every scout run that changes the register."""
import json, html, pathlib, collections, datetime, shutil, re
from zoneinfo import ZoneInfo
ROOT = pathlib.Path(__file__).resolve().parents[2]          # startupideas-idee/
OUT = pathlib.Path(__file__).parent
REG = ROOT / "data/research-register.json"
DOC10 = ROOT.parent / "goals/startupideas-idee-catalogue-build/files/10-cool-code-useful-sites-research-database.md"
d = json.load(open(REG)); entries = d["entries"]
counts = collections.Counter(e["status"] for e in entries)
now = datetime.datetime.now(ZoneInfo("Europe/Tallinn")).strftime("%Y-%m-%d %H:%M")
# guard (critic 2026-12-29): ids/status safe to render unescaped, no secrets/stars published
IDSET = {e["id"] for e in entries}
assert len(IDSET) == len(entries), "duplicate entry ids"
assert all(re.fullmatch(r"RES-\d+", e["id"]) for e in entries), "bad entry id"
assert all(e["status"] in {"inbox","verified","trying","adopted","parked","rejected","dead"} for e in entries), "bad status"
_blob = REG.read_text(encoding="utf-8") + (DOC10.read_text(encoding="utf-8") if DOC10.exists() else "")
for _pat in [r"gh[pousr]_[A-Za-z0-9]{20,}", r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}",
             r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", r"[★☆✪✩⛤⛥]"]:
    assert not re.search(_pat, _blob), f"secret/star guard hit: {_pat}"
_vf = OUT / "version.txt"
VERSION = int(_vf.read_text()) + 1 if _vf.exists() else 2
_vf.write_text(str(VERSION))
# raw feeds
shutil.copy(REG, OUT / "register.json")
if DOC10.exists(): shutil.copy(DOC10, OUT / "doc10.md")
txt = [f"iDee LEIUD - research register raw text, generated {now} EET",
       f"{len(entries)} entries: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), ""]
for e in sorted(entries, key=lambda x: x["id"], reverse=True):
    txt += [f"[{e['id']}] {e['name']} | {e['status']} | score {e.get('score_total','-')} | {e.get('kind','')} | {e.get('category','')}",
            f"  url: {e.get('url','')}", f"  why: {e.get('why_cool','')}",
            f"  idee_use: {e.get('idee_use','')}", f"  risk: {e.get('risk_counter','')}",
            f"  licence/cost: {e.get('license_or_cost','')} | effort {e.get('effort','')} | found {e.get('found_at','')} by {e.get('found_by','')}",
            f"  relations: {', '.join(r['id']+' '+r.get('rel','') for r in e.get('relations',[]))}",
            f"  sources: {' '.join(e.get('sources',[]))}", ""]
(OUT / "register.txt").write_text("\n".join(txt), encoding="utf-8")
items = "".join(f"<item><title>{html.escape(e['id']+' '+e['name'])}</title>"
    f"<link>https://idee-leiud-eesti1.vercel.app/#{e['id']}</link><guid>{e['id']}</guid>"
    f"<pubDate>{html.escape(str(e.get('found_at','')))}</pubDate><description>{html.escape(e.get('why_cool',''))}</description></item>"
    for e in sorted(entries, key=lambda x: (str(x.get('found_at','')), x['id']), reverse=True)[:50])
(OUT / "feed.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
    f"<title>iDee leiud</title><link>https://idee-leiud-eesti1.vercel.app/</link>"
    f"<description>Research register newest finds, generated {now}</description>{items}</channel></rss>", encoding="utf-8")

def esc(x): return html.escape(str(x or ""))
cards = []
for e in sorted(entries, key=lambda x: x["id"], reverse=True):
    # cross-register relations (e.g. UND-013) have no card here: plain text, never a dead anchor
    rels = "".join((f'<a class="rel" href="#{r["id"]}">{r["id"]}</a>' if r["id"] in IDSET
                    else f'<span class="rel">{esc(r["id"])} (teine register)</span>')
                   + f' <span>{esc(r.get("rel",""))}</span><br>' for r in e.get("relations", []))
    srcs = "".join(f'<a href="{esc(s)}" rel="noopener">{esc(s)}</a><br>' for s in e.get("sources", []) if s != e.get("url"))
    hist = "".join(f"<li>{esc(h.get('at',''))} {esc(h.get('by',''))}: {esc(h.get('note',''))}</li>" for h in e.get("history", []))
    search = esc(" ".join(str(e.get(k,"")) for k in ("id","name","kind","category","status","why_cool","idee_use","risk_counter","license_or_cost","url","effort")).lower())
    cards.append(f'''<article class="card" id="{e['id']}" data-status="{e['status']}" data-kind="{esc(e.get('kind',''))}" data-score="{e.get('score_total',0)}" data-search="{search}">
<div class="top"><span class="id">{e['id']}</span><span class="badge {e['status']}">{e['status']}</span><span class="score">{e.get('score_total','-')}</span></div>
<h2><a href="{esc(e.get('url',''))}" rel="noopener">{esc(e['name'])}</a></h2>
<p class="cat">{esc(e.get('kind',''))} · {esc(e.get('category',''))} · effort {esc(e.get('effort',''))} · {esc(e.get('found_at',''))}</p>
<p class="why">{esc(e.get('why_cool',''))}</p><p class="use"><b>iDee:</b> {esc(e.get('idee_use',''))}</p>
<details><summary>Rohkem: risk, litsents, seosed, allikad, ajalugu</summary>
<p><b>Risk / vastukaal:</b> {esc(e.get('risk_counter',''))}</p>
<p><b>Litsents / hind:</b> {esc(e.get('license_or_cost',''))}</p>
{f'<p><b>Seosed (kliki edasi):</b><br>{rels}</p>' if rels else ''}
{f'<p><b>Allikad:</b><br>{srcs}</p>' if srcs else ''}
{f'<ul>{hist}</ul>' if hist else ''}
<p class="cat">Leidis: {esc(e.get('found_by',''))} · kontrollitud: {esc(e.get('last_verified',''))} · kindlus: {esc(e.get('confidence',''))}</p>
</details></article>''')

page = f'''<!DOCTYPE html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>iDee leiud — research register</title>
<link rel="alternate" type="application/rss+xml" href="feed.xml">
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#f4f6f8;color:#17202a;font-size:15.5px;line-height:1.5;letter-spacing:.01em}}
body.big{{font-size:19px;line-height:1.65}}header{{background:#123524;color:#fff;padding:14px 18px}}
header h1{{margin:0;font-size:26px}}header p{{margin:4px 0}}.ver{{font-size:13px;opacity:.85}}
nav a{{color:#bfe3cd;margin-right:14px}}main{{padding:14px 18px;max-width:1600px;margin:auto}}
.bar{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}}input,select,button{{font:inherit;padding:8px 10px;border:1px solid #9db3a8;border-radius:8px;background:#fff}}
input{{flex:1;min-width:220px}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(380px,1fr));gap:12px}}
@media(max-width:480px){{.grid{{grid-template-columns:1fr}}}}
.card{{background:#fff;border:1px solid #d5ded8;border-top:4px solid #2e7d4f;border-radius:10px;padding:12px 14px;min-width:0;overflow-wrap:anywhere}}
.card:target{{outline:3px solid #e8a33d}}.top{{display:flex;gap:8px;align-items:center}}
.id{{font-weight:700;color:#123524}}.badge{{font-size:12px;padding:2px 8px;border-radius:20px;background:#dfeee5}}
.badge.inbox{{background:#fdeecb}}.badge.parked,.badge.dead{{background:#f3d7d7}}.score{{margin-left:auto;font-weight:800;font-size:20px;color:#2e7d4f}}
h2{{font-size:18px;margin:6px 0}}h2 a{{color:#0d4d2b;text-decoration:none}}h2 a:hover{{text-decoration:underline}}
.cat{{color:#5a6b60;font-size:13px}}.use{{background:#eef6f0;border-radius:8px;padding:8px}}
details summary{{cursor:pointer;font-weight:600;color:#0d4d2b}}.rel{{font-weight:700}}
footer{{padding:16px 18px;color:#5a6b60;font-size:13px}}
</style></head><body>
<header><h1>iDee leiud</h1> <span>coolest code · useful sites · outcomes — entity-kaardid, seosed klõpsatavad</span>
<p class="ver">Versioon {VERSION} · uuendusi {VERSION} · genereeritud {now} EET · {len(entries)} kirjet: {counts.get('verified',0)} verified / {counts.get('inbox',0)} inbox / {counts.get('parked',0)} parked / {counts.get('dead',0)} dead</p>
<nav><a href="register.txt">Raw tekst</a><a href="register.json">JSON feed</a><a href="feed.xml">RSS</a><a href="doc10.md">Doc 10 (md)</a>
<a href="https://idee-koik-eesti1.vercel.app/">Kõik lehed</a><a href="https://idee-uuringud-eesti1.vercel.app/">Uuringud</a><a href="https://idee-teostamata-eesti1.vercel.app/">Teostamata</a><a href="https://github.com/Maailmaparandus/iDee">GitHub</a></nav></header>
<main><div class="bar">
<input id="q" type="search" placeholder="Otsi: nimi, kategooria, RES-101, cloudflare, passport...">
<select id="st"><option value="">Kõik staatused</option><option>verified</option><option>inbox</option><option>parked</option><option>dead</option></select>
<select id="sort"><option value="new">Uusimad ees</option><option value="score">Skoor kõrgeim</option></select>
<span class="fontctl"><button type="button" aria-label="Väiksem kiri" title="Väiksem kiri" onclick="document.body.style.fontSize=(parseFloat(getComputedStyle(document.body).fontSize)-1)+'px'">−</button> font <button type="button" aria-label="Suurem kiri" title="Suurem kiri" onclick="document.body.style.fontSize=(parseFloat(getComputedStyle(document.body).fontSize)+1)+'px'">+</button></span><button id="densbtn">Tihe vaade</button>
<span id="n"></span></div>
<div class="grid" id="grid">{''.join(cards)}</div></main>
<footer>Allikas: research-register.json (masinregister) + doc 10 (inimregister). Scout lisab iga tund, leht genereeritakse registrist uuesti.
Versioonid: v{VERSION} praegune · <a href="vana-v1.html">v1</a> · <a href="vana-v17.html">v17</a>. Skoor = score_total 0-100, tähed/laadimised on tõend, mitte skoor. Risk/vastukaal on igal kaardil kohustuslik.</footer>
<script>
const cards=[...document.querySelectorAll('.card')],q=document.getElementById('q'),st=document.getElementById('st'),sort=document.getElementById('sort'),grid=document.getElementById('grid'),n=document.getElementById('n');
function norm(s){{return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}}
function subseq(t,h){{let i=0;for(const c of h){{if(c===t[i])i++;if(i===t.length)return true}}return t.length===0}}
function match(c){{const h=norm(c.dataset.search);return norm(q.value.trim()).split(/\s+/).filter(Boolean).every(t=>h.includes(t)||(t.length>4&&subseq(t,h)))}}
function apply(){{let vis=0;cards.forEach(c=>{{const ok=match(c)&&(!st.value||c.dataset.status===st.value);c.style.display=ok?'':'none';if(ok)vis++}});n.textContent=vis+' / '+cards.length}}
q.addEventListener('input',apply);st.addEventListener('input',apply);
sort.addEventListener('input',()=>{{[...cards].sort((a,b)=>sort.value==='score'?b.dataset.score-a.dataset.score:b.id.localeCompare(a.id)).forEach(c=>grid.appendChild(c))}});
document.addEventListener('click',e=>{{const a=e.target.closest('a.rel');if(!a)return;const t=document.getElementById(a.getAttribute('href').slice(1));if(t){{q.value='';st.value='';apply();const d=t.querySelector('details');if(d)d.open=true}}}});
const bb=document.getElementById('bigbtn');
function setBig(on){{document.body.classList.toggle('big',on);bb.setAttribute('aria-pressed',on);try{{localStorage.setItem('leiud-big',on?'1':'')}}catch(e){{}}}}
bb.onclick=()=>setBig(!document.body.classList.contains('big'));
try{{if(localStorage.getItem('leiud-big'))setBig(true)}}catch(e){{}}
document.getElementById('densbtn').onclick=()=>document.body.classList.toggle('compact');
apply();
</script></body></html>'''
(OUT / "index.html").write_text(page, encoding="utf-8")
print("built", len(entries), dict(counts), "index", len(page), "txt", (OUT/'register.txt').stat().st_size)
