#!/usr/bin/env python3
"""idee-loimed: every thread's logs/results/pages on one findable page.
Owner rule 2026-12-29: all threads doing good work put logs+results+pages
on web pages as much as possible, in addition to raw text.
Reads thread-watch-state.json (live status) + manual map below.
Secret guard: build fails if star symbol or credential-looking value present."""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
STATE = json.loads((ROOT/"data/thread-watch-state.json").read_text())
DOC33 = (ROOT.parent/"goals/startupideas-idee-catalogue-build/files/33-loimevalve-15min-markmed.md").read_text()
VERSION, UPDATES = 9, 24

# name -> purpose, pages[(label,url)], docs, raw, withheld, click
M = {
"Conversation (main)": ("Pealõim: suund, otsused, koondklõpsud, hommikune ülevaade.",
 [("Info hub","https://idee-info-eesti1.vercel.app/"),("Kõik lehed","https://idee-koik-eesti1.vercel.app/"),("Tagasiside register","https://idee-tagasiside-eesti1.vercel.app/")],
 "dok 06 north star, dok 33 lõimevalve, daily digestid","dok 33 täistekst allpool (puhastatud)","—","Go-live samm 2/3 (poster token + Vercel env) — sammhaaval pealõimes"),
"Research coolest useful code resources": ("Research scout: kasulikud koodiressursid ja saidid portaali jaoks, tunnikaupa nurgad. Leiud: register 184 kirjet (RES-184 live, 151 verified), entity-kaardid, klõpsatavad seosed, typo-otsing, tihe vaade; scout avaldab iga tund uuesti.",
 [("Leiud v2","https://idee-leiud-eesti1.vercel.app/"),("Uuringud","https://idee-uuringud-eesti1.vercel.app/"),("Leiud toorregister txt","https://idee-leiud-eesti1.vercel.app/register.txt"),("Leiud JSON","https://idee-leiud-eesti1.vercel.app/register.json"),("Leiud RSS","https://idee-leiud-eesti1.vercel.app/feed.xml"),("Leiud dok 10","https://idee-leiud-eesti1.vercel.app/doc10.md")],
 "dok 10 register, data/research-register.json (register 184 kirjet), GitHub docs/leiud/, Drive mirror","raw register.txt/json/RSS/doc10.md leiud lehel + entity-kaardid täies mahus","—","—"),
"Lae see video alla": ("Prohvetlikud masinalaulud: robot/kratt laulud, videod, subtiitrid, krattoloogia. Leht Versioon 4 uuendusi 28, 84 kaarti, ring 22 kaardid live 2027-01-01 (Kraftwerk The Robots, Hard Drive Speakers, Sagan/Hawking; append-only, omaniku jarjestus puutumata), jargmine ring oma timeriga.",
 [("Masinalaulud","https://idee-masinalaulud-eesti1.vercel.app/")],
 "Drive Prohvetlikud masinalaulud + MANIFEST.txt, workspace/prohvetlikud-masinalaulud/","ring 22 kaardid live, 84 kaarti kokku, manifest Drive'is","videofailid Drive'is, mitte avalikul lehel (suurus/õigused)","—"),
"Linuxi küsimus ja Windowsi võimalused": ("Void Linux + Windows sama arvuti, AHK läbipaistev aken, kettad ja vahetusala.",
 [("Ligipääs","https://idee-ligipaas-eesti1.vercel.app/")],
 "dok 31 Void kaart, dok 38 ext4 register, AHK v6 + manuaal","dok 31/38 kokkuvõte ligipääsu lehel","—","ext4 installeriklõps / autostart linnuke (lõimes)"),
"Update document registry overview": ("Registry audit + SWORD kaart: dokumendid, kaardid, timerid, register 2367 moodulit.",
 [("SWORD","https://idee-sword-eesti1.vercel.app/"),("Tagasiside","https://idee-tagasiside-eesti1.vercel.app/")],
 "dok 12 registry, dok 23 SWORD, data/sword-registry.json","SWORD register lehel filtritega","võtmeid/enciphered sisu ei avaldata, ainult arv+nimed","Zulip blocked-login, ext4 klõps"),
"Deep recurring research on ideas": ("Deep research: 12 klastrit, sarnased ideed ja kood, rotatsioon 4 labi koigil 12 klastril, lineage 42 runi (CL12), liitsona-otsing compound_part/compound_join tarnitud, testid ideas 91/91.",
 [("Uuringud","https://idee-uuringud-eesti1.vercel.app/"),("Leiud","https://idee-leiud-eesti1.vercel.app/"),("Tere uuele AI-le","https://idee-tere-eesti1.vercel.app/")],
 "dok 14 lineage, dok 28-30 uue AI dossier","lineage uuringute lehel","—","Deep tempo 3h/6h valik (lõimes)"),
"Map computer and virtual machine devices": ("Builder/Map: portaal ehitus, C-kaardid, testid 155/155, C11 slice5 JSON-eksport kategooria kaupa K1-K8, seadmete kaart.",
 [("Portaal","https://idee-portaal-eesti1.vercel.app/")],
 "dok 03 where-is-what, dok 34-40 portaal, app/ + api/","testitulemused ja kaardid dok 12-s","—","—"),
"Files-Worki ülevaatus ja tagasiside": ("Files-Work 1.0 ülevaatus ja v1.2 parandatud koopia omaniku arvutis.",
 [],
 "workspace/files-work-review/ + PC k\\MUSE\\ pakett (00-10, zipid)","ülevaatuse kokkuvõte sellel lehel","kettainventuurid ja isiklikud failinimed ei lähe avalikule lehele — ainult kokkuvõte; täispakett omaniku PC-s","Windows päriskatse"),
"Ideas for unrealized technological projects": ("Teostamata, aga tehtavad ideed: register 59 (51 verified, 4 pilot, 4 seed, UND-058/UND-059), avalik ulevaade v20 live, piloodid.",
 [("Teostamata","https://idee-teostamata-eesti1.vercel.app/")],
 "dok 11 register, dok 26/27/32 piloodid","register lehel täies mahus","—","Piloodi valik (lõimes)"),
"FBI tagaotsitavate nimekiri ja võrdlus": ("FBI Most Wanted + teised baasid, entity portaal, aususe reeglid.",
 [("FBI","https://idee-fbi-eesti1.vercel.app/")],
 "zip-tests/fbi/ generaator, GitHub docs/fbi/","57 kirje register lehel","—","—"),
"Startup Ideas portaali ülevaade ja versioonid": ("Portaali versioonid, variandid A/B, konto/skinid/HTML rakendused, usaldusdisain.",
 [("Portaal","https://idee-portaal-eesti1.vercel.app/")],
 "dok 34-40, anti-näide v2 alles","versioonid portaali lehel","—","—"),
"Kindad arendus": ("Kindad link-portaal: üks HTML fail + JSON, jagamine, pakk ukse taga.",
 [("Kindad","https://idee-kindad.vercel.app/")],
 "dok 21 plaan, zip-tests/kindad/","rakendus ise on leht","—","Päev-7 tagasiside ~03.01"),
"Research APIs for ideas portal": ("API-d, nest, FTP inventuur ja ligipääsuteed.",
 [("Ligipääs","https://idee-ligipaas-eesti1.vercel.app/")],
 "dok 17 API/FTP, dok 24/25 ligipääsukaardid","ligipääsu lehel kokkuvõte","salvestatud loginite väärtused ei avaldata kunagi","Turvalise hoidla kaart (lõimes)"),
"Kas Lenovo T490 sobib LuxPlayerile": ("T490 GPU piirid, Anime4K mpv test, Computer use puudumine.",
 [("Tagasiside register","https://idee-tagasiside-eesti1.vercel.app/")],
 "tagasiside register BUG/DEV kirjed","register lehel","—","—"),
"Meigo Medical arendus": ("Meigo heaolu register: export parandus, explorer, nuppude reeglid.",
 [("Meigo (zip-tests)","https://idee-zip-tests-eesti1.vercel.app/meigo/")],
 "dok 18 cross-app pilot, dok 20 wishes","explorer lehel","terviseväärtused ei lähe avalikule lehele — ainult töö kokkuvõte","Export/import retest, Tikkun paar, 14 triali kinnitus"),
"Investigate password-protected text documents": ("Dokumendid uuritud, puhtad versioonid, tokeni arhitektuur ja rotatsioon.",
 [("Ligipääs","https://idee-ligipaas-eesti1.vercel.app/")],
 "dok 05-FIXED ilma paroolideta, dok 09 rotatsioonilogi, dok 13 tokenid","puhas register ilma väärtusteta","krediidiväärtused ja dok 02 sisu ei avaldata kunagi — ainult struktuur","30.12 rotatsioon (timer seatud)"),
"Investigate ideas in zip file": ("Vana zip: 10463 kirjet, projektid ja õppetunnid, testerite logi.",
 [("Zip-tests","https://idee-zip-tests-eesti1.vercel.app/"),("Kõik lehed","https://idee-koik-eesti1.vercel.app/")],
 "dok 03 zip analüüs, dok 16 potentsiaal","analüüs lehtedel","näidissignatuurid ei avaldata kunagi","—"),
"Portal catalogue for user ideas": ("Algne portaali kataloog: north star, UID, usaldusredel, kategooriad K1-K8.",
 [("Portaal","https://idee-portaal-eesti1.vercel.app/"),("Info hub","https://idee-info-eesti1.vercel.app/")],
 "dok 01 brief, dok 06/07, seed register","seemned portaali lehel","—","—"),
"Koodide lunastamine sõprade vahel": ("Muse kutsukoodide 48 tunni reegel: kell loeb lunastaja liitumisest, kutsuja kood ei sure; uued inimesed lunastavad oma esimese 48 tunni jooksul.",
 [("Tagasiside register","https://idee-tagasiside-eesti1.vercel.app/")],
 "lõim ise (kogu sisu valve poolt loetud 2026-12-29 05:47)","kokkuvõte sellel kaardil","koodide väärtusi ei avaldata kunagi","—"),
"Teabe küsimine virtuaalarvuti ruumi kohta": ("Muse VM kiirustest 2026-12-29 11:26-11:51: AMD EPYC 9D64 host (88 tuuma), näitab 4 virtuaaltuuma, piir umbes 1,5 CPU ja 6 GB RAM (näitab 7,8 GB), ketas 150 GB vaba 147 GB, asukoht Ashburn USA idarannik, masin restartis keset testi ja failid tulid kaasa. Allalaadimine 1 ühendus: Ashburn 92,6 / Sydney 73,6 / Singapore 66 / USA lääs 61 / Saksamaa 16 Mbit/s; 4 ühendust kokku 332 Mbit/s; üles umbes 8 Mbit/s; ICMP ping kinni, liiklus läbi vaheserveri. AVX-512 float64: 1 lõim 45,7 GFLOPS, kõik lõimed 56,9 GFLOPS (numpy 2,4 GFLOPS on aeglase viite-BLAS-i süü, mitte protsessori). Ketas: kirjutus 29-30 MB/s, lugemine 55 MB/s, 4K juhuslik 727 IOPS. Enne testi koormus 0,02, pausi polnud vaja; suurim tarbija Muse põhiprogramm 2-4% CPU. Kui RAM/ketas hiljem muutub, uuendatakse sama kaarti, mitte uut lõime.",
 [("Kiirustest seletus ja nohikukaart","https://idee-loimed-eesti1.vercel.app/kiirustest.html")],
 "your_files/virtuaalarvuti-kiirustest-2026-12-29.md (täisraport), lõim ise","põhinumbrid sellel kaardil, täisraport failis","—","—"),
"Laadi YouTube Short alla subtiitritega": ("Video allalaadimine subtiitritega + süvaanalüüs: George W. Bush 2011 C-SPAN kolm -ismi (isolatsionism, protektsionism, nativism), täiendatud nimekiri asjadest, mis minutisse ei mahtunud.",
 [("Bushi kolm -ismi analüüs","https://idee-bush-ismid-eesti1.vercel.app/"),("Analüüs markdown","https://idee-bush-ismid-eesti1.vercel.app/analyys.md")],
 "your_files/video/ George-Bush-...-oqqzA393BIM.mp4 + .et.srt/.en.srt/.vtt/.txt + George-Bush-2011-kolm-ismi-analyys.md; koopia omaniku Windowsis C:\\UUELE-AILE\\video\\",
 "analüüs bush-ismid lehel v14 2026-12-30, master 62 939 märki, EI ole veel lõplik tõenditega tugevdatud (omaniku küsimus 05:16, alguse 120+ lause parandatud; lõplik ring ootab omaniku sõna; vanad versioonid alles, otsing, font -/+), video eesti subtiitritega vaikimisi + inglise valitavana",
 "videofaili ennast avalikule lehele ei panda (suurus/õigused) — lehel on analüüs ja allikalingid, fail omaniku Windowsis ja VM-i videote kaustas","—"),
"Vastulause enesearmastuse ja suhete kohta": ("Soullove: omaniku tunnistus emast ja viiest lapsest, hing ja eneseväärtus, mitte enesearmastus, M83 ja SHAMAN We paar, AI rabi käsiraamat, Amen. v8.7 seis: Red Square eraldi kaardina eemaldatud, selle krattoloogia väärtus Red Square cover version kihina lastevideo all lingiga youtu.be/kmn8ebizafk, originaalid alles, System context kiht juures — lapsed ei juhi laboreid ega marssi, süsteem nimetada.",
 [("Soullove v8.7","https://soullove-eesti1.vercel.app/"),("Manual","https://soullove-eesti1.vercel.app/manual.html"),("Masinalaulud","https://idee-masinalaulud-eesti1.vercel.app/")],
 "zip-tests/soullove/ generaator ja toortekstid, Codex failid omaniku PC-s","algne sõnastus + ainult õigekiri parandatud + essee + eesti väljaanne lehel","—","—"),
"Tasuta ekraanisalvesti Windowsile ilma prooviversioonita": ("Windowsi ekraanisalvesti nagu Simple Screen Recorder: tasuta, lihtne, kerge, heliga, ilma trialita, vesimärgita ja kontota; OBS ei ole lihtne ega kerge tööriist (omaniku parandus 2026-12-30). Lihtsaim tee on Windowsi enda oma: Win + Shift + R, tõmba kast ala ümber, mikrofon ja arvuti heli sisse, Start ja Stop; video läheb kausta C:\\Users\\margu\\Videos\\Screen Recordings\\ (eesti Windowsis Ekraanisalvestised). Omaniku arvutis Downloads kaustas on ShareX portable v22.5.0 (ShareX-22.5.0-portable-x64.zip, 221,8 MB, lahti pakitud, ShareX.exe olemas; allalaadimine väljakirjutatult: https://github.com/ShareX/ShareX/releases/download/v22.5.0/ShareX-22.5.0-portable-x64.zip ) — aga salvestamisel andis ShareX vea HRESULT 0x80004005 E_FAIL, seega sellel arvutil mitte usaldusväärselt töötav. Varuks on vokoscreenNG 4.11.0 installer samas Downloads kaustas (vokoscreenNG-4.11.0-win64 (1).exe, 126 MB; ametlik leht väljakirjutatult: https://linuxecke.volkoh.de/vokoscreen/vokoscreen-download.html ), programm töötab ja aken on olemas, võib olla teiste akende taga — Alt + Tab toob ette. URL-id kirjutatakse alati täielikult välja, mitte ainult linkkaardina, ja kausta täistee öeldakse välja. Aus piir: Muse ei näe Windowsi Event Viewer logisid ega saa akent ette tuua; Computer use valikut rakenduses pole. Omaniku testsalvestuse kinnitus on veel puudu — kas Win + Shift + R või vokoscreenNG salvestus heliga lõpuni õnnestus, pole kinnitatud.",
 [("ShareX portable v22.5.0 zip","https://github.com/ShareX/ShareX/releases/download/v22.5.0/ShareX-22.5.0-portable-x64.zip"),("vokoscreenNG ametlik allalaadimisleht","https://linuxecke.volkoh.de/vokoscreen/vokoscreen-download.html"),("Lõimede indeks","https://idee-loimed-eesti1.vercel.app/")],
 "lõim ise; failid omaniku Windowsis C:\\Users\\margu\\Downloads\\ (ShareX portable v22.5.0 + vokoscreenNG 4.11.0)","kokkuvõte sellel kaardil, URL-id täielikult väljakirjutatult","—","Testsalvestus heliga + kinnitus lõimes (Win + Shift + R või vokoscreenNG Alt + Tab aken)"),
"Meta-register kontode kataloog": ("Meta-register: uks privaatne git-kataloog koigist kontodest, e-postidest, gruppidest, liikmetest ja agentidest graafina; iga konto/agent oma JSON-fail, iga uuendus by_agent + by_account, sama e-post voib siduda mitu kontot, ligipaas ainult metaandmetena ilma vaartusteta, mirrors vali koopiate kohta kontodel. Seis 2026-12-31: 16 olemit ja 67 asja, 8 Zulipi organisatsiooni registris (kaitse, language, tehno, idee, maiken korrastatud: koik liikmed avalikesse kanalitesse tellitud, teadaanne #general + privaat omanikule, privaatsed secret-kanalid muutmata; kaitseliit, eesti, luureamet loginita), privaatne volituste register 12 kirjega ainult metaandmetega, v4 vaated (kontod/kogumid/e-postid/agendid/Zulipi maatriks, mitmekasutus-mark, alamkontod parent-valjaga) privaatse eelvaatena valmis. Omanik pani avaliku uuendamise pausile kuni motleb; avalik leht naitab v3 seisu.",
 [("Meta-register","https://idee-meta-register-eesti1.vercel.app/"),("Meta-register v2","https://idee-meta-register-eesti1.vercel.app/vana-v2.html"),("Meta-register v1","https://idee-meta-register-eesti1.vercel.app/vana-v1.html"),("GitHub koopia","https://github.com/Maailmaparandus/iDee/tree/main/docs/meta-register")],
 "workspace/meta-register (tools/build.py validaator+agregaator, tools/add.py, public/ + private/ kihid), Drive Startupideas-mirror meta-register-v4.zip, GitHub docs/meta-register/",
 "avalik kiht lehel, e-postid maskeeritud, privaatsed asjad ainult arvuna",
 "privaatne kiht ja terved e-postid ei lahe avalikule lehele; saladuste vaartusi ei avaldata kunagi, ainult ligipaasu metaandmed",
 "Omaniku klopsud: GitHub App repo-valikus eraregister valida (privaatne repo loodud, push ootab), 3 Zulipi logini Secure Vaulti (kaitseliit, eesti, luureamet), otsus kas maskitud avalik duplikaat jaab voi maha"),
"How to pluralize lilies in Estonian": ("Liilia mitmus: liiliad. Samas loimes seotud kontode ja organisatsioonide ligipaasu ulevaade 2027-01-01: meta-registris 12 kontot/organisatsiooni, 9-le ligi, 3-le mitte (GitHub Jumalale + Maailmaparandus org, Zulip 8-st 5, Vercel team Eesti, Google Drive+Docs; salvestatud loginid ainult tuubina, vaartusi mitte).",
 [("Meta-register","https://idee-meta-register-eesti1.vercel.app/")],
 "meta-register workspace/meta-register/","ligipaasu ulevaade loimes, kaart siin","saladuste vaartusi kaardil pole","—"),
}

threads = STATE["threads"]
cards, missing = [], []
for tid, t in threads.items():
    name = t["name"]; m = M.get(name)
    if not m:
        m = ("(kaardistamata lõim — lisa build_loimed.py M tabelisse)", [], "—", "—", "—", "—")
    purpose, pages, docs, raw, withheld, click = m
    if not pages: missing.append(name)
    links = " · ".join(f'<a href="{u}">{html.escape(l)}</a>' for l,u in pages) or "<b>oma leht puudub — see kaart on selle leht</b>"
    cards.append(f"""<article class="card" data-s="{html.escape((name+' '+purpose+' '+t.get('note','')).lower())}">
<h3>{html.escape(name)}</h3>
<p class="meta">Seis: <b>{html.escape(t['status'])}</b> · viimane sõnum {html.escape(t.get('last_message',''))}</p>
<p>{html.escape(purpose)}</p>
<p><b>Viimane tulemus:</b> {html.escape(t.get('note',''))}</p>
<p><b>Lehed:</b> {links}</p>
<details><summary>Dokumendid, toortekst, kinni hoitud, omaniku klõps</summary>
<p><b>Dokumendid/logid:</b> {html.escape(docs)}</p>
<p><b>Toortekst:</b> {html.escape(raw)}</p>
<p><b>Kinni hoitud:</b> {html.escape(withheld)}</p>
<p><b>Omaniku klõps:</b> {html.escape(click)}</p>
</details></article>""")

# cleaned raw log: doc33 full, escaped
raw33 = html.escape(DOC33)
(pathlib.Path(__file__).parent/"doc33.html").write_text(f"<!doctype html><meta charset=utf-8><meta name=robots content=noindex,nofollow><title>dok 33</title><pre>{raw33}</pre>")
page = f"""<!DOCTYPE html><html lang="et"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>iDee lõimed — logid, tulemused, lehed</title>
<style>
body{{font-family:system-ui,sans-serif;font-size:16.5px;line-height:1.55;letter-spacing:.01em;margin:0 auto;max-width:1500px;padding:10px 18px;color:#17202a;background:#f7f5ef}}
body.big{{font-size:21px;line-height:1.65}}
h1{{font-size:26px;margin:4px 0}} h2{{font-size:20px;margin:18px 0 6px}} h3{{font-size:17px;margin:0 0 4px}}
.meta{{color:#555;font-size:14px;margin:2px 0}} a{{color:#0b5cad}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} @media(max-width:800px){{.grid{{grid-template-columns:1fr}}}}
.card{{background:#fff;border:1px solid #d8d2c4;border-radius:10px;padding:12px 14px}}
input{{font-size:17px;padding:8px;width:min(520px,90%)}} button{{font-size:16px;padding:8px 14px}}
pre{{white-space:pre-wrap;word-break:break-word;background:#fff;border:1px solid #d8d2c4;padding:12px;font-size:13.5px;line-height:1.45}}
summary{{cursor:pointer;font-weight:600}}
</style></head><body>
<h1>iDee lõimed — logid, tulemused, lehed</h1>
<p class="meta">Versioon {VERSION} · uuendusi {UPDATES} · 2026-12-31 · lõimi {len(threads)} · versioonid: <a href="https://idee-loimed-prvzgmlww-eesti1.vercel.app/vana-v1.html">v1</a> · <a href="https://idee-loimed-prvzgmlww-eesti1.vercel.app/vana-v2.html">v2</a> · <a href="https://idee-loimed-prvzgmlww-eesti1.vercel.app/vana-v3.html">v3</a> · <a href="https://idee-loimed-prvzgmlww-eesti1.vercel.app/vana-v4.html">v4</a> · <a href="https://idee-loimed-prvzgmlww-eesti1.vercel.app/vana-v5.html">v5</a> · <a href="https://idee-loimed-prvzgmlww-eesti1.vercel.app/vana-v6.html">v6</a> · <a href="https://idee-loimed-eesti1.vercel.app/vana-v7.html">v7</a> · <a href="https://idee-loimed-eesti1.vercel.app/vana-v8.html">v8</a> · <a href="https://idee-loimed-eesti1.vercel.app/vana-v9.html">v9</a> · v{VERSION} (see leht)</p>
<p><a href="https://idee-info-eesti1.vercel.app/">Info hub</a> · <a href="https://idee-koik-eesti1.vercel.app/">Kõik lehed</a> · <a href="https://idee-portaal-eesti1.vercel.app/">Portaal</a> · <a href="https://idee-leiud-eesti1.vercel.app/">Leiud</a> · <a href="https://idee-tagasiside-eesti1.vercel.app/">Tagasiside</a></p>
<p><input id="q" type="search" placeholder="Otsi lõime, tulemust, lehte..."> <span class="fontctl"><button type="button" aria-label="Väiksem kiri" title="Väiksem kiri" onclick="document.body.style.fontSize=(parseFloat(getComputedStyle(document.body).fontSize)-1)+'px'">−</button> font <button type="button" aria-label="Suurem kiri" title="Suurem kiri" onclick="document.body.style.fontSize=(parseFloat(getComputedStyle(document.body).fontSize)+1)+'px'">+</button></span></p>
<h2>Reegel (omanik, 2026-12-29)</h2>
<p>Kõik lõimed, mis head tööd teevad, panevad oma logid ja tulemused ning nendest tehtud lehed alati veebilehtedele, nii palju kui saab — lisaks toortekstile. Saladusi, terviseväärtusi, näidissignatuure ja privaatset dok 02 sisu ei avaldata; kinni hoidmise põhjus kirjutatakse iga kaardi juurde konkreetselt.</p>
<p><b>Oma leht puudub:</b> {html.escape(', '.join(missing) or 'mitte ühelgi')} — nende kaart siin ongi nende leht, kuni fookuslõim oma lehe teeb.</p>
<h2>Lõimed ({len(threads)})</h2>
<div class="grid">{''.join(cards)}</div>
<h2>Lõimevalve logi täistekst (dok 33, puhastatud)</h2>
<p>Ava kogu logi ({len(DOC33)} märki): <a href="doc33-1.html">osa 1</a> · <a href="doc33-2.html">osa 2</a> · <a href="doc33-3.html">osa 3</a> · <a href="doc33-4.html">osa 4</a> · <a href="doc33-5.html">osa 5</a> · <a href="doc33-6.html">osa 6</a> · <a href="doc33-7.html">osa 7</a> · <a href="doc33-8.html">osa 8</a> · <a href="doc33-9.html">osa 9</a></p>
<script>
document.getElementById('q').addEventListener('input',e=>{{const q=e.target.value.toLowerCase();
document.querySelectorAll('.card').forEach(c=>c.style.display=c.dataset.s.includes(q)?'':'none');}});
</script></body></html>"""

bad = re.findall(r'ghp_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{10,}|sk-[A-Za-z0-9]{20,}|[★☆✡]', page)
print("threads", len(threads), "missing_page", missing, "guard_hits", len(bad), "bytes", len(page.encode()))
if bad: sys.exit("GUARD FAIL")
out = pathlib.Path(__file__).parent/"index.html"
out.write_text(page); print("wrote", out)
