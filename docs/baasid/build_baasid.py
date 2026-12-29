#!/usr/bin/env python3
"""Build Baasid + Order of Structure page from data/bases/manifest.json"""
import json, pathlib, html, datetime
ROOT = pathlib.Path(__file__).parent
BASES = ROOT.parent.parent / "data" / "bases"
manifest = json.loads((BASES / "manifest.json").read_text())
VERSION = 2
rows = ""
summary = ""
for b in manifest["bases"]:
    name = b['base']
    if 'catalogs' in b['file']: name += ' — kataloogid'
    if 'software' in b['file']: name += ' — tarkvara'
    summary += f"<tr><td>{html.escape(name)}</td><td>{b.get('records')}</td><td>{b['bytes']/1e6:.1f} MB</td><td>{manifest['generated']}</td></tr>"
for b in manifest["bases"]:
    bname = b['base'] + (' — kataloogid' if 'catalogs' in b['file'] else ' — tarkvara' if 'software' in b['file'] else '')
    rows += f"""<article class="card"><h3>{html.escape(bname)}</h3>
<p><b>Kirjeid:</b> {b.get('records')} · <b>Suurus:</b> {b['bytes']/1e6:.1f} MB · <b>Alla laetud:</b> {manifest['generated']} · <b>Fail:</b> <code>{html.escape(b['file'])}</code></p>
<p><b>Allikas:</b> <a href="{html.escape(b['source'])}">{html.escape(b['source'])}</a></p>
<p><b>Litsents:</b> {html.escape(b['licence'])}</p>
<p><b>Uuendamine:</b> {html.escape(b['update'])}</p>
<details><summary>SHA-256 täielik</summary><p class="small">{b['sha256']}</p></details>
<p><a href="register.json">Manifest täis kontrollsummadega</a> · koopia Drive Startupideas-mirror zipis ja meie baasis</p></article>"""

page = f"""<!DOCTYPE html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Baasid ja Order of Structure</title>
<style>
body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:12px;max-width:none}}
header{{border-bottom:2px solid #333;padding-bottom:6px}} nav a{{margin-right:12px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} @media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}
.card{{border:1px solid #999;border-radius:8px;padding:10px}} .small{{font-size:12px;color:#444}}
code{{background:#eee;padding:1px 4px}} .big{{font-size:19px;line-height:1.6}}
</style></head><body>
<header><h1>Baasid ja Order of Structure</h1>
<p>Versioon {VERSION} · uuendusi 2 · {manifest['generated']} · kokku {manifest['total_bytes']:,} baiti</p>
<nav><a href="https://idee-juhtpaneel-eesti1.vercel.app/">Juhtpaneel</a>
<a href="https://idee-tester-eesti1.vercel.app/">Tester</a>
<a href="https://idee-aadressid-eesti1.vercel.app/">Aadressid</a>
<a href="https://idee-varavad-eesti1.vercel.app/">Väravad</a>
<a href="register.json">register.json</a><a href="feed.xml">RSS</a></nav>
<button onclick="document.body.classList.toggle('big')">Suur kiri</button></header>

<h2>Miks baasid alla laaditud on</h2>
<p>Kui registrite baasid on meie enda käes, teame registrites olevaid API aadresse, saame neid ise uuendada,
lisada oma seoseid ja saata edasi teistele. Register võib kaduda, muutuda või nullida —
meie koopia jääb. Iga baasi juures on allikas, kuupäev, litsents ja kontrollsumma.</p>

<h2>Allalaetud baasid</h2>
<table border="1" cellpadding="4"><tr><th>Baas</th><th>Kirjeid</th><th>Suurus</th><th>Kuupäev</th></tr>{summary}</table>
<p>Litsentsid: dataportals <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> ·
APIs.guru definitsioonid CC0 · MCP avalik metaandmestik, preview, litsents kinnitamata ·
data.europa.eu tingimused allika lehel · meie registrid CC BY 4.0 ettepanek, veel otsustamata.
Meie registrite avalik koopia: <a href="https://github.com/Maailmaparandus/iDee/tree/main/docs/baasid">GitHub docs/baasid</a></p>
<div class="grid">{rows}</div>

<h2>Order of Structure — hierarhia</h2>
<ol>
<li><b>Domeenid</b> — startupideas.ee, linnapea.ee, arvutiministeerium.ee jt. Domeen on juur ja tõestus.</li>
<li><b>Nimeruumid</b> — domeen tagurpidi: <code>ee.startupideas</code>. Nimeruum kuulub domeeni omanikule.</li>
<li><b>Endpointid</b> — nimeruum + rakendus: <code>ee.startupideas/varavad</code>. Iga endpoint on üks tööriistakomplekt.</li>
<li><b>Registrid</b> — andmed JSON-is, disainist sõltumatult. Sama register, mitu frontendi.</li>
<li><b>Vood</b> — RSS, DCAT, llms.txt, sitemap. Vood kannavad uuendused teistele.</li>
</ol>
<h3>Uuendamise ja edasisaatmise voog</h3>
<p>Harvester tõmbab baasid alla → manifest kontrollsummadega → meie register lisab seosed
(IP/DNS, ligipääsukaardid, ajalugu) → frontendid ja endpointid teenivad sama JSON-i →
RSS/DCAT/MCP saadavad edasi. Versioon igas kirjes; vana versioon jääb alles aliasena.</p>

<h2>Nimeruumi reeglid näidetega</h2>
<ul>
<li><code>ee.startupideas/varavad</code> — tuleb domeenist <b>startupideas.ee</b> tagurpidi.
Tõestus: DNS TXT kirje või fail <code>/.well-known/mcp-registry-auth</code> sellel domeenil.</li>
<li><code>eu.startupideas/varavad</code> — nõuab domeeni <b>startupideas.eu</b> kontrolli.
Ilma selle domeenita seda nime ei saa; eesliide ei ole vaba valik, see on domeen.</li>
<li><code>io.github.maailmaparandus/varavad</code> — tuleb GitHubi organisatsioonist, tõestus GitHubi sisselogimisega.</li>
<li><b>Mitu nime on lubatud:</b> sama endpoint võib avaldada mitu kirjet eri nimedega
(brändinimi + inglise kirjeldav nimi), igaüks eraldi kirje. Vana nimi jääb aliasena tööle.</li>
<li><b>Masinad kontrollivad tõestust, mitte kvaliteeti:</b> register kontrollib, et sa kontrollid
domeeni või GitHubi kontot. Sisu kvaliteeti, kasulikkust ega tõde keegi ei hinda —
sellepärast on meie enda kataloog ja audit väärtus.</li>
<li>Nimi on püsiv, ümber nimetada ei saa. Vali korraga õigesti, reserveeri varakult.</li>
</ul>

<h2>Versioonid</h2><p>v2 — kriitiku parandused: kuupäevad, täis SHA, kokkuvõtte tabel, MB, litsentsilingid.
<a href="vana-v1.html">v1</a> — esimene: baasid alla laetud, Order of Structure, nimeruumi reeglid.</p>
</body></html>"""
assert "★" not in page and "pentagram" not in page.lower()
(ROOT / "index.html").write_text(page)
(ROOT / "register.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
(ROOT / "feed.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Baasid</title><link>https://idee-baasid-eesti1.vercel.app/</link>
<description>Registrite baaside hetktõmmised</description>
<item><title>Baasid v{VERSION} {manifest['generated']}</title><link>https://idee-baasid-eesti1.vercel.app/</link>
<guid>baasid-v{VERSION}</guid></item></channel></rss>""")
print("built", len(page))
