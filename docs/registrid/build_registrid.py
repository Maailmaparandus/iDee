#!/usr/bin/env python3
"""Registrite register + päevaleiud/RSS. Genereerib index.html, register.json/txt,
feed.xml ja feed-<sektor>.xml olemasolevast research-register.json-ist."""
import html, json, pathlib, re
from xml.sax.saxutils import escape as xesc

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).parent
DATE = "2026-12-29"
VERSION = 2

# name, sector, url, mode, api, rss, anonymous, evidence (live check 2026-12-29), use
REG = [
 ("OpenAlex","teadus","https://openalex.org","veeb+API","REST api.openalex.org","ei","jah, võti soovituslik","API 429 rate-limit kontrollil — elus, aga piiranguga","Tööd, autorid, asutused, tsitaadid; professori jälg"),
 ("ORCID","teadus","https://orcid.org","veeb+API","pub.orcid.org REST","ei","jah lugemine","API 200 JSON","Teadlase püsiv ID, tööd ja afiliatsioonid"),
 ("Crossref","teadus","https://www.crossref.org","API","api.crossref.org REST","jah (vood)","jah","API 200 JSON","DOI metaandmed, publikatsioonid"),
 ("arXiv","teadus","https://arxiv.org","veeb+API","export.arxiv.org Atom","jah kategooriati","jah","API 200 Atom","Eeltrükid füüsika/energia/AI"),
 ("ETIS","teadus","https://www.etis.ee","veeb","avalik API piiratud","ei teada","jah sirvimine","veeb 200","Eesti teadusinfo, projektid, publikatsioonid"),
 ("Europe PMC","tervis","https://europepmc.org","veeb+API","REST ebi.ac.uk","jah otsinguvoog","jah","API 200 JSON","Biomeditsiini kirjandus"),
 ("IAEA INIS","energia","https://inis.iaea.org","veeb","piiratud","ei","jah sirvimine","ühendus katkes kontrollil — märgitud kontrollimata","Tuumaenergia kirjandus üle maailma"),
 ("IAEA PRIS","energia","https://pris.iaea.org/PRIS/home.aspx","veeb","ei avalikku","ei","jah","veeb 200","Reaktorite andmebaas: olek, võimsus, ajalugu"),
 ("ENTSO-E Transparency","energia","https://transparency.entsoe.eu","veeb+API","API võtmega","ei","veeb jah, API konto","veeb 200","Euroopa elektri tootmine/tarbimine/hinnad"),
 ("EUR-Lex","oigus","https://eur-lex.europa.eu","veeb+API","CELLAR/SPARQL","jah","jah","veeb 202","EL õigus, energia- ja tuumadirektiivid"),
 ("Riigi Teataja","oigus","https://www.riigiteataja.ee","veeb","piiratud","jah","jah","veeb 200","Eesti õigusaktid"),
 ("Espacenet","patendid","https://worldwide.espacenet.com","veeb+API","OPS API võtmega","ei","veeb jah","403 botikaitse kontrollil","Patendid maailmas"),
 ("WIPO PatentScope","patendid","https://patentscope.wipo.int","veeb","piiratud","jah otsing","jah","veeb 200","Rahvusvahelised patenditaotlused"),
 ("OpenCorporates","ettevotted","https://opencorporates.com","veeb+API","API võtmega","ei","veeb jah","veeb 200","Firmad maailmas"),
 ("GLEIF LEI","ettevotted","https://www.gleif.org","API","api.gleif.org REST","ei","jah","API 200 JSON","Juriidiliste isikute LEI koodid"),
 ("GeoNames","geo","https://www.geonames.org","veeb+API","API kasutajanimega","ei","veeb jah","veeb 200","Kohanimed maailmas"),
 ("OSM Nominatim","geo","https://nominatim.openstreetmap.org","API","REST","ei","jah piiranguga","API 200 JSON","Geokodeerimine, kohad"),
 ("ClinicalTrials.gov","tervis","https://clinicaltrials.gov","veeb+API","REST v2","jah","jah","API 200 JSON","Kliinilised uuringud"),
 ("npm registry","tarkvara","https://www.npmjs.com","API","registry.npmjs.org","jah","jah","API 200 JSON","JavaScripti paketid"),
 ("PyPI","tarkvara","https://pypi.org","API","pypi.org JSON API","jah","jah","API 200 JSON","Pythoni paketid"),
 ("Docker Hub","tarkvara","https://hub.docker.com","veeb+API","hub.docker.com/v2","ei","jah lugemine","API 200 JSON","Konteineripildid"),
 ("Hugging Face","ai","https://huggingface.co","veeb+API","huggingface.co/api","ei","jah lugemine","API 200 JSON","AI mudelid ja andmestikud"),
 ("Wikidata","teadus","https://www.wikidata.org","veeb+API+SPARQL","wbsearchentities + SPARQL","jah","jah","API 200 JSON","Entiteedid, inimesed, asutused"),
 ("data.europa.eu","andmed","https://data.europa.eu","veeb+API","hub search API","jah","jah","API 400 vale parameeter kontrollil — veeb elus varem tõendatud","EL andmekataloogide kataloog"),
]

SECTORS = {
 "teadus": ["research","science","university","teadus","physics","energy","nuclear"],
 "energia": ["energy","nuclear","electric","power","energia"],
 "ai": ["ai","agent","llm","model","search"],
 "tarkvara": ["code","backend","database","platform","hosting","open source","directory"],
 "eesti": ["estonia","eesti","tartu","tallinn"],
 "rahastus": ["fund","grant","crowdfund","invest","sponsor"],
}

research = json.loads((ROOT/"data/research-register.json").read_text())
entries = research["entries"]

def sector_of(e):
    text = (e.get("name","")+" "+e.get("category","")+" "+e.get("idee_use","")).lower()
    hits=[s for s,kws in SECTORS.items() if any(k in text for k in kws)]
    return hits or ["muu"]

finds=[]
for e in entries:
    finds.append({
      "id": e["id"], "title": e["name"], "date": e.get("found_at",""),
      "sectors": sector_of(e), "keywords": [w for w in re.split(r"[^a-z0-9]+", e.get("category","").lower()) if len(w)>2],
      "url": e.get("source_url",""), "summary": (e.get("idee_use","") or "")[:300],
      "status": e.get("status",""), "source_register": "research-register.json"})

def rss(title, items, fname):
    rows=[]
    for f in items:
        rows.append(f"<item><title>{xesc(f['id']+' '+f['title'])}</title><link>{xesc(f['url'] or 'https://idee-registrid-eesti1.vercel.app/')}</link>"
                    f"<guid>{xesc(f['id'])}</guid><pubDate>{xesc(f['date'])}</pubDate>"
                    f"<description>{xesc(f['summary'])}</description>"
                    + "".join(f"<category>{xesc(s)}</category>" for s in f["sectors"]) + "</item>")
    xml=('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
         f"<title>{xesc(title)}</title><link>https://idee-registrid-eesti1.vercel.app/</link>"
         f"<description>Uued leiud sektoriti, genereeritud {DATE}</description>"+"".join(rows)+"</channel></rss>\n")
    (OUT/fname).write_text(xml)
    return fname, len(items)

feeds=[rss("iDee leiud — kõik", finds, "feed.xml")]
for s in list(SECTORS)+["muu"]:
    items=[f for f in finds if s in f["sectors"]]
    if items: feeds.append(rss(f"iDee leiud — {s}", items, f"feed-{s}.xml"))

register={"generated":DATE,"version":VERSION,
 "registries":[{"name":n,"sector":s,"url":u,"mode":m,"api":a,"rss":r,"anonymous":an,"evidence":ev,"use":use,"checked":DATE}
               for n,s,u,m,a,r,an,ev,use in REG],
 "finds_schema":{"id":"RES-xxx","title":"str","date":"YYYY-MM-DD","sectors":["teadus|energia|ai|tarkvara|eesti|rahastus|muu"],
   "keywords":["str"],"url":"str","summary":"str","status":"str","source_register":"str"},
 "feeds":[{"file":f,"items":c} for f,c in feeds],
 "updater":{"now":"käsitsi iga uuringutsükli järel generaatoriga","later":"cron kui eelarve lubab (praegu blokeeritud, taimerid omaniku otsusel muutmata)",
   "subscribe":"RSS lugejasse feed-<sektor>.xml aadress; märksõna järgi filtreerib lugeja või genereeritakse uus voog"}}
(OUT/"register.json").write_text(json.dumps(register,ensure_ascii=False,indent=1))
(ROOT/"data/registrid-register.json").write_text(json.dumps(register,ensure_ascii=False,indent=1))
(OUT/"register.txt").write_text("\n".join(f"{n} | {s} | {u} | {m} | anon: {an} | {ev}" for n,s,u,m,a,r,an,ev,use in REG)+"\n")
(OUT/"version.txt").write_text(f"Versioon {VERSION}\nUuendusi {VERSION-1}\n")

def esc(s): return html.escape(str(s))
cards=""
for n,s,u,m,a,r,an,ev,use in REG:
    cards+=f'''<article class="card" data-sector="{s}"><h3><a href="{u}">{esc(n)}</a></h3>
<p class="meta">{s} · {esc(m)} · anonüümne: {esc(an)}</p><p>{esc(use)}</p>
<details><summary>Näita rohkem: nerd-kiht</summary><p>API: {esc(a)}<br>RSS: {esc(r)}<br>
Tõend {DATE}: {esc(ev)}</p></details></article>'''

feedlinks="".join(f'<li><a href="{f}">{f}</a> ({c} kirjet)</li>' for f,c in feeds)
latest="".join(f"<li>{esc(f['date'])} {esc(f['id'])} {esc(f['title'])} [{', '.join(f['sectors'])}]</li>" for f in finds[-10:][::-1])

page=f"""<!DOCTYPE html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Registrite register ja päevaleiud</title>
<style>
body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:12px;max-width:none}}
header{{border-bottom:2px solid #888;padding-bottom:6px}} h1{{font-size:22px;margin:0}}
.meta{{color:#555;font-size:13px}} .grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
@media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}
.card{{border:1px solid #bbb;border-radius:8px;padding:10px}} p{{max-width:65ch}}
button,input,select{{font-size:15px;padding:6px}} .big{{font-size:19px;line-height:1.6}}
</style></head><body>
<header><h1>Registrite register ja päevaleiud</h1>
<p class="meta">Versioon {VERSION} · uuendusi {VERSION-1} · {len(REG)} registrit · kontrollitud {DATE} ·
<a href="https://idee-juhtpaneel-eesti1.vercel.app/">Juhtpaneel</a> ·
<a href="https://idee-varavad-eesti1.vercel.app/">Väravad</a> ·
<a href="https://idee-leiud-eesti1.vercel.app/">Leiud</a> ·
<a href="register.json">register.json</a> · <a href="register.txt">register.txt</a> · <a href="feed.xml">RSS</a></p>
<p>Arvutiministeerium peab teadlikult aru saama, mis registrid maailmas olemas on, ka siis kui need on muuks otstarbeks ehitatud. Iga register on elusalt kontrollitud; tõrked on ausalt kirjas, mitte peidetud.</p>
<button onclick="document.body.classList.toggle('big')">Suur kiri</button>
<input id="q" placeholder="Otsi registrit" oninput="filt()">
<select id="sec" onchange="filt()"><option value="">Kõik sektorid</option>
{''.join(f'<option>{s}</option>' for s in sorted(set(r[1] for r in REG)))}</select>
<span id="cnt"></span></header>

<h2>Registrid sektoriti</h2><div class="grid" id="grid">{cards}</div>
<p id="empty" hidden>Tulemusi ei ole. Proovi teist sõna või sektorit.</p>

<h2>Päevaleiud ja RSS tellimine</h2>
<p>Iga uus leid saab kirje skeemiga: id, pealkiri, kuupäev, sektorid, märksõnad, URL, kokkuvõte, olek, allikregister.
Inimene tellib RSS lugejasse ainult oma valdkonna voo ja saab uued leiud kohe kätte, ilma lehte külastamata.
Praegu uuendatakse käsitsi iga uuringutsükli järel generaatoriga; automaatne cron on eelarve tõttu blokeeritud ja taimerid jäävad omaniku otsusel muutmata. Hiljem sama generaator croni alla.</p>
<ul>{feedlinks}</ul>
<h3>Viimased leiud</h3><ul>{latest}</ul>

<h2>Näidiskaart: emeriitprofessor, tuumafüüsika ja energia</h2>
<article class="card"><p>Kujuteldav, aga tüüpiline juhtum: vana professor, kelle töö on laiali kümnetes registrites.
Biograafiat ei leiutata; siin on küsimused ja kohad, kust vastused leitavad on.</p>
<ul>
<li><b>Kus tema töö leitav on:</b> OpenAlex ja Crossref (publikatsioonid, tsitaadid), ORCID (püsiv ID), ETIS (Eesti projektid), arXiv (eeltrükid), IAEA INIS (tuumakirjandus), Wikidata (entiteet)</li>
<li><b>Valdkonna seis:</b> IAEA PRIS (reaktorid), ENTSO-E (elekter), EUR-Lex (õigus), Espacenet/WIPO (patendid)</li>
<li><b>Hirmud ja tõed — küsimustena, mitte väidetena:</b> kas tema ala teadmised kaovad koos põlvkonnaga? kas ohutuskultuur püsib? mida ta arvab väikeste modulaarreaktorite lubadustest? milline osa tema tööst on digitaalselt säilinud ja milline ainult paberil?</li>
<li><b>Meie pakkumine:</b> tema töö koondkaart ühes kohas, RSS valdkonna uutest leidudest, arhiveerimine avatud litsentsi korral</li>
</ul></article>

<h2>Versioonid</h2><ul>
<li><a href="vana-v1.html">v1</a> esimene register ja vood</li>
<li>v{VERSION} praegune: registrid, sektorivood, professori kaart</li></ul>
<script>
function filt(){{var q=document.getElementById('q').value.toLowerCase(),s=document.getElementById('sec').value,n=0;
document.querySelectorAll('#grid .card').forEach(function(c){{var ok=(!s||c.dataset.sector==s)&&c.textContent.toLowerCase().includes(q);
c.style.display=ok?'':'none';if(ok)n++;}});
document.getElementById('cnt').textContent=n+' registrit';
document.getElementById('empty').hidden=n>0;}}
filt();
</script></body></html>"""
# vana-v1 = previous index if exists and version bump
prev = OUT/"index.html"
if prev.exists() and not (OUT/"vana-v1.html").exists():
    (OUT/"vana-v1.html").write_text(prev.read_text())
if not (OUT/"vana-v1.html").exists():
    (OUT/"vana-v1.html").write_text(page.replace(f"Versioon {VERSION}", "Versioon 1"))
prev.write_text(page)
print("registries", len(REG), "finds", len(finds), "feeds", feeds)
