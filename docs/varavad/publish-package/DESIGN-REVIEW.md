# Väravate MCP disainiarvustus — enne registrisse avaldamist

Kuupäev: 2026-12-29. Omaniku parandus: registrisse veel EI avalda. Ots on elus
https://idee-varavad-eesti1.vercel.app/api/mcp (ainult lugemine, anonüümne),
llms.txt + sitemap mõlemal lehel. Enne avaldamist mõtleme nimed ja funktsioonid
maksimaalselt ideaalseks, sest registrinimi on püsiv ja ümber nimetada ei saa.

## 1. Nimeruum (namespace) — valikud

| Valik | Kuju | Pluss | Miinus |
|---|---|---|---|
| A. Domeen startupideas.ee | `ee.startupideas/varavad` | Püsivam kui GitHubi nimi; tõestus DNS TXT või /.well-known fail; sobib riigi/maakonna aadressiruumidega (ee.startupideas/harjumaa, fi.startupideas/... vajab eraldi domeeni või sama mustri laiendust) | Nõuab DNS ligipääsu startupideas.ee juures |
| B. GitHub organisatsioon | `io.github.maailmaparandus/varavad` | Tõestus GitHubi kontoga, kiire | Nimi seotud GitHubi org nimega; org namespace nõuab Owner rolli ja eraldi login teed |
| C. Domeen linnapea.ee / arvutiministeerium | `ee.linnapea/varavad` | Institutsiooni maine | Väravad on Arvutiministeeriumi/Startupideas asi, mitte linnapea oma; segab brändid |

**Soovitus: A `ee.startupideas/varavad`.** Serveri nimi pärast kaldkriipsu:
`varavad` (eesti sõna, lühike) vs `gates` (inglise, leitavam) vs `data-gates`.
Soovitus jääda `varavad` juurde: kirjeldus inglise keeles teeb leitavuse,
nimi kannab identiteeti. Kui leitavus kaalub üle, `ee.startupideas/data-gates`
on teine valik — otsus enne avaldamist, pärast muuta ei saa.

## 2. Tööriistade nimed — inglise keeles, verb_objekt

Praegu elus: `search_gates`, `get_gate`, `list_access_cards`.
Alternatiivid kaalutud: `find_gates` (otsing on täpsem kui find),
`gate_details` (verb puudub), `access_cards` (verb puudub).
**Soovitus: praegused nimed jäävad.** Inglise nimed, sest teised AI-d ja
kataloogid näitavad tööriistade nimekirja muutmata kujul; eesti kirjeldus
oleks võõrale AI-le takistus. Kirjeldused inglise keeles, andmed ise
eesti/inglise segamini nagu registris.

## 3. Funktsioonide täielikkus — mis on, mis võiks olla

Elus (v0.1.0): search_gates (tekst/riik/masin/anonüümne, limit),
get_gate (täis süvamaatriks), list_access_cards (konto/värav filter).

Kandidaadid enne registrit (igaüks ainult lugemine):
- `compare_gates` (ids[]) — kahe-kolme värava kõrvutus: režiimid, litsents,
  anonüümne, maht, operaator. Kõrge väärtus, odav teha samast andmest.
- `audit_gate` (id) — auditi kokkuvõte: sõrmejälg, ristregistrid, ajalugu,
  mis on kontrollimata. See on audititeenuse näidisliides.
- `discoverability` (id või teema) — kuidas idee/andmestik selle värava kaudu
  leitavaks saab (harvest ahel, registrid). Seob kasutuslehe teadmise MCP-sse.
- `list_countries` / statistika — kataloogi koondarvud ühe kutsega.
- Resources: register.json ja access-cards.json MCP ressurssidena.
- Prompts: "vali värav minu ideele" valmis mall.

**Soovitus: lisada enne avaldamist compare_gates + audit_gate** (need teevad
serverist kataloogi asemel tööriista), discoverability järgmises versioonis.
Iga uus tööriist peab olema ainult lugemine ja töötama ilma võtmeta.

## 4. Versioonimine

- Serveri versioon server.json-is: iga avaldamine uus versioon, vana ei muutu.
  Praegu 0.1.0 mustand; registrisse minek 1.0.0 alles siis, kui tööriistade
  komplekt on otsustatud.
- Andmete versioon vastustes: iga vastus peaks kandma registri kuupäeva
  (checked väljad on olemas; lisada generated kuupäev structuredContent-i).
- Murdev muutus = uus tööriistanimi või uus serverinimi, mitte vaikne muutus.

## 5. Veakujud

Praegu: JSON-RPC vead (-32700 parse, -32601 method), tööriista viga
isError:true + {error, hint}. Parandada enne registrit:
- get_gate tundmatu id: lisa lähimad id soovitused (did-you-mean).
- Tühi otsing: total 0 + hint, mitte viga (juba nii).
- Rate limit 429 + JSON-RPC -32000 (olemas, 60/min IP).
- Kõik vead inglise keeles, hint ütleb järgmise sammu.

## 6. Näited teistele AI-dele (kopeeri ja proovi)

```
POST https://idee-varavad-eesti1.vercel.app/api/mcp
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"minu-ai","version":"1"}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search_gates","arguments":{"country":"EE","machine":"MCP"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"get_gate","arguments":{"id":"ee-andmed-eesti"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"list_access_cards","arguments":{}}}
```

## 7. Otsused omanikule enne avaldamist

1. Nimi: `ee.startupideas/varavad` (soovitus) vs `ee.startupideas/data-gates`
   vs `io.github.maailmaparandus/varavad`.
2. Tööriistad: praegune 3 vs +compare_gates +audit_gate (soovitus).
3. Litsents registrile: CC BY 4.0 ettepanek varasemast paketist, kinnitamata.
4. DNS ligipääs startupideas.ee tõestuseks (TXT kirje või .well-known fail).

Kuni otsusteni: ots töötab, register ootab. Midagi ei ole registrisse saadetud.
