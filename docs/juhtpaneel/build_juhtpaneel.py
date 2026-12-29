#!/usr/bin/env python3
import json,pathlib,datetime,html
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=pathlib.Path(__file__).parent
today=datetime.date.today().isoformat()
# live-checked 2026-12-29 probe: slug,name,version,status,purpose,github path
F=[
("info","Info koondleht","v8",200,"Kõik infolehed ja paremaks tahvel","docs/info"),
("uuringud","Süvauuringud","v20",200,"Süvauuringute põlvnemine, sarnased ideed, kood","docs/uuringud"),
("leiud","Leiud","v12",200,"Uuringute leiud kaartidena, raw txt/json/RSS","docs/leiud"),
("loimed","Lõimed","v5",200,"Kõik lõimed: logid, tulemused, lehed","docs/loimed"),
("ligipaas","Ligipääsuteed ja radarid","v12",200,"Ühendused, AI radarid, ligipääsuteed","docs/ligipaas"),
("tere","Tere, uus AI","v11",200,"Taustakiri ja küsimustik sissetulevale AI-le","docs/tere"),
("tagasiside","Tagasiside ja bugid","v7",200,"FB/BUG/DEV ühine register","docs/tagasiside"),
("teostamata","Teostamata, aga tehtav","v8",200,"Teostatavad teostamata ideed täisandmetega","docs/teostamata"),
("varavad","Väravate kataloog","v6",200,"35 andmeväravat, süvamaatriks, ligipääsukaardid, MCP ots","docs/varavad"),
("varavad-kasutus","Väravate kasutus","v6",200,"Kuidas väravaid kasutada, saata, säilitada, avaldada","docs/varavad-kasutus"),
("aadressid","Aadresside arhitektuur","v2",200,"Nimeruumid, domeenid, maakonnad, riigid, nimekontrollija","docs/aadressid"),
("sword","SWORD register","v12",200,"2367 SWORD moodulit litsentsiklassidega","docs/sword"),
("fbi","FBI ülevaade","v7",200,"FBI Most Wanted register ja vaated","docs/fbi"),
("masinalaulud","Prohvetlikud masinalaulud","?",200,"Masinalaulud ja krattoloogia kaardid","docs/masinalaulud"),
("portaal","iDee portaal","v6",200,"Ideede postitamise portaal, konto, nahad","docs/portaal"),
("tester","Endpointide tester","v1",200,"Käivita endpointid ise, aadressiread, andmebaasi loogika","docs/tester"),
("registrid","Registrite register ja päevaleiud","v2",200,"24 maailma registrit, sektorivood RSS, professori kaart","docs/registrid"),
("zip-tests","Zip-tests","-",200,"Vanade projektide live-testid, Kindad ja Meigo sees","docs/zip-tests"),
]
front=[{"name":n,"url":f"https://idee-{s}-eesti1.vercel.app/","version":v,"status":st,"purpose":p,"github":f"eeldatav koht Maailmaparandus/iDee {g}","drive":"Startupideas-mirror (enamikul)","checked":today} for s,n,v,st,p,g in F]
front.append({"name":"Kindad","url":"https://idee-kindad.vercel.app/","version":"v6","status":200,"purpose":"Isiklik lingiportaal, üks fail","github":"Maailmaparandus/iDee docs/kindad","drive":"Startupideas-mirror","checked":today})
ep_path=ROOT/"data/endpoints-register.json"
endpoints=[]
if ep_path.exists():
    d=json.loads(ep_path.read_text()); endpoints=d.get("endpoints",d) if isinstance(d,(dict,list)) else []
    if isinstance(endpoints,dict): endpoints=list(endpoints.values())
ep_note="endpoints-register.json loetud" if endpoints else "registrifailis kirjeid veel 0 (2026-12-29); lehel käsitsi kirjas 1 elus MCP ots, register lisandub järgmises versioonis"
mcp={"name":"Väravate MCP","url":"https://idee-varavad-eesti1.vercel.app/api/mcp","version":"0.1.0","status":200,"tools":["search_gates","get_gate","list_access_cards"],"namespace_draft":"ee.startupideas/varavad","registry":"mitte avaldatud"}
chosen=[
 {"namespace":"ee.startupideas/varavad","status":"draft","note":"soovitus, domeenitõestus startupideas.ee"},
 {"namespace":"ee.startupideas/data-gates","status":"draft","note":"inglise leitavuse alternatiiv"},
 {"namespace":"io.github.maailmaparandus/varavad","status":"draft","note":"GitHubi alternatiiv"},
 {"namespace":"ee.linnapea/portal","status":"draft","note":"linnapea.ee portaal, maakonnad ee.linnapea/harjumaa jne"},
 {"namespace":"ee.arvutiministeerium/varavad","status":"draft","note":"Arvutiministeeriumi väravad"},
]
clicks=["Vali nimeruum: ee.startupideas/varavad või ee.startupideas/data-gates (või mõlemad eri endpointidele)",
"Anna DNS ligipääs startupideas.ee tõestuseks avaldamise hetkel (TXT kirje või .well-known fail)",
"Kinnita litsents CC BY 4.0 registritele ja kataloogile",
"C02 go-live: GitHub App repo valik Jumalale/iDeas + Maailmaparandus/iDee, poster App võti Vercel env, Zulip env, sildid, DSA kontakt",
"Test .asice fail C08 jaoks","Linux X: mount read-only (skript C:\\UUELE-AILE valmis, install tehtud)",
"Tikkun paaritumine + 14 triali kinnitus","Värske piiratud FTP ligipääs","Meigo eksport/import retest","4 piloottestija värbamine"]
reg={"generated":today,"frontends":front,"mcp":mcp,"endpoints":endpoints,"endpoints_note":ep_note,"chosen_namespaces":chosen,"owner_clicks":clicks}
(OUT/"register.json").write_text(json.dumps(reg,ensure_ascii=False,indent=1))
(ROOT/"data/juhtpaneel-register.json").write_text(json.dumps(reg,ensure_ascii=False,indent=1))
def cards(items,fn): return "".join(fn(x) for x in items)
fc=cards(front,lambda x:f'<article class="card"><h3><a href="{x["url"]}">{html.escape(x["name"])}</a> <span class="v">{x["version"]}</span></h3><p>{html.escape(x["purpose"])}</p><p class="m">{x["url"]}<br>Olek {x["status"]} kontrollitud {x["checked"]} · GitHub {html.escape(x["github"])} · Drive {html.escape(x["drive"])}</p></article>')
cc=cards(chosen,lambda x:f'<tr><td><code>{x["namespace"]}</code></td><td>{x["status"]}</td><td>{html.escape(x["note"])}</td></tr>')
cl="".join(f"<li>{html.escape(c)}</li>" for c in clicks)
ep_html=f"<p>{html.escape(ep_note)}. Kirjeid registrifailis: {len(endpoints)}.</p>" + (cards(endpoints[:60],lambda x:f'<article class="card"><h3>{html.escape(str(x.get("name",x.get("id","?"))))}</h3><p class="m">{html.escape(json.dumps(x,ensure_ascii=False)[:400])}</p></article>') if endpoints else "")
page=f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Juhtpaneel — frontendid, endpointid, nimeruumid</title>
<style>body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:12px;max-width:none}}h1{{font-size:22px;margin:0}}h2{{font-size:18px;margin:18px 0 6px}}header{{border-bottom:2px solid #333;padding-bottom:6px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}@media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}.card{{border:1px solid #bbb;border-radius:8px;padding:10px}}.card h3{{margin:0 0 4px;font-size:16px}}.v{{background:#eef;border-radius:4px;padding:1px 6px}}.m{{color:#333;font-size:14.5px;overflow-wrap:anywhere}}p,li{{max-width:65ch}}body.big .m{{font-size:17px}}body.big input,body.big button{{font-size:19px}}.tw{{overflow-x:auto}}input,button{{font-size:16px;padding:8px}}input{{width:min(420px,90%)}}table{{border-collapse:collapse}}td,th{{border:1px solid #bbb;padding:6px;text-align:left}}body.big{{font-size:19px;line-height:1.65}}nav a{{margin-right:12px}}</style></head><body>
<header><h1>Juhtpaneel</h1><p>Versioon 5 · uuendusi 4 · {today} · versioonid: v1 vana-v1.html, v2 vana-v2.html, v3 vana-v3.html, v4 vana-v4.html, v5 (see) · <a href="register.json">register.json</a> <button onclick="document.body.classList.toggle('big')">Suur kiri</button></p>
<nav><a href="https://idee-tester-eesti1.vercel.app/"><b>Endpointide tester — proovi ise</b></a><a href="https://idee-info-eesti1.vercel.app/">Info</a><a href="https://idee-varavad-eesti1.vercel.app/">Väravad</a><a href="https://idee-varavad-kasutus-eesti1.vercel.app/">Kasutus</a><a href="https://idee-aadressid-eesti1.vercel.app/">Aadressid</a><a href="https://idee-loimed-eesti1.vercel.app/">Lõimed</a></nav>
</header><p>Kõik frontendid, endpointid, nimeruumi valija ja omaniku klikid. <label>Otsing <input id="q" placeholder="otsi frontendi" oninput="filt()"></label> <span id="cnt"></span></p>
<h2>Nimeruumi valija — millise aadressi endale valid</h2>
<p>Kirjuta nimi, näiteks <code>varavad</code> või <code>linnapea</code>. Kontrollin elusalt ametlikku MCP registrit mõlema kuju jaoks: <code>ee.startupideas/&lt;nimi&gt;</code> (domeen startupideas.ee tagurpidi, tõestad domeeni kontrolli) ja <code>io.github.maailmaparandus/&lt;nimi&gt;</code> (GitHubi konto). Parem pool valid ise registri reeglite piires, nimi on pärast avaldamist püsiv.</p>
<p><input id="ns" placeholder="nimi, nt varavad"> <button onclick="checkNs()">Kontrolli registrist</button></p><p id="nsres" aria-live="polite"></p>
<p>Skeemi näited: domeen <code>ee.linnapea/portal</code>, maakond <code>ee.linnapea/harjumaa</code> või <code>harjumaa.linnapea.ee</code>, riik <code>ee.startupideas/fi-portal</code> või oma domeeniga <code>fi.&lt;domeen&gt;/portal</code>, partner <code>ee.startupideas/partner-rakendus</code> reeglitega.</p>
<table><tr><th>Valitud nimeruum</th><th>Olek</th><th>Märge</th></tr>{cc}</table>
<h2>Päris näited MCP registrist (otsitud {today})</h2>
<p>Elus päringud ametlikku registrisse registry.modelcontextprotocol.io/v0/servers. Otsing „estonia“ andis 12 kirjet. Näited on registri read, omaniku liik on nimekujust järeldatud, mitte kontrollitud.</p>
<table><tr><th>Nimi registris</th><th>Kes / muster</th><th>Õppetund meile</th></tr>
<tr><td><code>ee.palgakalkulaator/estonian-payroll</code></td><td>Eesti domeen tagurpidi + inglise kirjeldav rakendus</td><td>Täpselt meie kuju: <code>ee.startupideas/varavad</code> või inglise pool <code>data-gates</code></td></tr>
<tr><td><code>eu.ansvar/estonian-law-mcp</code></td><td>EU domeen, Eesti teema inglise nimega</td><td>Riik võib olla rakenduse nimes, nimeruum jääb omaniku domeeniks</td></tr>
<tr><td><code>io.github.pipeworx-io/estonia-business-register</code></td><td>Firma GitHubi organisatsioon + kirjeldav nimi</td><td>GitHubi tee on kiire, aga nimi sõltub GitHubi kontost</td></tr>
<tr><td><code>io.github.theluckystrike/estonia-stat-macro-pxweb-mcp</code></td><td>Isik GitHubis, Statistikaameti PxWeb teema</td><td>Eesti andmed on registris juba esindatud, meie kataloog täidab tühja koha</td></tr>
<tr><td><code>io.github.microsoft/EnterpriseMCP</code>, <code>io.github.microsoft/awesome-copilot</code></td><td>Suurfirma GitHubi organisatsioon</td><td>Ka Microsoft kasutab GitHubi nimeruumi, mitte domeeni</td></tr>
<tr><td><code>io.github.GoogleCloudPlatform/gemini-cloud-assist-mcp</code></td><td>Google Cloud GitHubi organisatsioon, tootenimi</td><td>Toote nimi paremal pool, omanik vasakul</td></tr>
<tr><td><code>io.github.github/github-mcp-server</code></td><td>GitHub ise</td><td>Lihtne kirjeldav nimi võidab</td></tr>
<tr><td><code>io.github.modelcontextprotocol/server-fetch</code>, <code>server-filesystem</code>, <code>server-memory</code></td><td>MCP projekti enda serverid, eesliide server-</td><td>Ühtne eesliide teeb perekonna nähtavaks, meil näiteks varavad-, idee-, linnapea-</td></tr>
<tr><td><code>coffee.bag/catalog</code>, <code>ai.1325/mcp</code></td><td>Uued domeenilõpud tagurpidi</td><td>Iga domeen annab nimeruumi, ka .coffee ja .ai</td></tr>
</table>
<p>Riigiasutuse selget näidet otsing „gov“ esilehel ei andnud, tulemused olid firmad ja isikud. See on aus leid: asutused on registris veel haruldased, varajane koht on vaba.</p>
<h2>Nimetamismustrite menüü</h2>
<table><tr><th>Muster</th><th>Näide</th><th>Pluss</th><th>Miinus</th></tr>
<tr><td>Brändisõna</td><td><code>ee.startupideas/varavad</code></td><td>Oma sõna, meeldejääv, keegi ei võta ära</td><td>Inglise otsing ei leia</td></tr>
<tr><td>Inglise kirjeldav</td><td><code>ee.startupideas/data-gates</code></td><td>Teised AI-d leiavad otsinguga</td><td>Üldine, bränd nõrgem</td></tr>
<tr><td>Riik-maakond-rakendus</td><td><code>ee.linnapea/harjumaa</code></td><td>Skeem skaleerub 15 maakonda ja riikidesse</td><td>Pikk nimi</td></tr>
<tr><td>Partneri alamruum</td><td><code>ee.startupideas/partner-rakendus</code></td><td>Partner saab hea aadressi meie ruumis, reeglitega</td><td>Vastutus ja korra hoidmine meil</td></tr>
<tr><td>Perekonna eesliide</td><td><code>ee.startupideas/varavad-audit</code></td><td>Kümned endpointid nähtava perekonnana</td><td>Nimed pikenevad</td></tr>
</table>
<h2>Endpointid</h2>
<article class="card"><h3>Väravate MCP ots elus</h3><p><code>{mcp["url"]}</code> versioon {mcp["version"]}, ainult lugemine, anonüümne. Tööriistad: {", ".join(mcp["tools"])}. Nimeruumi mustand <code>{mcp["namespace_draft"]}</code>, registrisse mitte avaldatud.</p></article>
{ep_html}
<h2>Frontendid ({len(front)} aadressi vastas 200-ga {today}; versioon 2 kaardil kinnitamata)</h2><div class="grid" id="grid">{fc}</div>
<h2>Omaniku klikid ühe nimekirjana</h2><ol>{cl}</ol>
<script>
function fold(t){{return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}}function filt(){{const q=fold(document.getElementById('q').value.trim());let n=0;document.querySelectorAll('#grid .card').forEach(c=>{{const ok=fold(c.textContent).includes(q);c.style.display=ok?'':'none';if(ok)n++;}});document.getElementById('cnt').textContent=q?(n?n+' tulemust':'tulemusi pole, proovi teist sõna'):'';}}
async function one(name){{let cursor='',found=[];for(let i=0;i<5;i++){{const r=await fetch('https://registry.modelcontextprotocol.io/v0/servers?search='+encodeURIComponent(name)+'&limit=100'+(cursor?'&cursor='+encodeURIComponent(cursor):''));if(!r.ok)throw new Error(r.status);const j=await r.json();const names=(j.servers||[]).map(s=>(s.server&&s.server.name)||s.name).filter(Boolean);found=found.concat(names.filter(n=>n===name));cursor=(j.metadata||{{}}).nextCursor||'';if(!cursor)break;}}return found;}}
async function checkNs(){{const raw=document.getElementById('ns').value.trim().toLowerCase();const v=raw.replace(/[^a-z0-9-]/g,'-').replace(/-+/g,'-').replace(/^-|-$/g,'');const out=document.getElementById('nsres');if(v.length<2){{out.textContent='Nimi peab olema vähemalt 2 märki: tähed, numbrid, sidekriips.';return;}}if(v!==raw)out.textContent='Kontrollin puhastatud nime: '+v+' ...';out.textContent='Küsin registrit...';try{{const a='ee.startupideas/'+v,b='io.github.maailmaparandus/'+v;const [ra,rb]=await Promise.allSettled([one(a),one(b)]);const fmt=(r,n)=>r.status==='fulfilled'?(r.value.length?'registris olemas':'kirjet ei leitud'):('kontroll ebaõnnestus, ava <a href="https://registry.modelcontextprotocol.io/v0/servers?search='+encodeURIComponent(n)+'">registri API</a>');out.innerHTML='<code>'+a+'</code>: '+fmt(ra,a)+'<br><code>'+b+'</code>: '+fmt(rb,b)+'<br>Kontrollitud '+new Date().toISOString().slice(0,10)+'. Kirje puudumine ei garanteeri, et nimi on vaba; avaldamine reserveerib nime.';}}catch(e){{out.innerHTML='Päring ei õnnestunud. Ava otse <a href="https://registry.modelcontextprotocol.io/v0/servers?search='+encodeURIComponent(v)+'">registri API</a>';}}}}
document.getElementById('ns').addEventListener('keydown',e=>{{if(e.key==='Enter')checkNs();}});
</script></body></html>"""
assert "★" not in page
(OUT/"index.html").write_text(page)
print("frontends",len(front),"endpoints",len(endpoints),"bytes",len(page))
