#!/usr/bin/env python3
"""Endpointide tester: live RUN playground + address rows + data-base logic.
Data embedded from varavad-register.json (35 gates) + registrid-register.json (24)."""
import json, pathlib, datetime, html, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).parent
today = datetime.date.today().isoformat()
VERSION = 3
gates = json.loads((ROOT/"data/varavad-register.json").read_text())["gates"]
regs = json.loads((ROOT/"data/registrid-register.json").read_text())["registries"]
gate_rows = [{"id":g["id"],"name":g["name"],"country":g["country"],"url":g["url"],
              "api":g.get("api_url") or "","machine":g.get("machine") or "",
              "anon":g.get("anonymous_read"),"licence":g.get("licence") or ""} for g in gates]
reg_rows = [{"name":r["name"],"sector":r["sector"],"url":r["url"],"mode":r["mode"],
             "api":r["api"],"rss":r["rss"],"anon":r["anonymous"]} for r in regs]
(OUT/"register.json").write_text(json.dumps(
    {"generated":today,"version":VERSION,"gates":gate_rows,"registries":reg_rows},
    ensure_ascii=False,indent=1))
DATA = json.dumps({"gates":gate_rows,"regs":reg_rows},ensure_ascii=False)

page = r"""<!doctype html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Endpointide tester — proovi ise, vali ise</title>
<style>
body{font-family:system-ui,sans-serif;font-size:16px;line-height:1.55;letter-spacing:.01em;margin:0;padding:14px}
h1{font-size:24px;margin:0}h2{font-size:20px;margin:26px 0 8px;border-top:3px solid #333;padding-top:14px}
header{border-bottom:2px solid #333;padding-bottom:8px}nav a{margin-right:14px;font-size:17px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:850px){.grid{grid-template-columns:1fr}}
.card{border:2px solid #999;border-radius:10px;padding:12px}.card h3{margin:0 0 6px;font-size:17px}
button{font-size:18px;padding:12px 20px;border-radius:10px;border:2px solid #333;background:#eef;cursor:pointer;margin:4px 4px 4px 0}
button.run{background:#14532d;color:#fff;font-size:22px;padding:16px 34px}
button.sel{background:#333;color:#fff}
input,textarea,select{font-size:16px;padding:10px;width:100%;box-sizing:border-box}
textarea{font-family:ui-monospace,monospace;min-height:110px}
pre{background:#111;color:#eee;padding:12px;border-radius:8px;overflow:auto;max-height:480px;font-size:13.5px;line-height:1.45;white-space:pre-wrap;overflow-wrap:anywhere}
.m{color:#333;font-size:15px;overflow-wrap:anywhere}p,li{max-width:68ch}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:6px;text-align:left;vertical-align:top}
.stat{font-size:19px;font-weight:700}.ok{color:#14532d}.bad{color:#991b1b}
body.big{font-size:20px;line-height:1.7}body.big pre{font-size:16px}
</style></head><body>
<header><h1>Endpointide tester — proovi ise, vali ise</h1>
<p>Versioon __V__ · uuendusi 2 · __TODAY__ · versioonid: v1 <a href="vana-v1.html">vana-v1.html</a>, v2 <a href="vana-v2.html">vana-v2.html</a>, v__V__ (see leht)
<button onclick="document.body.classList.toggle('big')">Suur tekst</button></p>
<nav><a href="https://idee-juhtpaneel-eesti1.vercel.app/">Juhtpaneel</a>
<a href="https://idee-varavad-eesti1.vercel.app/">Väravad</a>
<a href="https://idee-endpointid-eesti1.vercel.app/">Endpointid</a>
<a href="https://idee-aadressid-eesti1.vercel.app/">Aadressid</a>
<a href="https://idee-registrid-eesti1.vercel.app/">Registrid</a></nav>
<p><b>Siin saad iga endpointi (aadressi, kust andmeid küsida) ise käivitada.</b> Vali suur nupp, muuda parameetreid kui tahad,
vajuta <b>KÄIVITA</b> ja näed kohe: mida saadeti, mida tagasi tuli, kui kiiresti ja kui palju.
Allpool on kopeeritav kood, et ehitada sama asja peale oma frontend.</p></header>

<h2>1. Vali endpoint ja käivita</h2>
<div id="presets">__PRESETS__</div>
<div class="card">
<h3 id="ptitle">Vali ülal nupp</h3>
<p id="pdesc" class="m"></p>
<label><b>Aadress (URL)</b><input id="url"></label>
<label><b>Meetod</b><select id="method"><option>GET</option><option>POST</option></select></label>
<label><b>Saadetav sisu (JSON, POST korral)</b><textarea id="body"></textarea></label>
<button class="run" onclick="run()">▶ KÄIVITA</button>
<span id="stat" class="stat"></span>
<h3>Saadetud päring</h3><pre id="req">—</pre>
<h3>Tagasi tulnud vastus</h3><pre id="resp">Vajuta KÄIVITA nuppu.</pre>
<h3>Mida väljad tähendavad</h3><div id="fields"></div>
<h3>Kopeeri oma frontendi jaoks</h3>
<p class="m">Sama kutse kolmes keeles. Kleebi oma lehele ja muuda disain oma maitse järgi —
andmed tulevad samast kohast.</p>
<b>curl (terminal)</b><pre id="snCurl"></pre>
<b>JavaScript (veebileht)</b><pre id="snJs"></pre>
<b>Python</b><pre id="snPy"></pre>
</div>

<h2>2. Andmebaasi loogika — andmed ei sõltu disainist</h2>
<div class="grid">
<div class="card"><h3>Baas on JSON register</h3>
<p>Iga asi — värav, register, idee, endpoint — on üks kirje JSON failis:
<code>id</code>, nimi, aadress, väljad, <code>version</code>, kontrollkuupäev, allikas.
Leht on ainult üks vaade selle peale. Näited elus:
<a href="https://idee-varavad-eesti1.vercel.app/register.json">väravate register.json</a>,
<a href="https://idee-fbi-eesti1.vercel.app/register.json">FBI register.json</a>,
<a href="register.json">selle lehe register.json</a>.</p></div>
<div class="card"><h3>Üks andmestik, mitu nahka</h3>
<p>Sama JSON peale saab teha suvalise disaini: tihe tabel, kaardid, kaart, otsing,
mobiilivaade. Disain vahetub, andmed ja ID-d jäävad. Inimene või teine AI võtab
JSON-i, loeb väljade tähendused siit lehelt ja ehitab oma frontendi — vibe-koodimise
algus on ülal kopeeritav kood.</p></div>
<div class="card"><h3>Versioonid liiguvad andmetega kaasa</h3>
<p>Kirjel on versioon ja kuupäev, lehel on versiooninumber ja vanad versioonid
<code>vana-vN.html</code> lingitud. Uus disain kannab üle: andmed + versioon + vanade
versioonide lingid + allika ja litsentsi märge. Nii ei kao ajalugu disaini vahetades.</p></div>
<div class="card"><h3>Eksport ja import</h3>
<p>Register on tavaline fail: lae alla, pane GitHubi, Drive'i või oma serverisse,
loe sisse ükskõik millises keeles. RSS voog annab uued kirjed tellijale.
MCP tööriist annab sama andmestiku teisele AI-le küsimise peale.</p></div>
</div>

<h2>3. Aadressiread — mis on registris avaldatud ja mis on vaba</h2>
<p>Ametlik MCP register on avalik nimekiri aadressil
<code>registry.modelcontextprotocol.io</code>. Iga rida on ühe serveri nimi kujul
<code>omanik/rakendus</code>, näiteks <code>ee.palgakalkulaator/estonian-payroll</code>.
Vasak pool tuleb domeenist tagurpidi või GitHubi kontost, parem pool valib avaldaja ise.
Nimi on pärast avaldamist püsiv. Allpool saad ridu elusalt vaadata ja nime vabadust kontrollida.</p>
<div>
<button onclick="rows('ee.')">ee. (Eesti domeenid)</button>
<button onclick="rows('io.github.')">io.github. (GitHub)</button>
<button onclick="rows('com.')">com. (firmad)</button>
<button onclick="rows('eu.')">eu. (Euroopa)</button>
<button onclick="rows('estonia')">estonia (teema)</button>
</div>
<label><b>Või kirjuta oma otsing / kontrollitav nimi</b>
<input id="q" placeholder="näiteks varavad või ee.startupideas/varavad"></label>
<button onclick="rows(document.getElementById('q').value)">Otsi ridu</button>
<button onclick="checkName()">Kontrolli nime vabadust</button>
<p id="rowstat" class="stat"></p>
<div class="tw"><table id="rowtab"><thead><tr><th>Nimi (rida registris)</th><th>Kirjeldus</th><th>Versioon</th><th>Kaugots / sait</th></tr></thead><tbody></tbody></table></div>

<h2>4. Riikide registrid ja väravad — elus lingid</h2>
<p>35 väravat riikide kaupa ja 24 maailma registrit. Kliki aadressi ja näed päris kohta;
API aadress on masinatele.</p>
<label><b>Otsing</b><input id="fq" placeholder="otsi riiki, nime, MCP, API..." oninput="filt()"></label>
<span id="fcnt"></span>
<div class="tw"><table id="ftab"><thead><tr><th>Nimi</th><th>Riik/sektor</th><th>Aadress</th><th>API / mood</th><th>Anonüümne</th></tr></thead><tbody>__ROWS__</tbody></table></div>


<h2>5. GitHubi nimed — isikukonto või organisatsioon</h2>
<p>MCP registri GitHubi nimeruum tuleb konto nimest: isikukonto <b>Jumalale</b> annab
<code>io.github.jumalale/rakendus</code>, organisatsioon <b>Maailmaparandus</b> annab
<code>io.github.maailmaparandus/rakendus</code>. Mõlemad on meie omad ja mõlemat saab kasutada
eri endpointidele. Domeeninimi <code>ee.startupideas/rakendus</code> on neist sõltumatu ja püsivam.</p>
<div class="grid">
<div class="card"><h3>Isikukonto Jumalale</h3><p>Lihtne tee: <code>mcp-publisher login github</code>
annab isikliku nimeruumi. Sobib katseteks ja isiklikele tööriistadele. Nimi sõltub ühest inimesest
ja konto nimest.</p></div>
<div class="card"><h3>Organisatsioon Maailmaparandus</h3><p>Brändi tee: organisatsiooni nimeruum
nõuab, et avaldaja on organisatsiooni <b>Owner</b> ja avaldamine käib GitHub Actions OIDC või
piiratud PAT teed, mitte tavalise sisselogimisega. Sobib avalikele toodetele, mitu inimest ja AI-d
saavad sama nime all töötada.</p></div>
<div class="card"><h3>Uued organisatsioonid reserveerivad nimed</h3><p>Iga uus GitHubi organisatsioon
võtab oma nime igaveseks ära teiste eest ja annab uue nimeruumi, näiteks
<code>io.github.arvutiministeerium/varavad</code>. Hea brändinimi tasub varakult kinni panna,
enne kui keegi teine selle võtab. Kontosid siin ei looda, see on omaniku klikk.</p></div>
<div class="card"><h3>Ümbernimetamine lõhub</h3><p>Konto või organisatsiooni ümbernimetamine muudab
nimeruumi ja lingid; vana registrinimi ei liigu kaasa. Vali stabiilne brändinimi kohe alguses ja
ära nimeta ümber. Sama kehtib domeeni kohta: domeen on kõige püsivam alus.</p></div>
</div>
<h3>Nimede saadavus, kontrollitud GitHubi avalikust API-st __TODAY__</h3>
<div class="tw"><table><thead><tr><th>Nimi</th><th>Olek</th><th>Mida tähendab</th></tr></thead><tbody>
<tr><td><code>Jumalale</code></td><td>olemas, isikukonto (meie)</td><td><code>io.github.jumalale/*</code> kasutatav</td></tr>
<tr><td><code>Maailmaparandus</code></td><td>olemas, organisatsioon (meie)</td><td><code>io.github.maailmaparandus/*</code> Owner + OIDC/PAT teega</td></tr>
<tr><td><code>startupideas</code></td><td>võetud (teine isikukonto)</td><td>GitHubi teed ei saa, domeenitee ee.startupideas jääb</td></tr>
<tr><td><code>idee</code></td><td>võetud (teine isikukonto)</td><td>kasuta idee-ee varianti</td></tr>
<tr><td><code>arvutiministeerium</code></td><td>kirjet ei leitud (404)</td><td>tõenäoliselt vaba organisatsiooniks</td></tr>
<tr><td><code>linnapea</code></td><td>kirjet ei leitud (404)</td><td>tõenäoliselt vaba</td></tr>
<tr><td><code>kriminaalpolitsei</code></td><td>kirjet ei leitud (404)</td><td>tõenäoliselt vaba, mitteametliku märgega</td></tr>
<tr><td><code>sihtasutus</code></td><td>kirjet ei leitud (404)</td><td>tõenäoliselt vaba</td></tr>
<tr><td><code>startupideas-ee</code>, <code>idee-ee</code>, <code>arvutiministeerium-ee</code>, <code>linnapea-ee</code>, <code>patt-ee</code>, <code>jumalale-ee</code></td><td>kirjet ei leitud (404)</td><td>-ee variandid tõenäoliselt vabad</td></tr>
</tbody></table></div>
<p class="m">404 ei garanteeri vabadust (nimi võib olla reserveeritud või blokeeritud);
lõplik tõde selgub loomise hetkel. Kontrollitud __TODAY__, kontosid ei loodud.</p>
<p class="m">Tester kasutab oma lubatud aadresside vahendajat (proxy, <code>/api/test</code>), sest mõni
värav blokeerib brauseri otsepäringu. Proxy edastab ainult GET/POST päringu ilma
saladusteta. curl näide töötab ka ilma proxy'ta.</p>
<script>
const DATA=__DATA__;
const MCP="https://idee-varavad-eesti1.vercel.app/api/mcp";
const call=(tool,args)=>({jsonrpc:"2.0",id:1,method:"tools/call",params:{name:tool,arguments:args}});
const PRESETS=[
{id:"search",t:"Väravad: otsi väravaid (search_gates)",url:MCP,method:"POST",
 body:call("search_gates",{machine:"MCP",limit:10}),
 d:"Meie oma MCP tööriist. Parameetrid: query vabatekst, country riigikood (EE, FI, EU), machine mood (MCP, API, SPARQL, RSS), anonymous_read true/false, limit arv.",
 f:"total = mitu leiti. gates[] igaühel id, name, country, url, machine moodid, licence, checked kuupäev."},
{id:"get",t:"Väravad: ühe värava täisinfo (get_gate)",url:MCP,method:"POST",
 body:call("get_gate",{id:"ee-andmed-eesti"}),
 d:"Ühe värava süvamaatriks id järgi. id saad eelmisest otsingust, näiteks ee-andmed-eesti.",
 f:"operator operaator, allows mida lubab, modes moodid, counts mahud, history ajalugu, fingerprint sõrmejälg, ip_dns_card IP/DNS kaart, evidence tõend."},
{id:"cards",t:"Väravad: ligipääsukaardid (list_access_cards)",url:MCP,method:"POST",
 body:call("list_access_cards",{}),
 d:"Kes millisele väravale ligi saab. Parameetrid: account konto nimi, gate_id värava id. Võtmete väärtusi ei ole, ainult kohtade nimed.",
 f:"cards[] konto, värav, tase L0-L3, ulatus, olek, kus volitus elab (nimi), viimane kontroll."},
{id:"tools",t:"Väravad: tööriistade nimekiri (tools/list)",url:MCP,method:"POST",
 body:{jsonrpc:"2.0",id:1,method:"tools/list"},
 d:"Mida see MCP server oskab. Nii küsib iga AI esimesena.",
 f:"tools[] nimi, kirjeldus, inputSchema parameetrite kujuga."},
{id:"gatesjson",t:"Väravate register.json (kogu andmestik)",url:"https://idee-varavad-eesti1.vercel.app/register.json",method:"GET",body:null,
 d:"Kogu 35 värava andmestik ühe failina. See on baas, mille peale iga disain ehitatakse.",
 f:"gates[] kõik väljad koos süvamaatriksi ja IP/DNS kaardiga. version ja kuupäevad faili alguses."},
{id:"fbi",t:"FBI register.json",url:"https://idee-fbi-eesti1.vercel.app/register.json",method:"GET",body:null,
 d:"Kriminaalregistri andmestik: ametliku avaliku FBI nimekirja kirjed ET/EN väljadega.",
 f:"Kirjed stabiilse id, kategooria, staatuse, allika lingi ja kontrollkuupäevaga."},
{id:"feed",t:"Päevaleidude RSS voog",url:"https://idee-registrid-eesti1.vercel.app/feed.xml",method:"GET",body:null,
 d:"Uued leiud RSS kujul. Tellija paneb aadressi RSS lugejasse ja saab uued kirjed kohe.",
 f:"item: title pealkiri, link, guid id, pubDate kuupäev, description kokkuvõte, category sektor."},
{id:"atv",t:"Andmete teabevärav MCP: tööriistad",url:"https://andmed.eesti.ee/api/mcp",method:"POST",
 body:{jsonrpc:"2.0",id:1,method:"tools/list"},
 d:"Riigi värav. Anonüümne MCP, kontot ei vaja. Brauseri otsepäring on blokeeritud, tester läheb proxy kaudu; curl töötab otse.",
 f:"tools[] riigi otsingutööriistad andmestike, teenuste ja kasutajalugude jaoks."},
{id:"atvsearch",t:"Andmete teabevärav: otsi andmestikke (transport)",url:"https://andmed.eesti.ee/api/mcp",method:"POST",
 body:call("find_datasets_semantic",{intent:"transport",lang:"et"}),
 d:"Semantiline otsing eesti keeles, lemma ja tähendus. intent muuda oma sõnaks, näiteks tervis või haridus.",
 f:"score 0-1 sobivus, relevanceReasons miks leiti (pealkiri, märksõna, kategooria, tähendus)."},
{id:"registry",t:"MCP register: otsi ridu (estonia)",url:"https://registry.modelcontextprotocol.io/v0/servers?search=estonia&limit=10",method:"GET",body:null,
 d:"Ametliku MCP registri avalik API. Nii näed, mis nimed on juba avaldatud.",
 f:"servers[] server.name nimi, description, version, remotes kaugotsa aadress, _meta avaldamise kuupäevad."},
];
let cur=PRESETS[0];
const P=document.getElementById('presets');
PRESETS.forEach(p=>{let b=document.getElementById('b-'+p.id);if(!b){b=document.createElement('button');b.textContent=p.t;b.id='b-'+p.id;P.appendChild(b);}b.onclick=()=>pick(p);});
function pick(p){cur=p;document.querySelectorAll('#presets button').forEach(x=>x.classList.remove('sel'));
 document.getElementById('b-'+p.id).classList.add('sel');
 document.getElementById('ptitle').textContent=p.t;
 document.getElementById('pdesc').textContent=p.d;
 document.getElementById('url').value=p.url;
 document.getElementById('method').value=p.method;
 document.getElementById('body').value=p.body?JSON.stringify(p.body,null,1):"";
 document.getElementById('fields').innerHTML='<p>'+p.f+'</p>';snips();}
function curReq(){let body=null;const t=document.getElementById('body').value.trim();
 if(t){try{body=JSON.parse(t)}catch(e){body=t}}
 return {url:document.getElementById('url').value.trim(),
         method:document.getElementById('method').value,body};}
function snips(){const r=curReq();const b=r.body?JSON.stringify(r.body):null;
 document.getElementById('snCurl').textContent=
  "curl -X "+r.method+" '"+r.url+"'"+(b?" \\\n  -H 'Content-Type: application/json' \\\n  -d '"+b.replace(/'/g,"'\\''")+"'":"");
 document.getElementById('snJs').textContent=
  "const r = await fetch('"+r.url+"', {method:'"+r.method+"'"+
  (b?", headers:{'Content-Type':'application/json'}, body: JSON.stringify("+b+")":"")+
  "});\nconst data = await r.json();\nconsole.log(data);";
 document.getElementById('snPy').textContent=
  "import requests\nr = requests."+r.method.toLowerCase()+"('"+r.url+"'"+
  (b?", json="+b.replace(/true/g,"True").replace(/false/g,"False"):"")+")\nprint(r.status_code)\nprint(r.json())";}
['url','method','body'].forEach(id=>document.getElementById(id).addEventListener('input',snips));
async function proxy(url,method,body){
 const r=await fetch('/api/test',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({url,method,body})});return r.json();}
function pretty(t){try{return JSON.stringify(JSON.parse(t),null,1)}catch(e){return t}}
async function run(){const r=curReq();const st=document.getElementById('stat');
 document.getElementById('req').textContent=r.method+" "+r.url+"\n"+(r.body?JSON.stringify(r.body,null,1):"(sisu puudub)");
 st.textContent="Küsin...";st.className="stat";
 try{const d=await proxy(r.url,r.method,r.body);
  st.textContent="Olek "+d.status+" · "+d.ms+" ms · "+d.size+" baiti"+(d.error?" · viga: "+d.error:"");
  st.className="stat "+(d.status>=200&&d.status<400?"ok":"bad");
  document.getElementById('resp').textContent=d.body?pretty(d.body):(d.error||"(tühi vastus)");
 }catch(e){st.textContent="Päring ei õnnestunud: "+e;st.className="stat bad";}}
async function rows(q){q=(q||"").trim();if(!q)return;
 const st=document.getElementById('rowstat');st.textContent="Küsin registrit: "+q+" ...";
 const url="https://registry.modelcontextprotocol.io/v0/servers?search="+encodeURIComponent(q)+"&limit=30";
 try{const d=await proxy(url,"GET",null);const j=JSON.parse(d.body);
  const list=(j.servers||[]).map(x=>x.server||x);
  st.textContent="Leitud ridu näidatakse "+list.length+" (otsing: "+q+", olek "+d.status+", "+d.ms+" ms)";
  document.querySelector('#rowtab tbody').innerHTML=list.map(s=>{
   const rem=(s.remotes&&s.remotes[0]&&s.remotes[0].url)||s.websiteUrl||"";
   return "<tr><td><code>"+esc(s.name)+"</code></td><td>"+esc(s.description||"")+"</td><td>"+
    esc(s.version||"")+"</td><td>"+(rem?'<a href="'+esc(rem)+'">'+esc(rem)+"</a>":"pakett (npm/PyPI)")+"</td></tr>";}).join("")
   ||'<tr><td colspan="4">Ridu ei leitud selle otsinguga.</td></tr>';
 }catch(e){st.textContent="Registri päring ei õnnestunud: "+e;}}
async function checkName(){let v=document.getElementById('q').value.trim().toLowerCase();
 if(!v){document.getElementById('rowstat').textContent="Kirjuta nimi, näiteks varavad";return;}
 const names=v.includes("/")?[v]:["ee.startupideas/"+v,"io.github.maailmaparandus/"+v];
 const st=document.getElementById('rowstat');st.textContent="Kontrollin...";
 let out=[];
 for(const n of names){
  const url="https://registry.modelcontextprotocol.io/v0/servers?search="+encodeURIComponent(n)+"&limit=30";
  try{const d=await proxy(url,"GET",null);const j=JSON.parse(d.body);
   const hit=(j.servers||[]).some(x=>(x.server||x).name===n);
   out.push(n+": "+(hit?"REGISTRIS OLEMAS (võetud)":"kirjet ei leitud (tõenäoliselt vaba, avaldamine reserveerib)"));
  }catch(e){out.push(n+": kontroll ebaõnnestus");}}
 st.textContent=out.join("  ·  ");}
function esc(s){return String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
const ALL=[...DATA.gates.map(g=>({n:g.name,c:g.country,u:g.url,a:g.api||g.machine,an:g.anon?"jah":"ei/kontrollimata"})),
 ...DATA.regs.map(r=>({n:r.name,c:r.sector,u:r.url,a:r.api+" · "+r.mode,an:r.anon}))];
function filt(){const q=document.getElementById('fq').value.toLowerCase()
  .normalize('NFD').replace(/[\u0300-\u036f]/g,'');
 const rows=ALL.filter(x=>!q||(x.n+" "+x.c+" "+x.a).toLowerCase()
  .normalize('NFD').replace(/[\u0300-\u036f]/g,'').includes(q));
 document.getElementById('fcnt').textContent=rows.length+" rida";
 document.querySelector('#ftab tbody').innerHTML=rows.map(x=>
  "<tr><td>"+esc(x.n)+"</td><td>"+esc(x.c)+'</td><td><a href="'+esc(x.u)+'">'+esc(x.u)+
  "</a></td><td>"+esc(x.a)+"</td><td>"+esc(x.an)+"</td></tr>").join("")
  ||'<tr><td colspan="5">Ei leitud. Proovi teist sõna.</td></tr>';}
pick(PRESETS[0]);filt();rows('ee.');
</script></body></html>
"""
rows_html="".join(f"<tr><td>{html.escape(x['name'])}</td><td>{html.escape(x['country'])}</td><td><a href=\"{html.escape(x['url'])}\">{html.escape(x['url'])}</a></td><td>{html.escape(str(x['api'] or ', '.join(x['machine']) if isinstance(x['machine'],list) else x['api'] or x['machine']))}</td><td>{'jah' if x['anon'] else 'ei/kontrollimata'}</td></tr>" for x in gate_rows)
rows_html+="".join(f"<tr><td>{html.escape(x['name'])}</td><td>{html.escape(x['sector'])}</td><td><a href=\"{html.escape(x['url'])}\">{html.escape(x['url'])}</a></td><td>{html.escape(x['api']+' · '+x['mode'])}</td><td>{html.escape(x['anon'])}</td></tr>" for x in reg_rows)
presets_html="".join(f'<button id="b-{i}">{t}</button>' for i,t in [
 ("search","Väravad: otsi väravaid (search_gates)"),("get","Väravad: ühe värava täisinfo (get_gate)"),
 ("cards","Väravad: ligipääsukaardid (list_access_cards)"),("tools","Väravad: tööriistade nimekiri (tools/list)"),
 ("gatesjson","Väravate register.json (kogu andmestik)"),("fbi","FBI register.json"),
 ("feed","Päevaleidude RSS voog"),("atv","Andmete teabevärav MCP: tööriistad"),
 ("atvsearch","Andmete teabevärav: otsi andmestikke (transport)"),("registry","MCP register: otsi ridu (estonia)")])
page = page.replace("__V__", str(VERSION)).replace("__TODAY__", today).replace("__DATA__", DATA).replace("__ROWS__", rows_html).replace("__PRESETS__", presets_html)
assert "★" not in page and "pentagram" not in page.lower()
(OUT/"index.html").write_text(page)
print("index", len(page), "gates", len(gate_rows), "regs", len(reg_rows))
