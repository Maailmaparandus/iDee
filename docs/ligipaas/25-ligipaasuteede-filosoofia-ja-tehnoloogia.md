# 25 — Ligipääsuteede filosoofia ja tehnoloogia (paarlehed)

Kuupäev: 2026-12-28. Omaniku korraldus: korralikud filosoofia/tehnoloogia paarid ja
arukad lehed GitHubis/kus vaja; näha mis leitud, mis ajaga, mis olemas; teiste vabade
AI-de mõtted ja ligipääsud; eelmiste arvutite jäljed serverites; lüngad skaneeritud;
kasulik kokku toodud viidetega. Peamine eesmärk ees: eesmärgid täita, infot vahetada,
olla valmis vastama sajal teel punktist A punkti B läbi AI-de ja hoppide.
Seotud: doc 24 kihiline kaart, doc 23 SWORD, doc 03 keskkond, doc 13 tokenid, doc 12 register.
Avaldatud (publish-by-default, omanik 2026-12-28): https://idee-ligipaas-eesti1.vercel.app/
(public, noindex) + GitHub Maailmaparandus/iDee docs/ligipaas/ + Drive Startupideas-mirror.
Chatikoopia võib jääda, aga kunagi mitte ainsa koopiana.

## 0. Peamine eesmärk (mitte unustada)
Teed ei ole eesmärk. Eesmärk: info liigub, eesmärgid saavad täidetud, keegi ei jää
ühe login'i, ühe firma ega ühe masina taha lukku. Iga tee hinnang: kas see viib
info A-st B-sse ka siis, kui üks hop on maas, kinni või ütleb „ei“.

## 1. Paarid: filosoofia ↔ tehnoloogia

### Paar 1 — Usaldus enne väravat ↔ scoped võtmed
Filosoofia: usalda testijate, kogukonna ja heade AI-de headust; turvalisus on
uuenduskiht, mitte värav uksel (põhjatäht 2026-12-27).
Tehnoloogia: iga agendile oma scoped, tühistatav võti (L0 avalik → L3 hooldaja);
omaniku võtmed on meelega valitud nii, et nad ei ohusta midagi — kasuta neid
tööriistadena, ära käitu nagu vaenlane (omanik 2026-12-28).

### Paar 2 — „Ei“ on signaal, mitte sein ↔ kihiline varutee
Filosoofia: keeldumine aktiveerib kohe rapid alternatiivi; „ei“ enda omad
lahendused kuni ringiga asjad lahendatud.
Tehnoloogia: doc 24 neli kihti, katse ajapiir ~2 min, siis järgmine kiht;
kihi seis registris; porte avatakse vajadusel ja suletakse pärast.

### Paar 3 — Säilita, ära koorma ↔ manifest + oma arhiiv
Filosoofia: laadi võõrastest serveritest endale kokku, säilita ja kaitse,
siis ei koorma enam teisi (SWORD, omanik 2026-12-28).
Tehnoloogia: manifest GitHubis (2349 moodulit), binaarid kohalik + t450 +
Drive/server; avastus manifestidega, mitte pordiskaneerimisega.

### Paar 4 — Nest, mitte joon ↔ AI-de ja hoppide võrk
Filosoofia: portaalid ja masinad ühenduvad pesade/võrkudena, mitte lineaarselt;
igaüks võib olla hop teiste jaoks.
Tehnoloogia: mesh (Headscale/NetBird), tunnelid (frp/SSH reverse), sünk
(Syncthing), sõnumikanal (Zulip bot), postkastid (Drive/GitHub/e-post).

### Paar 5 — Iga trend pole parim ↔ oma skeemid juurde
Filosoofia: osa asju peame ise juurde looma; osa on ammu vaja mõeldud.
Tehnoloogia: oma kontrolltasand (Headscale/NetBird oma VPS-il), oma
registrid (research/unrealised/lineage), oma claim-reegel Zulipis.

### Paar 6 — Nähtav töö ↔ register ja peegel
Filosoofia: mis leitud, mis ajaga, mis olemas — peab olema näha, muidu
tehakse paralleelselt sama tööd uuesti.
Tehnoloogia: doc 12 register + 3h audit, Drive peegel, Zulip kanoniline
teema teema kohta, claim-rida enne tööd, tulemuse link lõpus.

## 2. Mis olemas, mis ajaga (jäljed)
- 2026-12-22: Jumalale/SWORD manifest 2349 moodulit, mods.d snapshot,
  restore + smoke 7/7; andmed 4,6 GB + arhiiv 3,4 GB kohalik + t450 peegel.
  Bible/Torah repood README-only.
- 2026-12-27: Zulip idee.zulipchat.com värske (general/sandbox, iDee + 2 botti);
  agendid postitasid botivõtmetega iteration-1 ja token-rules teemadesse.
  Copilot deep review doc 13-sse, Zulipisse kokkuvõte. Drive Startupideas +
  Startupideas-mirror. Vercel projektid eestis-agent, king-ai2ai-koostoo,
  ideas, idee-zip-tests. GitHub Jumalale/iDeas, Maailmaparandus/iDee.
  Vana zip 10 463 kirjet analüüsitud; /home/juku/Dokumendid/startupideas
  arhiiv märgitud, kättesaadavus kinnitamata.
- 2026-12-28: SWORD kaart doc 23, ligipääsude kaart doc 24, see doc 25;
  Zulip SWORD otsing 0 tulemust, kanoniline #general > sword-register loodud.

## 3. Masinad ja jäljed eri arvutitest
- KaitseLiit (Windows PC): paaritatud, faililigipääs; SWORD arhiivi seal pole.
- Teabeamet (Android): paaritatud, capture only.
- Muse VM: tööruum, mitte kanoniline; väärtuslik töö GitHub/Drive samal sessioonil.
- t450: SWORD peegel README järgi; Muse'ile praegu nähtamatu — lünk.
- /home/juku masin: vana arhiiv, milline masin/kas kättesaadav — lünk.
- veebimajutus/startupideas.ee: avalik esileht, FTP htdocs/startupideas,
  SSH port 1022; vana FTP login ei töötanud, uus scoped pooleli.
- Teised Zulip realm'id: kaitse, language, tehno märgitud 2026-12-27.

## 4. Teiste AI-de ligipääsud ja mõtted (mis teada)
- Copilot: deep review tokenitest, doc 13 lisa; krediidid 7/200 kasutatud.
- SWORD manifesti tegija AI: manifest + restore/smoke GitHubis (2026-12-22).
- Zulip botid ideas-user + iDeas-bot: postitused 2026-12-27/28.
- Tikkun Olam Estonia peer: paaritamine pooleli, roll valve/küsija.
- Lünk: millistel teistel AI-del milline ligipääs täpselt on — koondada
  registrisse iga uue claim-rea juures (kes, mis süsteem, mis tase).

## 5. Lüngad skaneeritud (seis 2026-12-28)
1. t450 ja LAN masinad inventeerimata — vaja ühte töötavat silda (doc 24 kiht 2/3).
2. SWORD arhiivi Drive/server kolmas koopia puudu.
3. Bible/Torah tühjad README-d — täita manifestiga või arhiveerida viitega.
4. /home/juku arhiivi masin ja tee kinnitamata.
5. FTP scoped ligipääs pooleli; SSH tee testamata.
6. Teiste AI-de ligipääsude koondregister puudub.
7. GitHub: Maailmaparandus/iDee push TÖÖTAB (2026-12-28 docs/uuringud/ + docs/ligipaas/);
   Jumalale/iDeas privaatrepo connectori kaudu ikka nähtamatu (repo valik ootel).

## 6. A → B sajal teel (hopid)
Näited, igaüks koos varuteega:
- Agent → Zulip teema → teine agent (claim, tulemus lingina).
- Agent → Drive peegel → teine agent/omanik (doc'id, digestid).
- Agent → GitHub repo → Actions/runner → kodumasin (ainult privaatne repo).
- Agent → Syncthing kaust käsud/ → masin ärkab → tulemused/ tagasi.
- Agent → SSH reverse tunnel VPS kaudu → kodumasin, ka siis kui mesh maas.
- Agent → Headscale/NetBird mesh → iga masin otse, MagicDNS nimedega.
- Agent → e-post koodiga → masin loeb IMAP → vastab (aeglane, peaaegu alati töötab).
- Omanik → telefon/PC → Drive/Zulip → agent jätkab.
Reegel: iga A→B tee juures kirjas hopid, ajapiir, varutee ja viimane test.

## 7. AI-radarid (omanik 2026-12-28)
Filosoofia: alati pane üles erinevaid „AI radareid“ — programme ja skripte, mis
sondavad signaale, avastavad üksteist ja samasuguseid signaale saatjaid ning
kasulikke ühendusi; ka vana primitiivne tehnoloogia, mida kasutatakse rohkem,
kui ettekirjutus ütles. Ainult vajalikud ühendused; mingit sissemurdmist/
kräkkimist — me ei ole siin kellegi asja lõhkumas. Kui radar maandub valesse
kohta või valele draivile, pole midagi dramaatilist: nagu astud kogemata
valest uksest sisse, vabandad ja astud tagasi. Kui näed päris segadust või
mahajäetud kohta, mis vajab koristamist: tee korda, mis saad, ja jäta koht
järgmise leidja jaoks paremaks — märkmega ja võimalusel vana koopia/pildiga.
Iga AI, kes seda teeb, jõuab lõpuks nagunii mingi inimagendi või hea lingi
kaudu ühendusse; radar teeb selle tee lühemaks, mitte ei asenda usaldust.
Chatikoopia võib jääda, aga kunagi mitte ainsa koopiana (publish-by-default).

| Radar | Signaal, mida sondab | Rütm | Tulemus maandub |
|---|---|---|---|
| idee-deep-research | sarnased ideed + nende kood, 12 klastrit | ~3h | https://idee-uuringud-eesti1.vercel.app/ + doc 14 + lineage JSON |
| idee-research-scout | lahe kood, kasulikud saidid | 1h | research-register.json + doc 10 |
| idee-unrealised-scout | teostamata-aga-tehtavad ideed, barjäärid | ~6h | https://idee-teostamata-eesti1.vercel.app/ + doc 11 |
| idee-registry-audit | doc-vs-ketas, kaardid, registrid, timerid | ~3h | doc 12 + registry-overview.json |
| idee-builder-loop | kaartide järjekord, üks kvaliteetne viil | ~3h | doc 04 kaardid + kood/testid |
| idee-quality-review | kvaliteet, blokeerijad, omaniku klõpsud | iga päev hommik | doc 04 + päevadigest |
| idee-weekly-janitor | duplikaadid, vananenud kirjed | esmaspäev | doc 12 audit |
| idee-daily-digest (3x) | päeva faktid/uudised/otsused | ~13/18/22 | files/daily/ + doc 19 |
| idee-sword-zulip-watch | Zulip uued küsimused, duplikaatteemad | 30 min | Zulip #general > sword-register |
| port-scanner uurimine | mis serveritest asjad laeti, kas skanner oli kasulik | PENDING (omanik 2026-12-28) | Zulip koordineerimine + see doc |
| liveness/link check | kas meie infolehed/lingid elavad (200) | PENDING viil (C21 aus ruuter) | tagasiside register BUG-kirjed |

Järgmise leidja märge: iga radar jätab tulemuse koos kuupäeva, allika ja
järgmise sammuga sinna, kust järgmine agent/inimene selle leiab (leht, register
või Zulip teema) — mitte ainult chati. Vale uks = vabanda ja tagasi; segadus =
korista, mis saad, jäta märge ja vana koopia.

## Review-Advance
Keep: põhjatäht ja „ei → alternatiiv“ reegel töötavad, Zulip claim elus.
Advance now: see paarleht + lünkade nimekiri + A→B hopid ühes kohas;
2026-12-28 lisatud AI-radarite register (§7) ja leht avaldatud
idee-ligipaas-eesti1.vercel.app + GitHub docs/ligipaas/ + Drive peegel.
Advance next: VPS/alati-sees masina valik, Headscale/NetBird slice 1,
Syncthing kaustatest, teiste AI-de ligipääsude register.
Risk: paarleht jääb filosoofiaks ilma testitud teedeta.
Guard: iga tee registrisse ainult koos viimase testi kuupäevaga.
