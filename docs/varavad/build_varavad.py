#!/usr/bin/env python3
"""Build Väravate kataloog: single self-contained offline HTML + raw txt/json/RSS
from data/varavad-register.json. Owner 2026-12-29: our own catalogue+frontend over
all data gates, online AND offline, weekly update spots new gates.
Regenerate: python3 build_varavad.py  (bumps version, keeps vana-vN.html)"""
import json, html, pathlib, collections, datetime, shutil, re
from zoneinfo import ZoneInfo
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).parent
REG = ROOT / "data/varavad-register.json"
d = json.load(open(REG)); gates = d["gates"]
now = datetime.datetime.now(ZoneInfo("Europe/Tallinn")).strftime("%Y-%m-%d %H:%M")
ids = [g["id"] for g in gates]
assert len(set(ids)) == len(ids), "duplicate gate ids"
_blob = REG.read_text(encoding="utf-8")
for _pat in [r"gh[pousr]_[A-Za-z0-9]{20,}", r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}",
             r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY", r"[★☆✪✩⛤⛥]"]:
    assert not re.search(_pat, _blob), f"secret/star guard hit: {_pat}"
_vf = OUT / "version.txt"
VERSION = int(_vf.read_text()) + 1 if _vf.exists() else 1
# keep previous version reachable
if (OUT / "index.html").exists() and VERSION > 1:
    shutil.copy(OUT / "index.html", OUT / f"vana-v{VERSION-1}.html")
_vf.write_text(str(VERSION))
UPDATES = d.get("updates", 1)
by_country = collections.Counter(g["country"] for g in gates)
mcp = [g for g in gates if any("MCP" in m for m in g.get("machine", []))]
api = [g for g in gates if any(("API" in m or "SPARQL" in m) for m in g.get("machine", []))]
anon = [g for g in gates if g.get("anonymous_read") is True]
offl = [g for g in gates if g.get("offline_export") is True]

# raw feeds
shutil.copy(REG, OUT / "register.json")
ACC = ROOT / "data/varavad-access-cards.json"
acc = json.load(open(ACC)) if ACC.exists() else {"cards": []}
if ACC.exists(): shutil.copy(ACC, OUT / "access-cards.json")
txt = [f"VARAVATE KATALOOG - raw text, generated {now} EET, version {VERSION}",
       f"{len(gates)} gates: " + ", ".join(f"{k} {v}" for k, v in sorted(by_country.items())),
       f"MCP {len(mcp)} | API/SPARQL {len(api)} | anonymous read {len(anon)} | offline export {len(offl)}", ""]
for g in sorted(gates, key=lambda x: (x["country"], x["name"])):
    txt += [f"[{g['id']}] {g['name']} ({g['country']}) {g['url']}",
            f"  what: {g.get('catalogue_what','')}",
            f"  machine: {', '.join(g.get('machine',[]))} | api: {g.get('api_url') or '-'}",
            f"  anonymous_read: {g.get('anonymous_read')} | auth_write: {g.get('auth_write')} | offline_export: {g.get('offline_export')}",
            f"  licence: {g.get('licence','')} | languages: {', '.join(g.get('languages',[]))} | checked: {g.get('checked','')}",
            f"  evidence: {g.get('evidence','')}",
            f"  fit: {g.get('fit_for_idee','')}",
            f"  operator: {g.get('operator','teadmata')} ({g.get('operator_country','')}) | counts: {g.get('counts','')}",
            f"  allows: {g.get('allows',{})}",
            f"  cross-registry: {g.get('cross_registry',{})}",
            f"  history: {g.get('history',[])}",
            f"  fingerprint: {g.get('fingerprint',{})}", ""]
(OUT / "register.txt").write_text("\n".join(txt), encoding="utf-8")
items = "".join(
    f"<item><title>{html.escape(g['name']+' ('+g['country']+')')}</title>"
    f"<link>https://idee-varavad-eesti1.vercel.app/#{g['id']}</link><guid>{g['id']}-{g.get('checked','')}</guid>"
    f"<description>{html.escape(g.get('catalogue_what','')+' | '+', '.join(g.get('machine',[])))}</description></item>"
    for g in sorted(gates, key=lambda x: x.get("checked", ""), reverse=True))
(OUT / "feed.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
    f"<title>Väravate kataloog</title><link>https://idee-varavad-eesti1.vercel.app/</link>"
    f"<description>Data gates catalogue, generated {now}</description>{items}</channel></rss>", encoding="utf-8")

def esc(x): return html.escape(str(x if x is not None else ""))
def yn(v):
    return {True: "jah", False: "ei"}.get(v, "kontrollimata")

# v5: highlighted single fingerprint per gate, only from existing verified evidence
_srv_counts = collections.Counter(g.get("fingerprint", {}).get("server_header") for g in gates)
def highlight(g):
    f = g.get("fingerprint", {}); srv = f.get("server_header", "")
    sec = f.get("security_headers", [])
    if srv and srv != "ei avaldata" and _srv_counts[srv] == 1:
        return f"Serveripäis „{srv}“ — ainus selline kõigi {len(gates)} värava seas kataloogis."
    if any("MCP" in m for m in g.get("machine", [])):
        return f"MCP masinliides olemas ({', '.join(g['machine'])}) — AI saab otse küsida."
    if len(sec) >= 6:
        return f"{len(sec)} turvapäist näha — kataloogi tugevamaid päiseprofiile."
    if f.get("tls_version") == "TLSv1.2":
        return f"TLS ainult 1.2 (väljastaja {f.get('tls_issuer','')}) — enamik kataloogist on 1.3 peal."
    if srv and srv != "ei avaldata":
        return f"Serveripäis „{srv}“, TLS {f.get('tls_version','')} ({f.get('tls_issuer','')})."
    if g.get("counts") and "kontrollimata" not in g["counts"]:
        return f"Maht tõendiga: {g['counts']}."
    if f.get("tls_issuer") and f.get("tls_issuer") != "teadmata":
        return f"TLS {f.get('tls_version','')}, sertifikaadi väljastaja {f['tls_issuer']}, aegub {f.get('tls_expiry','')}."
    return "Sõrmejälg osaliselt kontrollimata — ausalt märgitud, mitte välja mõeldud."
# v5 raw ingest files beside page
for _src, _dst in [(ROOT/"data/varavad-scan-inbox.schema.json", "scan-inbox-schema.json"),
                   (ROOT/"data/scan-inbox/README.md", "scan-inbox-README.txt"),
                   (ROOT/"data/scan-inbox/OWN-HOME-SELF-SCAN.md", "own-home-self-scan.txt")]:
    if _src.exists(): shutil.copy(_src, OUT/_dst)
cards = []
for g in sorted(gates, key=lambda x: (x["country"] != "EE", x["country"], x["name"])):
    mach = " ".join(f'<span class="tag">{esc(m)}</span>' for m in g.get("machine", []))
    search = esc(" ".join([g["id"], g["name"], g["country"], g.get("catalogue_what", ""),
                           " ".join(g.get("machine", [])), g.get("fit_for_idee", ""), g.get("operator",""), g.get("licence",""), g.get("counts",""), str(g.get("allows",{})), str(g.get("cross_registry",{})), str(g.get("fingerprint",{})), " ".join(h.get("what","") for h in g.get("history",[])), g["url"]]).lower())
    cards.append(f'''<article class="card" id="{g['id']}" data-country="{esc(g['country'])}"
 data-mcp="{1 if g in mcp else 0}" data-api="{1 if g in api else 0}"
 data-anon="{1 if g.get('anonymous_read') is True else 0}" data-off="{1 if g.get('offline_export') is True else 0}"
 data-search="{search}">
<div class="top"><span class="cc">{esc(g['country'])}</span><span class="id">{g['id']}</span><span class="chk">kontrollitud {esc(g.get('checked',''))}</span></div>
<h2><a href="{esc(g['url'])}" rel="noopener">{esc(g['name'])}</a></h2>
<p>{esc(g.get('catalogue_what',''))}</p>
<p class="tags">{mach}</p>
{('<p class="hl"><b>Sõrmejälje pärl:</b> '+esc(highlight(g))+'</p>') if highlight(g) else ''}
<ul>
<li>Masinliides: {('<a href="'+esc(g['api_url'])+'" rel="noopener">'+esc(g['api_url'])+'</a>') if g.get('api_url') else 'eraldi API aadress kontrollimata'}</li>
<li>Anonüümne lugemine: <b>{yn(g.get('anonymous_read'))}</b> · Kirjutamine kontoga: <b>{yn(g.get('auth_write'))}</b> · Offline eksport: <b>{yn(g.get('offline_export'))}</b></li>
<li>Litsents: {esc(g.get('licence','kontrollimata'))} · Keeled: {esc(', '.join(g.get('languages',[])))}</li>
<li>Sobivus iDeele: {esc(g.get('fit_for_idee',''))}</li>
</ul>
<details><summary>Süvamaatriks: operaator, õigused, ajalugu, sõrmejälg</summary>
<ul>
<li><b>Operaator:</b> {esc(g.get('operator','teadmata'))} ({esc(g.get('operator_country',''))})</li>
<li><b>Mida lubab:</b> lugemine {esc(g.get('allows',{}).get('read',''))} · kirjutamine/postitamine/registreerimine {esc(g.get('allows',{}).get('write_post_register',''))} · piirangud (rate limit): {esc(g.get('allows',{}).get('rate_limits',''))}</li>
<li><b>Režiimid:</b> {esc(', '.join(g.get('modes',[])))} · <b>Maht:</b> {esc(g.get('counts','kontrollimata'))}</li>
<li><b>Ristregistrid:</b> data.europa.eu: {esc(g.get('cross_registry',{}).get('data_europa_eu',''))} · dataportals: {esc(g.get('cross_registry',{}).get('dataportals_registry',''))} · MCP register: {esc(g.get('cross_registry',{}).get('mcp_registry',''))}</li>
<li><b>Ajalugu / millal paremaks läks:</b> {esc('; '.join(h.get('date','')+' '+h.get('what','') for h in g.get('history',[])) or 'teadmata')}</li>
<li><b>Passiivne sõrmejälg</b> ({esc(g.get('fingerprint',{}).get('checked',''))}): HTTP {esc(g.get('fingerprint',{}).get('http_status',''))} · serveripäis {esc(g.get('fingerprint',{}).get('server_header',''))} · TLS {esc(g.get('fingerprint',{}).get('tls_version',''))}, väljastaja {esc(g.get('fingerprint',{}).get('tls_issuer',''))}, aegub {esc(g.get('fingerprint',{}).get('tls_expiry',''))} · DNS A kirjeid {esc(g.get('fingerprint',{}).get('dns_a_count',''))} · turvapäised {esc(', '.join(g.get('fingerprint',{}).get('security_headers',[])) or 'pole näha')} · robots.txt {esc(g.get('fingerprint',{}).get('robots_txt',''))} · sitemap {esc(g.get('fingerprint',{}).get('sitemap_xml',''))} · security.txt {esc(g.get('fingerprint',{}).get('wellknown_security_txt',''))} · olekuleht {esc(g.get('fingerprint',{}).get('status_page',''))} · avalik kood {esc(g.get('fingerprint',{}).get('public_code',''))}</li>
</ul></details>
<details><summary>Tõend</summary><p>{esc(g.get('evidence',''))}</p></details>
<details><summary>Näita rohkem: nerd-kiht, kogu süvainfo just in case</summary>
<pre style="white-space:pre-wrap;overflow-wrap:anywhere;font-size:.82em">{esc(json.dumps(g, ensure_ascii=False, indent=1))}</pre></details>
</article>''')
countries = "".join(f'<option value="{esc(c)}">{esc(c)} ({n})</option>' for c, n in sorted(by_country.items()))

acc_rows = "".join(
    f"<tr><td>{esc(c.get('account',''))}</td><td>{esc(c.get('gate_id',''))}</td><td>{esc(c.get('access_type',''))}</td>"
    f"<td>{esc(c.get('scope',''))}</td><td>{esc(c.get('level',''))}</td><td><b>{esc(c.get('status',''))}</b></td>"
    f"<td>{esc(c.get('approval_class',''))}</td><td>{esc(c.get('credential_lives',''))}</td>"
    f"<td>{esc(c.get('last_verified',''))}</td><td>{esc(c.get('notes',''))}</td></tr>"
    for c in acc.get("cards", []))
access_section = f"""<section class="card" style="margin-top:10px"><h2>Arvutiministeeriumi meistriarhiiv ja ligipääsukaardid</h2>
<p><b>Meistriarhiiv:</b> parimad valitud väravad on ülal kureeritult, igaüks tõendiga. Täisarhiiv on kihiline: kureeritud väravad siin, korjatavad registrid (dataportals-registry üle 43 000 kataloogi, data.europa.eu 213 kataloogi, MCP register 109 342 serverit 2026-12-28) masinlugemiseks, nädalane radar uute väravate jaoks. Käsitsi 43 000 kirjet ei loeta.</p>
<p><b>Ligipääsukaardid:</b> iga AI/konto iga värava kohta üks rida — kes, mis värav, mis tüüpi ligipääs, lugemine või kirjutamine, tase L0–L3, olek, kus volitus elab (ainult nimi, <b>mitte kunagi väärtus</b>), viimane kontroll. Erinevad Muse kontod ei näe üksteist automaatselt; see register ja leht on sild, mida iga AI loeb ja uuendab.</p>
<p><b>Kinnitusklassid:</b> <b>roheline</b> = ainult lugemine, eelnevalt lubatud. <b>kollane</b> = piiratud kirjutamine oma projekti, tühistatav volitus. <b>punane</b> = raha, kustutamine, master-volitus, konto seaded — ainult omaniku klõps. <b>Auto-klõpsajat, mis kõik lubab, ei tehta:</b> kinnituskaart on selleks, et inimene näeks tagajärgedega tegevust; kõik-luba annaks vaikselt ka raha ja kustutamise õiguse ning lõhuks punase klassi.</p>
<div style="overflow-x:auto"><table border="1" cellspacing="0" cellpadding="5" style="border-collapse:collapse;font-size:.9em">
<tr><th>Konto / AI</th><th>Värav</th><th>Tüüp</th><th>Ulatus</th><th>Tase</th><th>Olek</th><th>Klass</th><th>Volitus elab</th><th>Kontrollitud</th><th>Märkus</th></tr>
{acc_rows}</table></div>
<p>Masinloetav: <a href="access-cards.json">access-cards.json</a> (eraldi failina kaasas, üksiku HTML-i salvestamisel lae ka see alla). Uus AI lisab oma read sinna, ei leiuta teiste omi.</p></section>"""

audit_sections = """<section class="card" style="margin-top:10px"><h2>Passiivne sõrmejälg: Arvutiministeeriumi auditi meetod</h2>
<p>Enne väravaga töötamist ei tea keegi, mis selle sees on, mis režiimides see töötab ja millal see paremaks läks. Seepärast on iga värava kaardil <b>süvamaatriks</b>: operaator, mida lubab (lugemine, kirjutamine, postitamine, registreerimine, anonüümne või kontoga, piirangud, litsents), režiimid (API, MCP, SPARQL, RSS, DCAT, bulk, offline), maht, keeled, ristregistrid, ajalugu kuupäevadega ja passiivne sõrmejälg. Teadmata on ausalt teadmata, mitte välja mõeldud.</p>
<p><b>Kontrolli astmed:</b></p>
<ul>
<li><b>Aste 0 — passiivne avalik:</b> ainult avalik tõend — HTTP päised, TLS sertifikaadi väljastaja ja aegumine, DNS, robots.txt, sitemap, .well-known/security.txt, olekuleht, avalik koodihoidla, ristregistrite võrdlus. Võimalikud lisaallikad, kus litsents lubab: avalikud skannimisandmebaasid (näiteks Shodan/Censys avalikud andmed). Kedagi ei puudutata.</li>
<li><b>Aste 1 — viisakas põhi:</b> ühendume ainult teenuse enda avaldatud portidele (80/443, API lõpp-punkt) nagu tavaline klient ja loeme, mida server ise kuulutab (Server päis, TLS, operatsioonisüsteemi vihjed, mida server ise välja annab). Portide läbikammimist ei tehta. See leht on tehtud astmetega 0 ja 1.</li>
<li><b>Aste 2 — aktiivne sõrmejälg ja portide skannimine:</b> ainult oma või kirjalikult volitatud süsteemidel. Suuremad skannimised tulevad hiljem teiste teenuste ja arvutite kaudu, kui selleks on õige koht ja luba. IoT ja teiste registrite ristkontroll kuulub samuti tulevase audititeenuse juurde.</li>
</ul>
<p><b>Miks see väärtus on:</b> sama server võib pakkuda EL-le korralikku teenust ja samal ajal jagada mujal prahti. Ristregistrite ja avalike signaalide võrdlus näitab sellise vastuolu ära ilma kedagi skannimata. Meie korduvad auditid annavad sellele lisaväärtuse, mida ühekordne linkide nimekiri ei anna.</p></section>
<section class="card" style="margin-top:10px"><h2>Audit kui teenus (kontseptsioon)</h2>
<p>Süvaaudit, mille eest keegi võiks tulevikus maksta või mida sponsor toetaks: elusus ja vastamiskiirus, võimaluste maatriks (API/MCP/SPARQL/RSS/DCAT/bulk/offline), litsentsi selgus, muutuste valve (millal värav paremaks või halvemaks läks), ristregistrite kooskõla (data.europa.eu, dataportals, MCP register), passiivne sõrmejälg ja aruanne kuupäevadega tõenditega.</p>
<p><b>Aus seis:</b> midagi ei ole veel müüdud ja ühtegi tasulist teenust ei ole loodud. See on kontseptsioon, mille alus on see kataloog.</p>
<p><b>Omaniku visioon (kontrollimata):</b> linnapea.ee ja Euroopa kohalike institutsioonide ühendamine, hiljem maailmas — väravate kataloog ja audit oleks selle usalduskiht: iga kohalik institutsioon näeb, millised väravad on elus, mida need lubavad ja kes neid käitab.</p></section>"""

ingest_sections = """<section class="card" style="margin-top:10px"><h2>Skanni-vastuvõtt on valmis enne suuri skanne</h2>
<p>Suuremad ja professionaalsemad skannid tulevad hiljem teiste teenuste ja arvutite kaudu. Taristu on selleks <b>ette ehitatud</b>, et tulemused saaksid sisse tulla ja mahtuda: masinskeem, valideerija ja inbox-kaust on olemas, kuigi ühtegi võõrast skanni pole tehtud.</p>
<ul>
<li><b>Skeem:</b> <a href="scan-inbox-schema.json">scan-inbox-schema.json</a> — allikas, kuupäev, sihtvärav/domeen, <b>volituse alus kohustuslik</b> (oma süsteem / kirjalikult volitatud / avalik andmebaas / passiivne avalik), pordid/teenused/OS/TLS leiud, toorfaili viide SHA-256-ga, litsents salvestamiseks ja avaldamiseks.</li>
<li><b>Valideerija:</b> <code>validate_scan_inbox.py</code> (testid 4/4: kehtiv näidis läbib, volituseta kirje kukub, saladusekujuline väärtus lükatakse tagasi, aste 2 nõuab oma/volitatud alust).</li>
<li><b>Inbox:</b> <a href="scan-inbox-README.txt">scan-inbox-README.txt</a> — failinimi kuupäev_värav_allikas.json, sha256 manifest, kuidas teine teenus või arvuti tulemuse toimetab.</li>
<li><b>Astmed jäävad:</b> 0 passiivne avalik, 1 viisakas põhi ainult avaldatud portidele, 2 aktiivne ainult oma või volitatud süsteemidel.</li>
</ul></section>
<section class="card" style="margin-top:10px"><h2>Oma kodu eneseskann</h2>
<p>Omanik pakkus oma koduarvutit katseks. <b>Ruuteri tõttu</b> näeb väljast vaadates ainult ruuterit (NAT varjab arvuti), seest vaadates näeb arvuti oma teenuseid — mõlemad vaated on kasulikud ja lähevad kataloogi eraldi kirjetena, alusega <b>oma süsteem</b>.</p>
<p>Komplekt: <a href="own-home-self-scan.txt">own-home-self-scan.txt</a> — Windows <code>Get-NetTCPConnection -State Listen</code>, Linux <code>ss -tulpn</code>, väljastvaade avalikest andmebaasidest omaniku enda aadressi kohta. Omanik käivitab ise; Muse omaniku IP-d ei skanni. Ruuteri tagant vähe infot saamine on hea uudis: NAT töötab. Väärtus on meetodi läbiproovimine oma süsteemil.</p></section>"""
_labels={1:'esimene kataloog',2:'sisult v1 koopia, õppetund',3:'otsingu parandus + ligipääsukaardid',4:'süvamaatriks + passiivne sõrmejälg + audititeenus',5:'nerd-kihid + sõrmejälje pärl + skanni-vastuvõtt + koduskann'}
versions = " · ".join([f'<a href="vana-v{i}.html">v{i} ({_labels.get(i,"")})</a>' for i in range(1, VERSION)] +
                       [f"<b>v{VERSION} (praegune, {_labels.get(VERSION,'')})</b>"]) if VERSION > 1 else f'<b><a href="./">v{VERSION} (praegune, esimene)</a></b>'
page = f'''<!DOCTYPE html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Väravate kataloog — andmeväravad Eestis, Euroopas ja maailmas</title>
<style>
*{{box-sizing:border-box}} body{{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:10px 14px;color:#17202a;background:#f7f5ef}}
header{{border-bottom:3px solid #0b6e4f;padding-bottom:6px;margin-bottom:8px}}
h1{{font-size:1.45em;margin:0}} .ver{{font-size:.85em;color:#444}}
nav a{{margin-right:10px}} a{{color:#0b5cad}}
.controls{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}}
input[type=search]{{flex:1 1 220px;font-size:1em;padding:7px}}
select,button{{font-size:1em;padding:6px 9px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
.card{{background:#fff;border:1px solid #d8d2c4;border-left:5px solid #0b6e4f;padding:9px 12px}}
.card a{{overflow-wrap:anywhere}} .card h2{{font-size:1.12em;margin:2px 0}} .card p{{margin:4px 0}} .card ul{{margin:4px 0;padding-left:18px}}
.top{{display:flex;gap:8px;font-size:.82em;color:#555}} .cc{{font-weight:700;background:#0b6e4f;color:#fff;padding:0 6px}}
.tag{{background:#e8f2ec;border:1px solid #b9d4c4;padding:0 6px;margin-right:4px;font-size:.85em}}
body.big{{font-size:19px;line-height:1.65;letter-spacing:.02em}}
.hl{{background:#fff8e6;border:1px solid #e3cf8f;padding:4px 8px}}
.hidden{{display:none}} footer{{margin-top:14px;border-top:2px solid #d8d2c4;padding-top:8px;font-size:.9em}}
</style></head><body>
<header><h1>Väravate kataloog</h1>
<div class="ver">Versioon {VERSION} · uuendusi {UPDATES} · genereeritud {now} EET · {len(gates)} väravat · MCP {len(mcp)} · API/SPARQL {len(api)} · anonüümne lugemine {len(anon)} · offline eksport {len(offl)}</div>
<nav><a href="register.txt">register.txt</a><a href="register.json">register.json</a><a href="feed.xml">RSS</a>
<a href="https://idee-info-eesti1.vercel.app/">Info koondleht</a><a href="https://idee-uuringud-eesti1.vercel.app/">Süvauuringud</a><a href="https://idee-ligipaas-eesti1.vercel.app/">Ligipääsuteed</a></nav>
<div class="controls">
<input type="search" id="q" placeholder="Otsi: riik, MCP, API, nimi..." aria-label="Otsing">
<select id="country" aria-label="Riik"><option value="">Kõik riigid</option>{countries}</select>
<label><input type="checkbox" id="f-mcp"> MCP</label>
<label><input type="checkbox" id="f-api"> API/SPARQL</label>
<label><input type="checkbox" id="f-anon"> anonüümne</label>
<label><input type="checkbox" id="f-off"> offline eksport</label>
<button id="big" aria-pressed="false">Suur tekst</button>
<button id="fontminus" aria-label="Väiksem kiri">A-</button><button id="fontplus" aria-label="Suurem kiri">A+</button>
<span id="count"></span></div><p style="margin:2px 0">Eesti, Euroopa ja maailma andmeväravad, töötab ka <b>offline</b> ühe failina.</p>
</header>
<details class="card" style="margin-bottom:10px"><summary><b>Kui palju väravaid üldse on</b> (43 000+ kataloogi, 109 342 MCP serverit — ava täpsemalt)</summary>
<p>Käsitsi kõiki üles lugeda ei saa ega tohi proovida. Maailmas on kümneid tuhandeid katalooge, seega on see leht <b>kureeritud kiht</b>: väravad, mida me ise kontrollisime ja mis iDeele sobivad. Selle all on <b>korjatavad registrid</b>, kust masin saab tuhandeid kirjeid, ja peal <b>nädalane radar</b>, mis vaatab, kas uusi väravaid on tekkinud.</p>
<ul>
<li><b>dataportals-registry</b> (oktoober 2026): üle <b>43 000 kataloogi</b> kokku — geoportaalid 24 752, teadusrepod 8 404, avaandmete portaalid 5 967 (umbes 5 700 aktiivset), indikaatoriportaalid 3 405, riigilipuga märgitud 613.</li>
<li><b>data.europa.eu</b>: 213 kataloogi, 36 riiki, umbes 1,73 miljonit andmestikku ühes korjes.</li>
<li><b>MCP ametlik register</b> (2026-12-28): 109 342 serverit, kasv umbes 800–1 279 päevas; ainult umbes 59% kaugserveritest vastab tööriistade nimekirjale. Arv kasvab, kvaliteet kõigub — seepärast kureeritud kiht.</li>
<li><b>Eesti andmete teabevärav</b>: 8 517 kirjet (oktoober 2026). <b>RIHA</b>: 1 373 süsteemi, 446 organisatsiooni. RIHA võib tulevikus andmed.eesti.ee sisse sulanduda (eelnõu, Riigi Teatajas oktoobris kontrollimata).</li>
</ul>
<p><b>Kolm kihti:</b> 1) kureeritud väravad siin lehel, igaüks tõendiga kontrollitud; 2) korjatavad registrid (dataportals, data.europa.eu, MCP register) masinlugemiseks; 3) nädalane diff-radar, mis toob uued väravad ja muutunud võimalused kureeritud kihti.</p>
</details>
<main class="grid" id="grid">
{''.join(cards)}
</main>
<p id="empty" class="hidden">Ühtegi väravat ei leitud selle otsinguga. Proovi lühemat sõna või võta filtrid maha. Kui tead väravat, mida siin pole, on see järgmise nädala uuenduse kandidaat.</p>
{audit_sections}
{ingest_sections}
{access_section}
<footer><p>Versioonid: {versions}</p>
<p>Allikas: <code>data/varavad-register.json</code>, iga värav kontrollitud kuupäevaga, tõend iga kaardi all. Kontrollimata väited on ausalt märgitud. Offline: salvesta leht (Ctrl+S) või lae register.json alla.</p></footer>
<script>
var cards=[].slice.call(document.querySelectorAll('#grid .card'));
function fold(s){{return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}}
function apply(){{
 var q=fold(document.getElementById('q').value.trim()),c=document.getElementById('country').value;
 var m=document.getElementById('f-mcp').checked,a=document.getElementById('f-api').checked;
 var an=document.getElementById('f-anon').checked,of=document.getElementById('f-off').checked,n=0;
 cards.forEach(function(el){{
  var hay=fold(el.dataset.search); var ok=(!q||q.split(/\s+/).every(function(t){{return hay.indexOf(t)>-1}}))&&(!c||el.dataset.country===c)
   &&(!m||el.dataset.mcp==='1')&&(!a||el.dataset.api==='1')
   &&(!an||el.dataset.anon==='1')&&(!of||el.dataset.off==='1');
  el.classList.toggle('hidden',!ok); if(ok)n++;
 }});
 document.getElementById('count').textContent=n+' / '+cards.length;
 document.getElementById('empty').classList.toggle('hidden',n>0);
}}
['q','country','f-mcp','f-api','f-anon','f-off'].forEach(function(id){{
 document.getElementById(id).addEventListener('input',apply);
 document.getElementById(id).addEventListener('change',apply);}});
var big=document.getElementById('big');
big.onclick=function(){{document.body.style.fontSize='';var on=document.body.classList.toggle('big');big.setAttribute('aria-pressed',on)}};
var fs=15.5;
document.getElementById('fontplus').onclick=function(){{fs=Math.min(24,fs+1.5);document.body.style.fontSize=fs+'px'}};
document.getElementById('fontminus').onclick=function(){{fs=Math.max(12,fs-1.5);document.body.style.fontSize=fs+'px'}};
apply();
</script></body></html>'''
assert not re.search(r"[★☆✪✩⛤⛥]", page), "star guard page"
(OUT / "index.html").write_text(page, encoding="utf-8")
print(f"built v{VERSION}: {len(gates)} gates, MCP {len(mcp)}, API {len(api)}, anon {len(anon)}, offline {len(offl)}, {len(page)} bytes")
