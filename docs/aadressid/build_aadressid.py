#!/usr/bin/env python3
import html, json, pathlib, shutil
OUT=pathlib.Path(__file__).parent
DATA=OUT.parent.parent/"data"
esc=html.escape
vf=OUT/"version.txt"
VERSION=int(vf.read_text())+1 if vf.exists() else 1
if (OUT/"index.html").exists() and VERSION>1:
    shutil.copy(OUT/"index.html", OUT/f"vana-v{VERSION-1}.html")
vf.write_text(str(VERSION))
NOW="2026-12-29"

domains=[
 ("startupideas.ee","StartupIdeas.ee Galerii","HTTP 500 täna, leht olemas","omanik teatas"),
 ("linnapea.ee","Linnapea.ee – Koosloome ja Vastutuse Portaal","200","omanik teatas"),
 ("jumalale.ee","Piibel — 33 tõlget","200","omanik teatas"),
 ("kriminaalpolitsei.ee","Kriminaal!Politsei!","200","omanik teatas"),
 ("arvutiministeerium.ee","Arvutiministeerium","200","omanik teatas"),
 ("idee.ee","idee.ee","200","elus kontrollitud, omand teadmata"),
 ("patt.ee","","HTTPS ei vastanud täna","omanik teatas"),
 ("sihtasutus.ee","","HTTPS ei vastanud täna","omanik teatas"),
]
counties=["Harjumaa","Hiiumaa","Ida-Virumaa","Jõgevamaa","Järvamaa","Läänemaa","Lääne-Virumaa","Põlvamaa","Pärnumaa","Raplamaa","Saaremaa","Tartumaa","Valgamaa","Viljandimaa","Võrumaa"]
def slug(s):
    return s.lower().replace("ä","a").replace("ö","o").replace("ü","u").replace("õ","o")
reg={"checked":NOW,"mcp_names_free":["ee.startupideas/*","io.github.maailmaparandus/*","startupideas","varavad"],
 "domains":[{"domain":d,"title":t,"live":l,"ownership":o} for d,t,l,o in domains],
 "counties":[slug(c) for c in counties],
 "scheme":{"mcp":"ee.<domeen>/<rakendus>","county":"ee.<domeen>/<maakond>-<rakendus>","country":"<riigikood>.<domeen>/<rakendus> või ee.<domeen>/<riigikood>-<rakendus>","partner":"ee.startupideas/<partner>-<rakendus>"}}
(DATA/"aadressid-register.json").write_text(json.dumps(reg,ensure_ascii=False,indent=1))
(OUT/"register.json").write_text(json.dumps(reg,ensure_ascii=False,indent=1))
(OUT/"register.txt").write_text("\n".join(f"{d} | {t} | {l} | {o}" for d,t,l,o in domains)+"\nMCP vabad 2026-12-29: ee.startupideas/*, io.github.maailmaparandus/*\n")
(OUT/"feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Aadresside arhitektuur</title><link>https://idee-aadressid-eesti1.vercel.app/</link><description>domeenid, namespace skeem, nimede saadavus</description><item><title>Versioon {VERSION}</title><link>https://idee-aadressid-eesti1.vercel.app/</link><guid>aadressid-v{VERSION}</guid><description>ee.startupideas ja io.github.maailmaparandus vabad {NOW}</description></item></channel></rss>')

dom_rows="".join(f"<tr><td><b>{esc(d)}</b></td><td>{esc(t) or '—'}</td><td>{esc(l)}</td><td>{esc(o)}</td></tr>" for d,t,l,o in domains)
county_rows="".join(f"<li><code>ee.linnapea/{slug(c)}</code> · <code>{slug(c)}.linnapea.ee</code> — {esc(c)}</li>" for c in counties)
versions=" · ".join([f'<a href="vana-v{i}.html">v{i}</a>' for i in range(1,VERSION)]+[f'<a href="index.html">v{VERSION}</a> praegune'])

page=f"""<!doctype html><html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Aadresside arhitektuur — domeenid ja namespace</title>
<style>body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:10px 14px;max-width:none}}
h1{{font-size:22px;margin:2px 0}}h2{{font-size:18px;margin:14px 0 4px}}p,li{{max-width:65ch}}
.cols{{columns:2;column-gap:28px}}@media(max-width:800px){{.cols{{columns:1}}}}
section{{break-inside:avoid;border:1px solid #bbb;border-radius:8px;padding:8px 12px;margin:0 0 10px}}
code{{background:#eee;padding:0 3px}}table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:3px 7px;text-align:left}}
.big{{font-size:19px;line-height:1.6}}.big h1{{font-size:26px}}.big h2{{font-size:21px}}.big input,.big button{{font-size:18px}}table{{width:100%}}td,th{{overflow-wrap:anywhere}}input,button{{font-size:15px;padding:5px}}</style></head><body>
<header><h1>Aadresside arhitektuur</h1>
<p>Versioon {VERSION} · uuendusi {VERSION} · {NOW} · <a href="https://idee-varavad-eesti1.vercel.app/">Väravate kataloog</a> · <a href="https://idee-varavad-kasutus-eesti1.vercel.app/">Väravate kasutus</a> · <a href="register.json">register.json</a> · <a href="register.txt">register.txt</a> · <a href="feed.xml">RSS</a> · <button onclick="document.body.classList.toggle('big')">Suur kiri</button></p></header>
<div class="cols">
<section><h2>Mis on ee.startupideas/varavad</h2>
<p>See on MCP registri nimi kahes osas. <b>Vasak pool</b> <code>ee.startupideas</code> on startupideas.ee domeen tagurpidi kirjutatuna. Selle saad ainult siis, kui tõestad domeeni kontrolli: DNS TXT kirje või fail <code>https://startupideas.ee/.well-known/mcp-registry-auth</code>. <b>Parem pool</b> <code>varavad</code> on vaba valik, rakenduse nimi.</p>
<p>Nimi valitakse <code>server.json</code> failis enne avaldamist ja see on <b>püsiv, ümber nimetada ei saa</b>. Alternatiiv GitHubi kaudu: <code>io.github.maailmaparandus/varavad</code>, tõestus on GitHubi konto. Domeeninimi on püsivam, sest GitHubi nimi võib muutuda, domeen on omaniku teatatud meie oma.</p>
<p><b>Kontrollitud {NOW} ametliku registri API-st:</b> <code>ee.startupideas/*</code> ja <code>io.github.maailmaparandus/*</code> otsing andis 0 kirjet; see ei garanteeri, et nimi on vaba, aga keegi pole selle all veel avaldanud. Nimi tasub varakult ära võtta.</p></section>

<section><h2>Nimekontrollija: vaata ise, mis olemas on</h2>
<p>Registri nimed on avalikud: <code>registry.modelcontextprotocol.io/v0/servers?search=...</code>. APIs.guru nimekiri: apis.guru. Euroopa kataloogid: data.europa.eu. Allolev kast küsib MCP registrit elusalt:</p>
<p><label for="q">Nimi</label> <input id="q" value="ee.startupideas" size="28"> <button onclick="check()">Kontrolli nime</button></p>
<p id="res">Tulemus tuleb siia. Kui brauser päringut ei luba, ava registri API aadress otse.</p>
<script>async function check(){{const q=document.getElementById('q').value.trim();const r=document.getElementById('res');if(!q){{r.textContent='Kirjuta nimi kõigepealt.';return;}}r.textContent='Küsin registrit...';try{{const a=await fetch('https://registry.modelcontextprotocol.io/v0/servers?search='+encodeURIComponent(q)+'&limit=100');if(!a.ok)throw new Error(a.status);const j=await a.json();if(!Array.isArray(j.servers))throw new Error('shape');const names=j.servers.map(s=>(s.server&&s.server.name)||s.name).filter(Boolean);const exact=names.filter(n=>n===q||n.startsWith(q+'/'));r.textContent=exact.length?('Leitud '+exact.length+' kirjet selle nime all: '+exact.join(', ')):('Selle nime all kirjeid ei leitud ('+new Date().toISOString().slice(0,10)+'). See ei garanteeri, et nimi on vaba.');}}catch(e){{r.textContent='Päring ei õnnestunud brauserist. Ava otse registri API: registry.modelcontextprotocol.io/v0/servers?search='+encodeURIComponent(q);}}}}document.getElementById('q').addEventListener('keydown',e=>{{if(e.key==='Enter')check();}});</script>
</section>

<section><h2>Domeenide inventuur {NOW}</h2>
<p>Elus kontrollitud pealkirjad ja vastused; omand on omaniku teatatud, registrist ei kontrollitud. Patt.ee ja sihtasutus.ee HTTPS täna ei vastanud, see ei tähenda, et domeeni pole.</p>
<table><tr><th>Domeen</th><th>Lehe pealkiri</th><th>Elus</th><th>Omand</th></tr>{dom_rows}</table></section>

<section><h2>Aadressiskeem: riigid, maakonnad, partnerid</h2>
<p>Üks reegel igal pool: <code>ee.&lt;domeen&gt;/&lt;rakendus&gt;</code>. Näited: <code>ee.linnapea/portal</code>, <code>ee.arvutiministeerium/varavad</code>, <code>ee.jumalale/piibel</code>.</p>
<p><b>Teised riigid:</b> iga riigi portaal saab oma aadressiruumi kas domeeniga, näiteks <code>lv.linnapea/portal</code> kui domeen on olemas, või ühe domeeni all <code>ee.startupideas/lv-portal</code>. Riigikood ees hoiab nimed lahus ja sorteeritavana. Partner riigis saab alamruumi meie reeglite all, näiteks <code>ee.startupideas/lv-partner-portal</code>, ja hiljem oma domeeniga oma ruumi, vana nimi jääb aliasena alles.</p>
<p><b>Eesti maakonnad</b> (15), ettepanek linnapea.ee all, olemasolu ei ole kontrollitud:</p><ul>{county_rows}</ul>
<p><b>Reeglid:</b> nimi on unikaalne ja püsiv, ümber ei nimetata; muutus käib alias/ümbersuunamise kihiga, vana aadress töötab edasi. Reserveeri nimi varakult, üks kanooniline aadress, litsents ja kontakt kirjes, versioon kirje sees. Partner saab nime ainult kokkuleppel ja reeglitega, mitte vabalt.</p></section>

<section><h2>Hajutatud uksed: üks ei kuku kõike</h2>
<p>Sama andmestik, mitu ust: Vercel, GitHub Pages, oma VPS, veebimajutus. Kanooniline aadress on alati oma domeenil, peeglid on nimekirjas kirjas. Kui üks uks kukub, teenindavad teised, sest andmed on failidena igal pool samad.</p>
<p>Iga portaal avaldab manifesti <code>/.well-known/idee.json</code>: nimi, kanooniline aadress, peeglid, API/MCP otsad, litsents, kontakt, versioon. Nii leiavad teised AI-d ja portaalid uksed ise üles ja teavad, milline on originaal.</p></section>

<section><h2>Kriminaalpolitsei serv</h2>
<p>OSINT ainult avalikest allikatest, selge märge et tegemist ei ole politsei ega Interpoli ametliku lehega, ametiasutust ei jäljendata. Nimi ja sisu peavad seda piiri ise näitama.</p></section>

<section><h2>Versioonid</h2><p>{versions}</p>
<p>Allikad: MCP registri API kontroll {NOW}; domeenide pealkirjad elus {NOW}; namespace reeglid avaldamispaketist zip-tests/varavad/publish-package.</p></section>
</div></body></html>"""
assert "★" not in page
(OUT/"index.html").write_text(page)
print("version",VERSION,"bytes",len(page))
