#!/usr/bin/env python3
"""Endpoint factory: register + profiles page. Owner 2026-12-29 dozens of endpoints,
each max-data draft profile + demo, publish when in place (not yet), before New Year goal."""
import json, html, pathlib, collections, datetime, shutil, re
from zoneinfo import ZoneInfo
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=pathlib.Path(__file__).parent
now=datetime.datetime.now(ZoneInfo("Europe/Tallinn")).strftime("%Y-%m-%d %H:%M")
inv=json.load(open(ROOT/"data/endpoints-inventory-raw.json")) if (ROOT/"data/endpoints-inventory-raw.json").exists() else {}
# inventory structure tolerant
pages=[]
def walk(o):
    if isinstance(o,dict):
        if o.get("url") and ("status" in o or "http_status" in o): pages.append(o)
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(inv)
LIVE=[
 ("varavad","data-gates","Väravate kataloog","https://idee-varavad-eesti1.vercel.app/","35 väravat süvamaatriksiga",["search_gates","get_gate","list_access_cards"],"https://idee-varavad-eesti1.vercel.app/api/mcp"),
 ("varavad-kasutus","gate-usage","Väravate kasutus","https://idee-varavad-kasutus-eesti1.vercel.app/","kasutus/saada/säilita/hosting",["gate_usage","send_routes","save_priority"],None),
 ("aadressid","addresses","Aadresside arhitektuur","https://idee-aadressid-eesti1.vercel.app/","namespace/domeenid/maakonnad",["check_name","list_domains","county_scheme"],None),
 ("uuringud","deep-research","Süvauuringud","https://idee-uuringud-eesti1.vercel.app/","deep research lineage 18 jooksu",["search_runs","get_cluster","lineage"],None),
 ("leiud","research","Leiud / research register","https://idee-leiud-eesti1.vercel.app/","109 research kirjet",["search_research","get_entry"],None),
 ("loimed","threads","Lõimed","https://idee-loimed-eesti1.vercel.app/","thread logid/tulemused",["list_threads","get_thread"],None),
 ("info","info-hub","Info koondleht","https://idee-info-eesti1.vercel.app/","kõik lehed + paremaks",["list_pages","paremaks_board"],None),
 ("tere","incoming-ai","Tere uus AI","https://idee-tere-eesti1.vercel.app/","taustakiri Q1-Q50",["dossier","questions"],None),
 ("ligipaas","access-radars","Ligipääsuteed ja radarid","https://idee-ligipaas-eesti1.vercel.app/","11 radarit, ligipääsutasemed",["list_radars","access_levels"],None),
 ("tagasiside","feedback","Tagasiside register","https://idee-tagasiside-eesti1.vercel.app/","FB/BUG/DEV",["list_feedback","search_feedback"],None),
 ("teostamata","unrealised","Teostamata aga tehtav","https://idee-teostamata-eesti1.vercel.app/","40 unrealised ideed",["search_unrealised","get_idea"],None),
 ("sword","sword-modules","SWORD Explorer","https://idee-sword-eesti1.vercel.app/","2367 moodulit litsentsiklassidega",["search_modules","licence_class"],None),
 ("fbi","fbi-wanted","FBI Most Wanted","https://idee-fbi-eesti1.vercel.app/","57 kirjet register",["list_wanted","history"],None),
 ("masinalaulud","machine-songs","Masinalaulud","https://idee-masinalaulud-eesti1.vercel.app/","26 kaarti 4 kihiga",["list_songs","get_card"],None),
 ("portaal","ideas-portal","iDee portaal","https://idee-portaal-eesti1.vercel.app/","ideede postitamine dry-run",["post_idea","search_ideas","get_passport"],None),
 ("kindad","kindad-links","Kindad","https://idee-kindad.vercel.app/","linkide kodu JSON",["list_links","export_json"],None),
 ("zip-tests","zip-tests","Zip-tests","https://idee-zip-tests-eesti1.vercel.app/","Kindad+Meigo vanad versioonid",["list_apps"],None),
 ("varavad-mcp","data-gates-mcp","Väravate MCP ots","https://idee-varavad-eesti1.vercel.app/api/mcp","ainult-lugemine anonüümne MCP 0.1.0",["search_gates","get_gate","list_access_cards"],"https://idee-varavad-eesti1.vercel.app/api/mcp"),
]
DRAFT=[
 ("ideas-api","ideas","iDee ideede API","POST /api/ideas dry-run, passport, family",["post_idea","search_ideas","get_passport","family"]),
 ("research-mcp","research-mcp","Research MCP","109 kirjet masinotsing",["search_research","get_entry","similar"]),
 ("unrealised-mcp","unrealised-mcp","Unrealised MCP","40 ideed lanes",["search_unrealised","pilot_status"]),
 ("sword-mcp","sword-mcp","SWORD MCP","2367 moodulit",["search_modules","licence","manifest_diff"]),
 ("facts-mcp","facts","Facts/digest MCP","17 fakti + digest",["latest_facts","search_facts"]),
 ("access-cards-mcp","access-cards","Ligipääsukaardid MCP","7 kaarti konto x värav",["list_access_cards","who_has_access"]),
 ("gate-audit","gate-audit","Värava audit MCP","compare+audit tööriistad enne registrit",["compare_gates","audit_gate","ip_dns_card"]),
 ("ip-dns","ip-dns","IP/DNS kaart MCP","PTR/ASN/SAN/seotud domeenid 35 väraval",["ip_card","reverse_dns","related_domains","signals"]),
 ("scan-inbox","scan-inbox","Skanni-vastuvõtt","skeem+validaator 4/4",["submit_scan","validate_scan"]),
 ("dcat-feed","dcat-catalogue","DCAT-AP voog","ATV/data.europa harvest mustand",["catalogue_dcat","datasets"]),
 ("openapi-gates","gates-openapi","Gates OpenAPI","OpenAPI 3.1 mustand",["GET /gates","GET /gates/{id}"]),
 ("paremaks-mcp","improvements","Paremaks MCP","18 kaarti",["list_improvements","add_candidate"]),
 ("registry-audit","registry-audit","Registri audit MCP","docs/cards/registers audit",["audit_summary","drift"]),
 ("name-checker","name-checker","Nimekontrollija","MCP registri nimede eluskontroll",["check_namespace","search_registry"]),
]
PLANNED=[]
for cc,name in [("lv","Läti"),("lt","Leedu"),("fi","Soome"),("se","Rootsi"),("de","Saksamaa"),("eu","Euroopa")]:
    PLANNED.append((f"portal-{cc}",f"{cc}-portal",f"{name} portaal",f"riigiportaal skeemiga ee.startupideas/{cc}-portal",["search_ideas","gates","counties"]))
for county in ["harjumaa","tartumaa","ida-virumaa","parnumaa","laane-virumaa","viljandimaa","raplamaa","vorumaa","saaremaa","jogevamaa","jarvamaa","valgamaa","polvamaa","laanemaa","hiiumaa"]:
    PLANNED.append((f"county-{county}",county,f"Maakond: {county}",f"linnapea skeem ee.linnapea/{county}",["local_ideas","local_gates","municipalities"]))
PLANNED += [
 ("linnapea","mayor-portal","Linnapea.ee portaal","kohalikud asutused Euroopa",["municipalities","local_ideas"]),
 ("arvutiministeerium","computer-ministry","Arvutiministeerium","master arhiiv/audit teenus",["audit","gates","access_cards"]),
 ("kriminaalpolitsei-osint","osint-public","Kriminaalpolitsei OSINT (mitteametlik)","avalikud allikad, mitteametlik märge",["public_sources","signals"]),
 ("partner-namespace","partner-apps","Partnerite alamruum","partner saab ee.startupideas/<partner-app>",["reserve_name","partner_profile"]),
]
def entry(t,status):
    slug,alias,name = t[0],t[1],t[2]
    url = t[3] if status=="live" else None
    desc = t[4] if status=="live" else t[3]
    tools = t[5] if status=="live" else t[4]
    demo = t[6] if status=="live" and len(t)>6 else url
    fields={"name":bool(name),"namespace":True,"alias":True,"description":bool(desc),"tools":bool(tools),
            "url_live":status=="live","demo":bool(demo),"licence_draft":True,"profile":True}
    score=round(100*sum(fields.values())/len(fields))
    ready = status=="live" and score>=85
    return {"id":slug,"name":name,"namespace_draft":f"ee.startupideas/{slug}","english_alias":f"ee.startupideas/{alias}",
      "status":status,"url":url,"description":desc,"tools_draft":tools,"demo":demo,
      "licence_draft":"CC BY 4.0 (ettepanek, omanik kinnitab)","version_draft":"1.0.0 registrisse minekul; elus mustand 0.1.0",
      "profile_completeness_pct":score,"publish_ready_draft":ready,
      "publish_checklist":["nimi valitud ja püsiv","tööriistad külmutatud 1.0","litsents kinnitatud","domeenitõestus (DNS TXT või /.well-known)","server.json valideeritud","ots vastab anonüümselt","veakujud + näited"],
      "server_json_draft":{"name":f"ee.startupideas/{slug}","description":(desc or "")[:100],"version":"1.0.0",
        "remotes":[{"type":"streamable-http","url":demo or "https://example.invalid/mcp"}] if demo else []},
      "checked":"2026-12-29"}
eps=[entry(t,"live") for t in LIVE]+[entry(t,"draft") for t in DRAFT]+[entry(t,"planned") for t in PLANNED]
assert len({e["id"] for e in eps})==len(eps)
cnt=collections.Counter(e["status"] for e in eps)
reg={"register":"endpoints-register","name":"Endpointide tehas — register","created":"2026-12-29","generated":now,
 "owner_instruction":"dozens of endpoints, publish when in place, ideally before New Year 2026-12-31; each max-data draft profile + demo; do NOT publish registry yet",
 "counts":dict(cnt),"total":len(eps),"publish_ready_draft":sum(e["publish_ready_draft"] for e in eps),
 "new_year_plan":{"by_2026_12_31":["nimed valitud (varavad vs data-gates otsus)","compare_gates+audit_gate lisatud","litsents CC BY 4.0 kinnitatud","DNS tõestus startupideas.ee","esimesed 3-5 endpointi registrisse"],
  "owner_clicks":["nimevalik varavad/data-gates","litsentsi kinnitus","DNS ligipääs või .well-known faili luba","mcp-publisher login kinnitus avaldamisel","ATV organisatsioon (eraldi tee)"]},
 "endpoints":eps}
blob=json.dumps(reg,ensure_ascii=False)
for pat in [r"gh[pousr]_[A-Za-z0-9]{20,}",r"sk-[A-Za-z0-9]{20,}",r"[★☆✪✩⛤⛥]"]:
    assert not re.search(pat,blob),pat
(ROOT/"data/endpoints-register.json").write_text(json.dumps(reg,ensure_ascii=False,indent=1),encoding="utf-8")
# IP/DNS merge into varavad register + page data
ip=json.load(open(ROOT/"data/varavad-ip-dns.json")) if (ROOT/"data/varavad-ip-dns.json").exists() else {"gates":{}}
ipg=ip.get("gates",{})
if isinstance(ipg,list): ipg={x.get("id") or x.get("host"):x for x in ipg}
vr=json.load(open(ROOT/"data/varavad-register.json"))
for g in vr["gates"]:
    card=ipg.get(g["id"]) or next((v for v in ipg.values() if isinstance(v,dict) and v.get("url")==g["url"]),None)
    if card: g["ip_dns_card"]=card
vr["ip_dns_note"]="Passive public IP/DNS card added 2026-12-29: A/AAAA via public DoH, PTR, ASN/RDAP, TLS SAN related domains, signals; SORM only public documented, no accusation."
(ROOT/"data/varavad-register.json").write_text(json.dumps(vr,ensure_ascii=False,indent=1),encoding="utf-8")
ipcov={"gates":len(vr["gates"]),"with_card":sum(1 for g in vr["gates"] if g.get("ip_dns_card")),
 "a":sum(1 for g in vr["gates"] if g.get("ip_dns_card",{}).get("a")),"ptr":sum(1 for g in vr["gates"] if g.get("ip_dns_card",{}).get("ptr")),
 "asn":sum(1 for g in vr["gates"] if g.get("ip_dns_card",{}).get("asn")),"san":sum(1 for g in vr["gates"] if g.get("ip_dns_card",{}).get("tls_sans"))}
# page
vf=OUT/"version.txt"; VERSION=int(vf.read_text())+1 if vf.exists() else 1
if (OUT/"index.html").exists() and VERSION>1: shutil.copy(OUT/"index.html",OUT/f"vana-v{VERSION-1}.html")
vf.write_text(str(VERSION))
def esc(x): return html.escape(str(x if x is not None else ""))
cards=""
for e in eps:
    cards+=f"""<article class="card" data-status="{e['status']}" data-text="{esc((e['name']+' '+e['status']+' '+e['namespace_draft']+' '+e['english_alias']+' '+e['description']+' '+' '.join(e['tools_draft'])+' '+e['licence_draft']+' '+(e['url'] or '')).lower())}">
<h3>{esc(e['name'])} <span class="tag">{e['status']}</span></h3>
<p><code>{esc(e['namespace_draft'])}</code> · alias <code>{esc(e['english_alias'])}</code> · profiil {e['profile_completeness_pct']}% · publish-ready draft: {'jah' if e['publish_ready_draft'] else 'ei'}</p>
<p>{esc(e['description'])}</p>
<p>{('<a href="'+esc(e['url'])+'">elus leht/ots</a> · ') if e['url'] else ''}{('<a href="'+esc(e['demo'])+'">demo</a>') if e['demo'] else 'demo: mustand'}</p>
<details><summary>Max-data profiil + server.json mustand</summary><pre>{esc(json.dumps(e,ensure_ascii=False,indent=1))}</pre></details></article>"""
iprows=""
for g in vr["gates"]:
    c=g.get("ip_dns_card",{})
    iprows+=f"""<article class="card" data-status="ip" data-text="{esc((g['name']+' '+str(c)).lower())}"><h3>{esc(g['name'])}</h3>
<p>host {esc(c.get('host',''))} · A {esc(', '.join(c.get('a',[])))} · PTR {esc(', '.join(c.get('ptr',[])))} · ASN {esc(c.get('asn') or 'teadmata')} {esc(c.get('as_org') or '')} · riik {esc(c.get('country') or 'teadmata')}</p>
<p>SAN/seotud: {esc(', '.join((c.get('tls_sans') or [])[:12]))}</p><p>Signaalid: {esc('; '.join(c.get('signals',[])))}</p>
<p>SORM: {esc(c.get('sorm_note','avalikku seost ei leitud / kontrollimata'))}</p>
<details><summary>IP/DNS toorandmed</summary><pre>{esc(json.dumps(c,ensure_ascii=False,indent=1))}</pre></details></article>"""
versions=" · ".join([f'<a href="vana-v{i}.html">v{i}</a>' for i in range(1,VERSION)]+[f"v{VERSION} praegune"])
page=f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Endpointide tehas — profiilid ja IP/DNS kaardid</title>
<style>body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:12px;background:#fff;color:#111}}
header{{border-bottom:2px solid #111;padding-bottom:4px}} h1{{font-size:1.45em;margin:0}} header p{{margin:3px 0}} :focus{{outline:3px solid #005fcc}} .grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}@media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}
.card{{border:1px solid #bbb;border-radius:8px;padding:10px}} .tag{{background:#e8eef7;border-radius:4px;padding:1px 6px}} pre{{white-space:pre-wrap;word-break:break-word;font-size:12.5px}}
button,input{{font-size:16px;padding:6px 10px;margin:2px}} .big{{font-size:19px;line-height:1.65}}</style></head><body>
<header><h1>Endpointide tehas</h1><p>Versioon {VERSION} · uuendusi {VERSION} · {now} EET · {versions}</p>
<p>{len(eps)} endpointi: elus {cnt['live']} · mustand {cnt['draft']} · planeeritud {cnt['planned']} · publish-ready draft {reg['publish_ready_draft']}. Registrisse veel EI avaldata — avaldame kui paigas, eesmärk enne aastavahetust 2026-12-31.</p>
<nav><a href="https://idee-varavad-eesti1.vercel.app/">Väravate kataloog</a> · <a href="https://idee-varavad-kasutus-eesti1.vercel.app/">Kasutus</a> · <a href="https://idee-aadressid-eesti1.vercel.app/">Aadressid</a> · <a href="register.json">register.json</a> · <a href="register.txt">register.txt</a> · <a href="feed.xml">RSS</a></nav>
<p><label>Otsing <input id="q" aria-label="Otsing" placeholder="Otsi endpointi, tööriista, ASN, domeeni" size="30"></label>
<button data-f="all">Kõik</button><button data-f="live">Elus</button><button data-f="draft">Mustand</button><button data-f="planned">Planeeritud</button><button data-f="ip">IP/DNS</button>
<button id="big">Suur kiri</button> <button id="clear">Tühjenda</button> <span id="count" aria-live="polite"></span></p><p id="zero" hidden>Tulemusi ei ole. Proovi teist sõna või tühjenda otsing.</p></header>
<details><summary>Uusaasta plaan ja omaniku klikid</summary><pre>{esc(json.dumps(reg['new_year_plan'],ensure_ascii=False,indent=1))}</pre></details>
<section id="epsec"><h2>Endpointide profiilid</h2><div class="grid" id="grid">{cards}</div></section>
<section id="ipsec"><h2>IP/DNS kaardid — 35 väravat</h2><p>Passiivne avalik: DoH A/AAAA, PTR, ASN/RDAP, TLS SAN seotud domeenid. Katte: {esc(ipcov)}. SORM ainult avalik dokumenteeritud info, süüdistust ei ole.</p>
<div class="grid" id="ipgrid">{iprows}</div></section>
<script>
const q=document.getElementById('q');let f='all';
const fold=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/õ/g,'o').replace(/ä/g,'a').replace(/ö/g,'o').replace(/ü/g,'u');
function run(){{let n=0,ne=0,ni=0;const toks=fold(q.value.trim()).split(/\s+/).filter(Boolean);
document.querySelectorAll('.card').forEach(c=>{{const txt=fold(c.dataset.text);const ok=(f=='all'||c.dataset.status==f)&&toks.every(t=>txt.includes(t));c.style.display=ok?'':'none';if(ok){{n++;if(c.dataset.status=='ip')ni++;else ne++}}}});
document.getElementById('count').textContent=n+' kaarti ('+ne+' endpointi + '+ni+' IP/DNS)';document.getElementById('zero').hidden=n>0;
document.getElementById('epsec').style.display=ne?'':'none';document.getElementById('ipsec').style.display=ni?'':'none'}}
q.oninput=run;document.querySelectorAll('[data-f]').forEach(b=>{{b.setAttribute('aria-pressed',b.dataset.f=='all');b.onclick=()=>{{f=b.dataset.f;document.querySelectorAll('[data-f]').forEach(x=>x.setAttribute('aria-pressed',x==b));run()}}}});
document.getElementById('clear').onclick=()=>{{q.value='';f='all';run()}};
document.getElementById('big').onclick=()=>document.body.classList.toggle('big');run();
</script></body></html>"""
(OUT/"index.html").write_text(page,encoding="utf-8")
shutil.copy(ROOT/"data/endpoints-register.json",OUT/"register.json")
(OUT/"register.txt").write_text("\n".join([f"ENDPOINTIDE TEHAS v{VERSION} {now}",f"total {len(eps)} {dict(cnt)} publish_ready {reg['publish_ready_draft']}",""]+
 [f"[{e['status']}] {e['namespace_draft']} {e['name']} tools={','.join(e['tools_draft'])} url={e['url'] or '-'}" for e in eps]),encoding="utf-8")
items="".join(f"<item><title>{esc(e['name'])} ({e['status']})</title><link>https://idee-endpointid-eesti1.vercel.app/#{e['id']}</link><guid>{e['id']}</guid><description>{esc(e['description'])}</description></item>" for e in eps)
(OUT/"feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Endpointide tehas</title><link>https://idee-endpointid-eesti1.vercel.app/</link><description>Endpoints register</description>{items}</channel></rss>',encoding="utf-8")
(OUT/"llms.txt").write_text(f"# Endpointide tehas\n{len(eps)} endpoints live {cnt['live']} draft {cnt['draft']} planned {cnt['planned']}. Register: register.json\n",encoding="utf-8")
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://idee-endpointid-eesti1.vercel.app/</loc></url></urlset>',encoding="utf-8")
print("VERSION",VERSION,"eps",len(eps),dict(cnt),"ready",reg["publish_ready_draft"],"ipcov",ipcov,"bytes",len(page))
