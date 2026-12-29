# Jalg ukse vahel: avaldamispakett (MUSTAND, midagi ei ole avaldatud)

Valmistatud 2026-12-29. Omaniku küsimus: kas varakult tegemine annab lihtsama
jala ukse vahele kui tulevikus ootamine, ja kas serverite/API-de kvaliteetne
tegemine nendes asjades varem on parem. Vastus lühidalt: jah, kolmel põhjusel,
mis ajaga ei parane, vaid halvenevad (vt "Varakult vs ootamine"). Pakett on
valmis nii, et iga tee avaldamine on omaniku üks otsus, mitte uurimistöö.

## 1. MCP server (minimaalne, ainult lugemine)

Kolm tööriista, anonüümne, andmed samast registrist mis lehel:

- `search_gates(q, country, mode, anonymous)` — otsib 35 värava seast,
  diakriitikute voltimine, vastuses relevanceReasons stiilis põhjendus
  (nagu andmed.eesti.ee MCP, mille pealt õppisime).
- `get_gate(id)` — üks värav täis süvamaatriksiga.
- `list_access_cards()` — konto x värav maatriks, ilma ühegi saladuseta.

Majutus: Vercel function samas projektis idee-varavad, tee `/api/mcp`,
streamable-http transport. Teostatavus: register on staatiline JSON (35
kirjet), funktsioon loeb seda ja vastab; külmkäivitus ja piirangud ei ole
selle mahu juures probleem. Alternatiiv hiljem: oma server Arvutiministeeriumi
masinas, sama server.json, ainult remote URL muutub uue versiooniga.

Namespace valik (otsus omanikule, nimi on püsiv, ümber nimetada ei saa):

- `io.github.maailmaparandus/varavad` — tõend GitHubi kontoga. Org namespace
  nõuab org Owner rolli ja GitHub Actions OIDC või PAT teed, interaktiivne
  login orgi ei kata. Risk: GitHubi orgi ümbernimetamine kaotab kontrolli
  kirje üle.
- `ee.startupideas/varavad` (domeen startupideas.ee) — tõend DNS TXT või
  `/.well-known/mcp-registry-auth` failiga. Domeen on meie oma ja püsivam kui
  GitHubi nimi; soovitus: domeeni namespace, kui domeeni DNS on käes.

Mustandid: `server.github-namespace.json`, `server.domain-namespace.json`
(description 76/100 märki, valideeritud JSON; päris valideerimine
mcp-publisher validate enne avaldamist).

## 2. DCAT-AP voog + ATV registreerimise checklist

`dcat-ap-feed.jsonld`: kataloog + üks andmestik (register ise) +
distributsioonid register.json/txt/RSS + planeeritud MCP DataService.
Genereeritud registrist, uuendub build_package.py-ga.

ATV (andmed.eesti.ee) registreerimine, sammud:
1. Organisatsiooni konto ja liikmesus ATV-s (omaniku klikk, isikutuvastus).
2. Andmestiku kirjeldus: pealkiri ET/EN, kirjeldus, märksõnad, litsents
   (omanik kinnitab, ettepanek CC BY 4.0), kontakt, distributsioonide URL-id.
3. Avaldamine ATV-s; sealt korjab data.europa.eu Eesti kataloogi edasi.
4. Kvaliteet: DCAT-AP kohustuslikud väljad täis, lingid vastavad 2xx,
   litsents masinloetav — MQA skoor sõltub sellest (vt all).
5. Aus piir: ATV on avaliku/kolmanda sektori raam; kas meie kataloog
   sobib andmevaldajana, otsustab RIA pool, garantii ei ole.

data.europa.eu otsene harvest taotlus (kui ATV tee ei tööta): kontaktvorm,
tüüp "Get harvested", vaja DCAT-AP/OAI-PMH/CKAN/SPARQL ots ja kirjeldus.

## 3. OpenAPI mustand

`openapi.json` (3.1): GET /gates, GET /gates/{id}, GET /access-cards.
Anonüümne lugemine, tasuta. Otsad ei ole veel deployitud; täna elab
register.json staatiliselt. Kui funktsioonid deployitakse, läheb spec
stabiilsele URL-ile ja siis APIs.guru add-api + public-apis PR.

## 4. llms.txt + sitemap

`llms.txt` ja `sitemap.xml` mõlema lehe (kataloog + kasutus) jaoks.
Deploy koos järgmise versiooniga mõlemale Verceli projektile. Aus ootus:
llms.txt on ettepanek, mitte standard; Google seda ei kasuta ja AI
otsingurobotid loevad seda harva (Ahrefs mai 2026: 97% failidest ilma
ühegi päringuta). Kasu on arendaja-agentidele ja dokumentatsiooni
lugejatele; hind on üks staatiline fail, seega teha ära, aga mitte
leitavuse peamine lootus. Sitemap on tavaline ja kasulik.

## 5. Varakult vs ootamine (tõendid, kuupäevadega)

Varakult kasuks:
- **Nimi on püsiv.** MCP registris nime ja versiooni muuta ei saa, alias
  puudub; umbes kolmandik registri GitHubi issue-dest alates juuni 2026
  on kustutamise/namespace taastamise palved. Kes varem avaldab, valib
  hea nime rahulikult; kes hiljem, võib nime juba võetuna leida.
  Allikas: blastra.io MCP registri juhend, kontrollitud 2026-12-29.
- **Ajalugu ei saa tagantjärele teha.** Snapshotid, MQA kvaliteediskoor
  ja harvest-ajalugu kogunevad ajas; data.europa.eu MQA näitab kataloogi
  tulemuste ajalugu ("Show History", alates 2020) ja skoor arvutatakse
  iga harvesti pealt. Täna alustades on aasta pärast ajalugu olemas;
  aasta pärast alustades ei ole. Sama meie enda snapshotidega.
  Allikad: data.europa.eu MQA metoodika (uuendatud 2026-11-19),
  EDP 5. aastapäeva ülevaade 2020.
- **Indeks ja lingid vananevad hästi.** Registrikirjed kopeeritakse teistesse
  kataloogidesse (Glama impordib MCP registrist iga tund, PulseMCP palub
  seal avaldada); üks varajane kirje toidab mitut kataloogi korraga ja
  iga koopia on tagasilink. Allikas: blastra.io, 2026-12-29.
- **Reeglid lähevad rangemaks, mitte lõdvemaks.** Näited 2026: MCP org
  namespace nõuab nüüd Owner rolli; github.io domeenid DNS/HTTP tõendist
  välja visatud. Varajane avaldaja on juba sees, hiline täidab uusi nõudeid.
  Allikas: menuagentic.com MCP registry ülevaade, 2026-12-29.

Ootamise kasuks / riskid:
- **MCP register on preview.** Dokumentatsioon hoiatab: "Breaking changes
  or data resets may occur before general availability", käivitati
  2025-09-08, GA kuupäeva ei ole. Kirje võib resetiga kaduda ja tuleb
  uuesti avaldada. Hind on väike: server.json on meil failina olemas.
  Allikad: aiengineeringreview.com 2026-12-06 seis; cartapi.io kontroll
  2026-12-08.
- **Kvaliteet enne kogust.** MQA keskmine kataloogiskoor okt 2026 oli
  4.75/7.5; poolik kirjeldus jääb ajalukku madala skooriga. Seega avaldada
  alles siis, kui kohustuslikud väljad ja lingid on korras — pakett on
  selleks valmis tehtud. Allikas: datacatalogs.begtin.tech MQA analüüs,
  okt 2026 andmed.
- llms.txt üksi leitavust ei too (vt ülal); see on odav lisakiht, mitte tee.

Järeldus: jalga ukse vahele tasub panna nüüd, sest nimi, ajalugu ja
kopeerimine töötavad aja kasuks, ning reeglid karmistuvad. Risk (preview
reset) on odav, sest kogu pakett on failidena meie käes ja uuesti
avaldamine on üks käsk. Kvaliteetne server/API varem on parem samal
põhjusel: esimene versioon saab ajaloo ja tagasilingid, hiline saab
ainult kirje.

## Omaniku klikid avaldamiseks (iga tee eraldi)

1. MCP register: vali namespace (soovitus domeen startupideas.ee, kui DNS
   käes; muidu GitHub org). Kinnita deploy /api/mcp Vercelisse. Siis
   mcp-publisher login + validate + publish (Muse teeb, sina kinnitad
   login akna).
2. ATV: logi andmed.eesti.ee-sse, loo/kinnita organisatsioon, kinnita
   andmestiku kirjeldus ja litsents CC BY 4.0, avalda.
3. data.europa.eu: ainult kui ATV tee ei vii harvestini; kinnita
   kontaktvormi taotluse saatmine.
4. APIs.guru + public-apis: kinnita OpenAPI spec avalik URL ja tasuta
   lugemine; Muse saadab vormi/PR.
5. llms.txt + sitemap: kinnita deploy mõlemale lehele (või ütle "tee ära",
   see on staatiline fail, madal risk).
6. Litsentsi otsus kogu paketile: ettepanek CC BY 4.0 registrile ja
   kataloogile; kinnita või vali muu.
