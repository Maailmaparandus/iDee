#!/usr/bin/env python3
"""Väravate kasutus: companion to Väravate kataloog. How a human uses each gate
as a door: get data (formats), send data (what/why/how/account), save-worthy
(time-sensitive, open licence). Derived from data/varavad-register.json +
live-tested examples 2026-12-29. Nothing real was sent to any gate."""
import json, html, pathlib, collections, datetime, shutil, re
from zoneinfo import ZoneInfo
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).parent
REG = ROOT / "data/varavad-register.json"
d = json.load(open(REG)); gates = d["gates"]
now = datetime.datetime.now(ZoneInfo("Europe/Tallinn")).strftime("%Y-%m-%d %H:%M")
_blob = REG.read_text(encoding="utf-8")
for _pat in [r"gh[pousr]_[A-Za-z0-9]{20,}", r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}",
             r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", r"[★☆✪✩⛤⛥]"]:
    assert not re.search(_pat, _blob), f"guard hit {_pat}"

# live-tested examples 2026-12-29 (real snippets, truncated)
TESTED = {
 "ee-andmed-eesti": "TESTITUD 2026-12-29 MCP anonüümselt: find_datasets_semantic intent=transport lang=et → 200, top skoor 0.936 «Veondusettevõtete sõitjatevedu…», relevanceReasons title/keyword/category/description/semantic. RSS /api/rss/feed → 200 application/rss+xml. NB: argument limit ei ole lubatud (validation error), jäta ära.",
 "lv-data-gov": "TESTITUD 2026-12-29 CKAN package_search?rows=1 → 200 JSON, count 1586, esimese kirje license_id CC0-1.0.",
 "uk-data-gov-uk": "TESTITUD 2026-12-29 CKAN package_search?rows=1 → 200 JSON, count 62182; esimese kirje litsents tühi (null) — iga andmekogu litsents eraldi kontrollida.",
 "world-wikidata": "TESTITUD 2026-12-29 SPARQL SELECT riigid LIMIT 3 → 200 sparql-results+json, Q29999/Q34020/Q34754.",
 "world-world-bank": "TESTITUD 2026-12-29 REST /v2/country/EE?format=json → 200, Estonia, pealinn Tallinn, sissetulek High income.",
 "ee-statistikaamet-andmebaas": "TESTITUD 2026-12-29 PxWeb puu /api/v1/et/stat → 200 JSON: keskkond, majandus, rahvastik, sotsiaalelu, rahvaloendus, lõpetatud tabelid.",
 "eu-eurostat": "TESTITUD 2026-12-29 JSON-stat demo_pjan geo=EE time=2023 → 200, Population on 1 January, Eesti kokku 1365884.",
 "world-github": "TESTITUD 2026-12-29 REST /repos/Maailmaparandus/iDee → 200 JSON, private=false.",
 "ee-digar-digilab": "TESTITUD 2026-12-29 OAI-PMH verb=Identify → 200 XML, REPOX Repository, protocolVersion 2.0.",
 "ee-ariregister-avaandmed": "TESTITUD 2026-12-29 autocomplete q=Bolt → 200 JSON, Bolt App Services AS reg 17449106, staatus R.",
 "eu-data-europa": "TESTITUD 2026-12-29 hub search q=transport → 200 JSON, count 116453 tulemust.",
}
SEND_VERIFIED = {
 "ee-andmed-eesti": "JAH, organisatsiooniga: andmevaldaja registreerib oma andmestiku kirjelduse (mitte andmeid endid), et teised leiaksid ja taaskasutaksid. Konto + organisatsiooni liikmesus, API võti/OAuth. Inimene ilma organisatsioonita siia ei saada.",
 "ee-koodivaramu": "JAH, kontoga: riigi tarkvara koodirepod (Git push). Miks: e-riigi kood avalikuks ja taaskasutatavaks. Konto vajalik.",
 "ee-x-tee-kataloog": "JAH, asutusega: X-tee liikme teenuste kirjeldused (WSDL/OpenAPI), et teised asutused saaksid teenust kasutada. Liikmelisus vajalik, tavainimene ei saada.",
 "eu-data-europa": "JAH, kataloogi kaudu: riiklikud kataloogid korjatakse automaatselt; otsene saatmine on kataloogi haldajale, mitte üksikule inimesele. Konto haldajale.",
 "fi-avoindata": "JAH, kontoga (registri järgi auth_write): andmestiku kirjelduse avaldamine CKAN portaalis. Miks: oma andmed leitavaks. Täpne protsess kontrollimata.",
 "dk-opendata": "JAH, kontoga (registri järgi auth_write): andmestiku lisamine Open Data DK portaali. Täpne protsess kontrollimata.",
}
OPEN_LIC = ("cc0","cc by","cc-by","ogl","open government licence","odbl","datenlizenz","lov2")
def formats(g):
    f=[]
    for m in g.get("modes",[]):
        ml=m.lower()
        if "csv" in ml: f.append("CSV")
        if "json" in ml: f.append("JSON")
        if "xml" in ml: f.append("XML")
        if "dcat" in ml: f.append("DCAT-AP")
        if "sparql" in ml: f.append("SPARQL/RDF")
        if "rss" in ml: f.append("RSS")
        if "ckan" in ml: f.append("JSON (CKAN API)")
        if "mcp" in ml: f.append("MCP (AI tööriistad)")
        if "rest" in ml: f.append("JSON (REST API)")
        if "wms" in ml: f.append("WMS kaart")
        if "wfs" in ml: f.append("WFS geoandmed")
        if "oai" in ml: f.append("OAI-PMH XML")
        if "git" in ml: f.append("Git")
        if "dump" in ml: f.append("dump failid")
        if "wsdl" in ml: f.append("WSDL")
        if "openapi" in ml: f.append("OpenAPI")
        if "overpass" in ml: f.append("Overpass QL")
    return sorted(set(f)) or ["kontrollimata"]
def use_modes(g):
    u=["veebis sirvimine ja otsing: "+g["url"]]
    ms=" ".join(g.get("modes",[]))
    if "MCP" in ms: u.append("küsi AI kaudu (MCP): AI otsib andmestikke sinu eest, vastus koos põhjendusega")
    if "API" in ms or "CKAN" in ms: u.append("API päring: masin küsib JSON-i, näidis-URL kaardil")
    if "SPARQL" in ms: u.append("SPARQL päring: täpne küsimus graafi vastu, vastus tabelina")
    if "RSS" in ms: u.append("RSS tellimus: uued kirjed tulevad ise kohale")
    if "download" in ms or "dump" in ms or g.get("offline_export") is True: u.append("bulk allalaadimine: kogu andmestik failina, töötab offline")
    if "WMS" in ms or "WFS" in ms: u.append("kaardikiht GIS programmis (WMS/WFS)")
    return u
def save_assess(g):
    lic=(g.get("licence") or "").lower()
    open_lic=any(k in lic for k in OPEN_LIC)
    if open_lic and g.get("counts"):
        return ("kõrge","arvud ja kirjeldused muutuvad ajas; litsents lubab koopiat, väike metaandmete snapshot kuupäevaga on odav kindlustus")
    if open_lic:
        return ("keskmine","litsents lubab salvestada; salvestada tasub litsentsiteksti ja kirjeldusi, mis võivad kaduda")
    if g.get("anonymous_read") is True:
        return ("keskmine","litsents kontrollimata: salvestada ainult metaandmete märge (arv, kuupäev, URL), sisu koopiat enne litsentsi kontrolli mitte")
    return ("madal","ligipääs/litsents ebaselge; enne salvestamist kontrollida tingimusi")
rows=[]
for g in gates:
    prio,why=save_assess(g)
    send=SEND_VERIFIED.get(g["id"])
    rows.append({
      "id":g["id"],"name":g["name"],"country":g["country"],"url":g["url"],
      "use_modes":use_modes(g),"formats":formats(g),"licence":g.get("licence"),
      "anonymous_read":g.get("anonymous_read"),"api_example":g.get("api_url"),
      "counts":g.get("counts"),"tested_example":TESTED.get(g["id"],"testimata selles voorus (registri tõend kataloogis)"),
      "send_capable":"jah (tõendatud)" if send else "kontrollimata",
      "send_what_why_how":send or "Kontrollimata: registris auth_write ei ole tõendatud. Ära eelda, et saata saab; tüüpiliselt on need lugemisväravad ja saatmine käib andmevaldaja konto kaudu. Midagi päriselt ei saadetud.",
      "save_priority":prio,"save_why":why,
      "volatile":"andmestike arv, kirjeldused, litsentsitekst, staatus ja ajalugu võivad muutuda või kaduda; kuupäevaga snapshot näitab, mis millal oli",
    })
send_count=sum(1 for r in rows if r["send_capable"].startswith("jah"))
tested_count=len(TESTED)
snap=json.load(open(ROOT/"data/varavad-snapshots/manifest.json"))
usage={"register":"varavad-kasutus","created":"2026-12-29","updates":3,"generated":now,
 "source":"data/varavad-register.json (35 väravat) + elus testid 2026-12-29",
 "rule":"midagi päriselt ei saadetud; saatmine ainult kirjeldatud. Salvestamine: ainult selge avatud litsents, väike näidis, päritolu+kuupäev; bulk kraapimist pole",
 "gates":rows,"snapshots":snap,"hosting_tiers":{"checked":"2026-12-29","note":"hinnad enne ostu uuesti kontrollida","tiers":[{"tier":0,"name":"tasuta staatiline+funktsioonid Vercel Hobby/GitHub Pages","cost_eur_month":0,"limits":"100GB, 1M funktsioonikutset, mitteariline"},{"tier":1,"name":"Vercel Pro","cost_usd_month":20,"jump":"ariline kasutus"},{"tier":2,"name":"odav VPS Hetzner klass 2vCPU/4GB/20TB","cost_eur_month":"4-7","jump":"oma masin, alaline protsess, kirjutav DB"},{"tier":"side","name":"veebimajutus jagatud PHP/MySQL+e-post","cost_eur_month":"12-30","role":"domeen ja e-post, mitte API/MCP"},{"tier":3,"name":"dedicated AX42 klass 8 tuuma/64GB","cost_eur_month":99,"jump":"ainult moodetud kitsikus"},{"tier":4,"name":"HA/hallatud/enterprise SLA","cost_eur_month":"sadadest üles","jump":"lepingu noudel"}]}}
(ROOT/"data/varavad-kasutus-register.json").write_text(json.dumps(usage,ensure_ascii=False,indent=1))
shutil.copy(ROOT/"data/varavad-kasutus-register.json", OUT/"register.json")
txt=[f"VARAVATE KASUTUS raw, generated {now} EET, gates {len(rows)}, send-capable verified {send_count}, tested {tested_count}"]
for r in rows:
    txt.append(f"\n{r['id']} | {r['country']} | {r['name']}\n use: {'; '.join(r['use_modes'])}\n formats: {', '.join(r['formats'])} licence: {r['licence']}\n send: {r['send_capable']} - {r['send_what_why_how']}\n save: {r['save_priority']} - {r['save_why']}\n tested: {r['tested_example']}")
(OUT/"register.txt").write_text("\n".join(txt))
items="".join(f"<item><title>{html.escape(r['name'])}</title><link>https://idee-varavad-kasutus-eesti1.vercel.app/#{r['id']}</link><guid>{r['id']}-kasutus</guid><description>{html.escape(r['send_capable']+'; salvestus '+r['save_priority'])}</description></item>" for r in rows)
(OUT/"feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Väravate kasutus</title><link>https://idee-varavad-kasutus-eesti1.vercel.app/</link><description>kuidas väravaid kasutada, saata ja salvestada</description>{items}</channel></rss>')

_vf=OUT/"version.txt"
VERSION=int(_vf.read_text())+1 if _vf.exists() else 1
if (OUT/"index.html").exists() and VERSION>1:
    shutil.copy(OUT/"index.html", OUT/f"vana-v{VERSION-1}.html")
_vf.write_text(str(VERSION))
def esc(s): return html.escape(str(s))
cards=""
for r in rows:
    cards+=f"""<article class="card" id="{r['id']}" data-send="{'jah' if r['send_capable'].startswith('jah') else 'ei'}" data-save="{r['save_priority']}" data-formats="{esc(' '.join(r['formats']).lower())}" data-text="{esc((r['name']+' '+r['country']+' '+' '.join(r['formats'])+' '+str(r['licence'])+' '+r['save_priority']+' '+r['send_what_why_how']+' '+' '.join(r['use_modes'])).lower())}">
<h3>{esc(r['name'])} <span class="meta">{r['country']}</span></h3>
<p><a href="{esc(r['url'])}">{esc(r['url'])}</a> · <a href="https://idee-varavad-eesti1.vercel.app/#{r['id']}">kataloogi kaart</a></p>
<p><b>Kuidas kasutada:</b> {esc('; '.join(r['use_modes']))}</p>
<p><b>Data kätte:</b> formaadid {esc(', '.join(r['formats']))}; litsents {esc(r['licence'])}; anonüümne lugemine {esc('jah' if r['anonymous_read'] is True else 'kontrollimata')}; maht {esc(r['counts'] or 'kontrollimata')}</p>
<p><b>API näidis:</b> {esc(r['api_example'] or 'kontrollimata')}</p>
<p><b>Testitud:</b> {esc(r['tested_example'])}</p>
<p><b>Saata saab:</b> {esc(r['send_capable'])}. {esc(r['send_what_why_how'])}</p>
<p><b>Salvestada tasub ({esc(r['save_priority'])}):</b> {esc(r['save_why'])}. {esc(r['volatile'])}.</p>
</article>"""
snap_rows="".join(f"<li>{esc(s.get('file') or 'metaandmete märge')} — {esc(s['licence'])} — {esc(s['date'])} — {esc(s['source'])}</li>" for s in snap["snapshots"])
page=f"""<!DOCTYPE html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Väravate kasutus</title>
<style>body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:12px;background:#f7f5ef;color:#1c1a16}}
a{{color:#14532d}}header{{max-width:none}}h1{{font-size:24px;margin:4px 0}}h2{{font-size:19px;margin:18px 0 6px}}h3{{font-size:16.5px;margin:2px 0 6px}}
.meta{{color:#5a5548;font-size:13px}}.bar{{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0}}
input,select,button{{font:inherit;padding:6px 8px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
@media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}
.card{{background:#fff;border:1px solid #d8d2c4;border-radius:8px;padding:10px 12px}}p,li{{margin:5px 0;max-width:65ch;overflow-wrap:anywhere}}
.big{{font-size:19px;line-height:1.6}}.big h3{{font-size:20px}}.big .meta{{font-size:15px}}</style></head><body>
<header><h1>Väravate kasutus</h1>
<p>Versioon {VERSION} · uuendusi 1 · {now} EET · <a href="https://idee-varavad-eesti1.vercel.app/">Väravate kataloog</a> · <a href="register.json">register.json</a> · <a href="register.txt">register.txt</a> · <a href="feed.xml">RSS</a> · <a href="#hosting">Hostingu astmed</a></p>
<p>Kataloog ütleb, mis väravad olemas on. See leht ütleb, kuidas inimene neid uksena kasutab: mis data kätte saab ja mis formaadis, kuhu saab ise data saata ja miks, ning mis data on ajatundlik ja tasub endale koopia salvestada enne kui kaob. Midagi päriselt ei saadetud, saatmine on ainult kirjeldatud.</p>
<p><b>{len(rows)} väravat · saatmine tõendatud {send_count} · elus testitud näiteid {tested_count} · snapshotid {len(snap['snapshots'])}</b></p>
<div class="bar"><input id="q" type="search" placeholder="Otsi väravat, formaati, riiki" aria-label="Otsing">
<select id="fsend" aria-label="Saatmine"><option value="">saatmine: kõik</option><option value="jah">saata saab (tõendatud)</option><option value="ei">kontrollimata</option></select>
<select id="fsave" aria-label="Salvestus"><option value="">salvestus: kõik</option><option>kõrge</option><option>keskmine</option><option>madal</option></select>
<select id="ffmt" aria-label="Formaat"><option value="">formaat: kõik</option><option>csv</option><option>json</option><option>xml</option><option>sparql</option><option>mcp</option><option>rss</option><option>dcat</option><option>wms</option><option>openapi</option></select>
<button id="clear">Tühjenda</button><button id="big" aria-pressed="false">Suur kiri</button><span id="count" class="meta"></span></div>
<p id="empty" hidden>Tulemusi ei ole. Proovi lühemat otsingut või tühjenda filtrid.</p></header>
<details><summary><b>Salvestamise reegel ja snapshotid</b></summary><h2>Salvestamise reegel ja esimesed snapshotid</h2>
<p>Ajatundlik data: andmestike arvud, kirjeldused, litsentsitekstid ja staatus muutuvad või kaovad. Salvestada tasub väike metaandmete koopia kuupäeva ja päritoluga, ainult selge avatud litsentsi korral. Ebaselge litsentsi korral ainult märge, koopiat mitte. Bulk kraapimist ei tee, rate limit ja tingimusi austame.</p>
<ul>{snap_rows}</ul>

</details><details><summary><b>Avalda ise registritesse</b></summary><h2>Avalda ise registritesse</h2>
<p>Jah, saame oma MCP ja API samadesse registritesse avaldada, kus teised väravad on. Veel ei ole avaldatud. Teed ja näited, allikad kontrollitud 2026-12-29:</p>
<ul>
<li><b>Ametlik MCP register</b> (registry.modelcontextprotocol.io): server.json + mcp-publisher CLI, nimi io.github.* GitHubi tõendiga või domeeni DNS/HTTP tõendiga, register hoiab ainult metaandmeid, mitte koodi; preview olek, võib muutuda. Näide: io.github.Maailmaparandus/varavad-mcp. Allikas: https://agentsindex.org/guides/publish-mcp-server-to-official-registry/ (uuendatud 2026-11-18).</li>
<li><b>Andmete teabevärav:</b> andmestiku kirjelduse registreerimine organisatsiooni kontoga; sealt korjab data.europa.eu Eesti kataloogi edasi. Näide: Väravate kataloogi register andmestikuna.</li>
<li><b>data.europa.eu harvest:</b> kataloog peab andma DCAT-AP metaandmed OAI-PMH (eelistatud), CKAN API, SPARQL või RDF dump kaudu; taotlus kontaktvormiga, tüüp Get harvested. Allikas: https://dataeuropa.gitlab.io/data-provider-manual/how-to-publish/request-harvesting/ (kontrollitud 2026-12-29).</li>
<li><b>dataportals-registry:</b> üle 43 000 kataloogi register; meie kataloog kandidaadiks, kui püsiv URL ja kirjeldus olemas. Täpne lisamise tee kontrollimata.</li>
<li><b>APIs.guru:</b> OpenAPI spec stabiilsel URL-il, add-api vorm muutub GitHub issueks; järjekord võib olla aeglane, tuhanded töötlemata taotlused (2026-10 seis). Allikas: https://swipetolaunch.com/directories/apis-guru</li>
<li><b>public-apis GitHub nimekiri:</b> pull request ühe reaga; reegel: päris tasuta ligipääs või tasuta tase, turundus-PR ei lähe läbi. Allikas: https://codetrendy.com/blog/where-to-list-an-api-marketplaces-catalogs (reeglid loetud 2026-12-17).</li>
</ul>
<p><b>Meie esimesed kandidaadid, veel avaldamata:</b> 1) Väravate kataloogi MCP, otsib väravaid ja nende võimalusi; vaja: MCP server avalikul URL-il, server.json, GitHubi namespace tõend. 2) iDee ideede API; vaja: OpenAPI spec stabiilsel URL-il, tasuta lugemine, siis APIs.guru ja public-apis. Sammud on kirjas, avaldamist ei ole tehtud.</p>
<h2>Väravad kasutuse järgi</h2><main class="grid" id="grid">{cards}</main>

</details>
<h2>Leitavuse ahel: idee iDees, leitav igal pool</h2>
<p>Kui inimene postitab idee iDee portaali, ei pea leitavus sõltuma ainult Google õnnest. Idee pass on üks stabiilne URL pluss masinloetav kirje, mida teised väravad saavad korjata. Ausalt: ahel töötab ainult siis, kui iga lüli on päriselt ehitatud ja kvaliteedikriteeriumid täidetud, garantii ei ole.</p>
<ul>
<li><b>Struktureeritud metaandmed iga idee kohta</b> (schema.org + DCAT-AP): nimi, kirjeldus, autor, litsents, kuupäevad, teemad. Olemas täna: osaliselt registrites; ehitada: iga idee passil.</li>
<li><b>Avalik API + MCP + RSS + sitemap + llms.txt:</b> masinad ja AI-d leiavad ideed ilma otsingumootorita. Olemas täna: registrite JSON/RSS lehtedel; ehitada: ideede API ja MCP.</li>
<li><b>Andmete teabevärav → data.europa.eu:</b> iDee kataloog andmestikuna registreeritud organisatsiooni kontoga, siis võib data.europa.eu selle korjata Euroopa tasemele. Tingimused: DCAT-AP kvaliteet, avalik või kolmanda sektori raam, harvest ei ole garanteeritud. Ehitada.</li>
<li><b>MCP register:</b> iDee tööriistad kirjas, teised AI-d leiavad ja kasutavad. Ehitada, kandidaat Väravate MCP.</li>
<li><b>APIs.guru ja public-apis:</b> arendajad leiavad ideede API. Ehitada, vaja OpenAPI spec ja tasuta lugemine.</li>
<li><b>GitHub ja Zulip peeglid:</b> iga idee arutelu ja ajalugu leitav ka seal. Olemas täna: repo ja Zulip olemas; ehitada: idee kaupa sidumine.</li>
<li><b>Otsingumootorid:</b> ainult üks rada paljudest, mitte ainuke lootus.</li>
</ul>
<p>Tulemus inimesele: postitad ühe korra iDeesse, idee pass rändab väravate kaudu Euroopasse ja maailma, iga värav toob oma publiku. Mis täna olemas ja mis ehitada, on iga lüli juures ausalt märgitud.</p>
<details><summary><b>Jalg ukse vahel: avaldamispakett valmis (mustand)</b></summary><h2>Jalg ukse vahel: avaldamispakett valmis, midagi ei ole avaldatud</h2>
<p>Kas varakult avaldamine annab lihtsama jala ukse vahele kui ootamine? Jah, kolmel põhjusel, mis ajaga halvenevad: MCP registris on nimi püsiv ja ümber nimetada ei saa; ajalugu (snapshotid, kvaliteediskoor, harvest) ei saa tagantjärele teha; registrikirjed kopeeritakse teistesse kataloogidesse ja iga koopia on tagasilink. Reeglid lähevad rangemaks, mitte lõdvemaks (2026: org namespace nõuab Owner rolli, github.io tõend visati välja). Risk: MCP register on preview ja võib resetida, aga pakett on failidena meie käes ja uuesti avaldamine on üks käsk. Allikad kuupäevadega paketis.</p>
<ul>
<li><b>MCP server mustand:</b> ainult lugemine, anonüümne, tööriistad search_gates, get_gate, list_access_cards; majutus Vercel function /api/mcp; server.json kahe namespace valikuga (io.github.maailmaparandus/varavad või domeen ee.startupideas/varavad, soovitus domeen).</li>
<li><b>DCAT-AP voog mustand:</b> kataloog + register andmestikuna + distributsioonid, genereeritud registrist; ATV registreerimise checklist paketis.</li>
<li><b>OpenAPI mustand:</b> GET /gates, /gates/{id}, /access-cards; otsad veel deployimata, register.json elab täna.</li>
<li><b>llms.txt + sitemap mustandid</b> mõlemale lehele; aus ootus: llms.txt on odav lisakiht agentidele, Google seda ei kasuta.</li>
</ul>
<p>Pakett: zip-tests/varavad/publish-package/ (README, server.json x2, dcat-ap-feed.jsonld, openapi.json, llms.txt, sitemap.xml, build_package.py). Omaniku klikid iga tee avaldamiseks on README lõpus eraldi loetletud. Midagi ei ole väljapoole avaldatud.</p>
</details>
<h2 id="hosting">Hostingu astmed: miinimumist maksimumini</h2>
<p>Küsimus: kas meie serverid, API-d ja MCP vajavad kallist eriserverit või piisab tasuta, odavast VPS-ist, Verceli või GitHubi kontost või tavalisest veebimajutusest? Vastus: <b>praegu piisab tasuta astmest, kallis aste ei osta meile täna midagi juurde.</b> Aga astmed ja suured hüpped peavad olema kaardistatud, et iga hüpe tehakse õigel põhjusel, mitte hirmust või harjumusest. Hinnad kontrollitud 2026-12-29, iga hind on enne ostu uuesti kontrollida, hinnad liiguvad ja odavaimad plaanid müüakse läbi.</p>
<div class="grid">
<article class="card"><h3>Aste 0 — tasuta staatiline + funktsioonid: 0 €/kuu</h3>
<p><b>Mis:</b> Vercel Hobby või GitHub Pages. Meie tänane kodu.</p>
<p><b>Mis jookseb:</b> staatilised lehed, register JSON/RSS, otsing brauseris, üksikud API funktsioonid ja MCP ainult-lugemine funktsioonina, cron piiratud kujul.</p>
<p><b>Piirid:</b> Vercel Hobby 100 GB liiklust ja 1 miljon funktsioonikutset kuus, 4 CPU-tundi; ainult isiklik ja mitteäriline kasutus, limiidi täitumisel funktsioon peatub kuu lõpuni. GitHub Pages: sait kuni 1 GB, pehme 100 GB liiklus, ainult staatiline, äriline SaaS ei ole lubatud.</p>
<p><b>Meie koormus:</b> 35 värava register ja lehed on megabaidid, liiklus hinnanguliselt väike, analüütikat ei ole mõõdetud. Aste 0 katab meid hinnanguliselt varuga.</p>
<p><b>Hüppe põhjus:</b> raha teenimine või sponsorlus, mis muudab kasutuse äriliseks; või limiit päriselt täis.</p></article>
<article class="card"><h3>Aste 1 — Vercel Pro: 20 $/kuu</h3>
<p><b>Mis:</b> sama platvorm, äriline kasutus lubatud, 20 $ kasutus krediiti sees, 1 TB liiklust.</p>
<p><b>Mis jookseb:</b> kõik astme 0 asjad pluss pikemad funktsioonid, tiim, paremad logid. Andmebaas eraldi teenusena juurde, näiteks hallatud Postgres tasuta või odaval astmel.</p>
<p><b>Piirid:</b> ikka funktsioonimudel: alalist protsessi, websocketi serverit ega rasket taustatööd ei ole; iga asi on päring ja vastus.</p>
<p><b>Hüppe põhjus:</b> esimene maksev klient või sponsor; või funktsioonide limiidid hakkavad tööd segama. See on juriidiline hüpe, mitte tehniline.</p></article>
<article class="card"><h3>Aste 2 — odav VPS: umbes 4–7 €/kuu</h3>
<p><b>Mis:</b> Hetzneri klassi virtuaalserver, 2 vCPU, 4 GB RAM, 40 GB NVMe, 20 TB liiklust. Detsember 2026: vana CX22 umbes 4,5 €, uuem CX23 umbes 5,5 €, käibemaksuta; odavaim aste on korduvalt läbi müüdud ja hinnad tõusid 2026, seega hind ja saadavus enne ostu kontrollida.</p>
<p><b>Mis jookseb:</b> kõik, mis ühel Linuxi masinal jookseb: API ja MCP alalise protsessina, Postgres andmebaas kirjutamisega, taustatöölised ja cron, websocketid, Zulip või muud teenused, skannide vastuvõtt ja töötlus. See on esimene aste, kus meil on oma masin.</p>
<p><b>Piirid:</b> haldus on meie töö: uuendused, varukoopiad, turve, seire. Üks masin on üks rikepunkt. E-post oma serverist on deliverability mõttes halb idee, e-post jääb eraldi teenuseks.</p>
<p><b>Hüppe põhjus:</b> alaline protsess, kirjutav andmebaas oma kontrolli all, taustatööd, websocketid või audititeenus, mis peab ise tööd tegema. See on suurim võimekuse hüpe ja kõige odavam.</p></article>
<article class="card"><h3>Kõrvaltee — tavaline veebimajutus: umbes 12–30 €/kuu</h3>
<p><b>Mis:</b> jagatud majutus nagu veebimajutus.ee Standard umbes 11,95 €/kuu aastamaksega, Pluss 17,95 €, Preemium 23,95 €, käibemaksuta, kontrollitud 2026-12.</p>
<p><b>Mis jookseb:</b> PHP ja MySQL/MariaDB, WordPress, e-post oma domeeniga, cron piiratud kujul. Hea domeeni, e-posti ja lihtsa PHP lehe jaoks, Eesti tugi ja arve.</p>
<p><b>Piirid:</b> alalist Node protsessi, oma MCP serverit, websocketi ega vaba taustatööd ei ole; ressursid on jagatud ja piiratud. Meie API ja MCP jaoks vale tööriist, e-posti ja domeeni jaoks õige.</p>
<p><b>Roll meie kaardil:</b> mitte redeliaste, vaid kõrvalteenus: domeenid ja e-post sealt, rakendus mujalt.</p></article>
<article class="card"><h3>Aste 3 — dedicated server: umbes 99 €/kuu</h3>
<p><b>Mis:</b> oma füüsiline masin, Hetzner AX42 klass: 8 tuuma, 64 GB RAM, 2×512 GB NVMe, piiramatu liiklus 1 Gbit. Detsember 2026 hind 99 €/kuu pluss 49 € seadistus, käibemaksuta. Vanad umbes 45 € hinnad on aegunud, odav ots kadus 2026 lineupist.</p>
<p><b>Mis jookseb:</b> kõik astme 2 asjad suurelt: mitu teenust, suured andmebaasid, rasked arvutused, skannid, kohalikud mudelid väiksemas mahus.</p>
<p><b>Piirid:</b> ikka üks masin ja üks rikepunkt, haldus meie töö. Raha eest saab võimsust, mitte töökindlust.</p>
<p><b>Hüppe põhjus:</b> VPS jääb päriselt kitsaks: RAM, CPU või ketas täis mõõdetud koormusega, mitte tundega. Enne seda on dedicated raha raiskamine.</p></article>
<article class="card"><h3>Aste 4 — HA, hallatud ja enterprise: sadadest eurodest üles</h3>
<p><b>Mis:</b> mitu masinat, koormusjaotus, hallatud andmebaas varukoopiate ja automaatse taastumisega, seire ja valve, SLA leping, nõuetele vastavuse paberid.</p>
<p><b>Mis jookseb:</b> teenus, mille kohta lubame klientidele või asutustele töökindlust protsentides ja vastame katkestuse eest.</p>
<p><b>Piirid:</b> hind ja keerukus; vale varakult tehtuna sööb arenduse aja ja raha.</p>
<p><b>Hüppe põhjus:</b> maksev asutus või leping, mis nõuab SLA-d, andmete asukohta või auditit. See hüpe tehakse kliendi nõudel ja kliendi rahaga, mitte ette.</p></article>
</div>
<h3>Suured hüpped ühes reas</h3>
<ul>
<li><b>0 → 1:</b> juriidiline hüpe, äriline kasutus. 20 $/kuu.</li>
<li><b>1 → 2:</b> võimekuse hüpe, oma masin: alaline protsess, kirjutav andmebaas, taustatööd. Umbes 4–7 €/kuu, odavam kui aste 1, aga haldus meie peal.</li>
<li><b>2 → 3:</b> võimsuse hüpe, ainult mõõdetud kitsikuse korral. Umbes 99 €/kuu.</li>
<li><b>3 → 4:</b> lubaduse hüpe, töökindlus ja paberid lepinguga. Sadadest eurodest üles.</li>
</ul>
<h3>Meie tee ja kuukulu näited</h3>
<ul>
<li><b>Täna:</b> aste 0, 0 €/kuu. Lehed, register, RSS, MCP mustand paberil, jooksev server veel ehitada. Koormus on hinnanguliselt nii väike, et limiidid ei ole lähedal, mõõdetud analüütikat veel ei ole.</li>
<li><b>Esimene raha või sponsor:</b> aste 1, 20 $/kuu, või kohe aste 2 umbes 5 €/kuu, kui samal ajal on vaja alalist protsessi. Mõlemad korraga on ka mõistlik: Vercel ees, VPS taga.</li>
<li><b>Audititeenus või kirjutav portaal:</b> aste 2 pluss varukoopiad (Hetzneri automaatne varukoopia on umbes 20% serveri hinnast, umbes 1 €/kuu) ja e-post eraldi (veebimajutus Start umbes 6,95 €/kuu aastamaksega). Kokku jämedalt 13–18 €/kuu käibemaksuta kogu taristu, domeeni hind lisaks.</li>
<li><b>Asutuse leping SLA-ga:</b> aste 4, hind lepingu järgi.</li>
</ul>
<p><b>Oluline:</b> server.json, API kuju ja registri formaat jäävad igal astmel samaks. Aste vahetab ainult seda, kus kood jookseb, mitte seda, mida maailm näeb. Seepärast ei ole varakult odav aste lõks: MCP kirje registris ja API aadress jäävad samaks, kui ees on meie oma domeen; vercel.app alamdomeenil aadress masina vahetusega muutuks, seega oma domeen on selle lubaduse tingimus.</p>
<p class="meta">Allikad, kontrollitud 2026-12-29, hinnad enne ostu uuesti kontrollida: Vercel Hobby/Pro piirid ja 20 $ Pro https://resilis.io/guides/vercel-pricing/ (kontrollitud 2026-12-25); GitHub Pages piirid https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits ; Hetzner VPS hinnad ja läbimüük https://cloudtally.eu/hetzner-cloud-prices (kontrollitud 2026-12-27) ja https://serverspotter.com/tool/hetzner-cloud ; Hetzner dedicated AX42 99 € https://vpsprovider.io/hetzner-vs-ovh (hinnad 2026-12-28); veebimajutus.ee paketid https://launchbox.lv/p/veebimajutus-ee (uuendatud 2026-12-25).</p>
<h2>Versioonid</h2><p><a href="vana-v1.html">v1</a> · <a href="vana-v2.html">v2</a> · <a href="vana-v3.html">v3</a> · <a href="vana-v4.html">v4</a> avaldamispaketi kokkuvõte (jalg ukse vahel) · <a href="index.html">v{VERSION}</a> hostingu astmekaart miinimumist maksimumini</p><p>Kataloog jääb eraldi: <a href="https://idee-varavad-eesti1.vercel.app/">idee-varavad-eesti1.vercel.app</a></p>
<script>
const q=document.getElementById('q'),fs=document.getElementById('fsend'),fv=document.getElementById('fsave'),ff=document.getElementById('ffmt');
function fold(s){{return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')}}
function run(){{let n=0;document.querySelectorAll('#grid .card').forEach(c=>{{
 const ok=(!q.value||fold(q.value).split(/\s+/).every(w=>fold(c.dataset.text).includes(w)))&&(!fs.value||c.dataset.send===fs.value)&&(!fv.value||c.dataset.save===fv.value)&&(!ff.value||c.dataset.formats.includes(ff.value));
 c.style.display=ok?'':'none';if(ok)n++}});
 document.getElementById('count').textContent=n+' väravat';document.getElementById('empty').hidden=n>0}}
[q,fs,fv,ff].forEach(e=>e.addEventListener('input',run));run();
document.getElementById('clear').onclick=()=>{{q.value='';fs.value='';fv.value='';ff.value='';run()}};
document.getElementById('big').onclick=e=>{{document.body.classList.toggle('big');e.target.setAttribute('aria-pressed',document.body.classList.contains('big'))}};
</script></body></html>"""
assert not re.search(r"[★☆✪✩⛤⛥]",page)
(OUT/"index.html").write_text(page)
print("version",VERSION,"gates",len(rows),"send",send_count,"tested",tested_count,"bytes",len(page))
print(collections.Counter(r["save_priority"] for r in rows))
