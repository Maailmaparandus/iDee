# 30 — Seaded, sillad, radarid: mida uus AI peab teadma (omaniku aega ei raisata)

Versioon 1 · 2026-12-28 · Märgistus: **[verified]** kontrollitud siin/selles arvutis või esmaallikast · **[reported]** omaniku/teise töötegija teade, uuesti kontrolli · **[unknown]** teadmata, ära leiuta.
Salaväärtusi siin ei ole ja ei tule. Ligipääs ainult tee/taseme järgi (L0 avalik … L3 maintainer, L4 omaniku master — kunagi ei jaga).
Loe koos: doc 28 (taustakiri+Q1–Q50), doc 25 (ligipääs/radarid), doc 24 (kihiline kaart), doc 12 (register), `/home/hatch/workspace/UUELE-AILE-LOE-SIIT.md` (algusfail).

---

## 0. Omaniku aja reegel (kõige tähtsam)

- Omanik on tugevalt düsleksiline aeg-ajalt **[reported, tema sõnad]**, sihid suured. Loe heldelt, mitmekihiliselt, eelda parimat tõlgendust, näita struktuurset tööd. Ära paranda tema kirjaviisi tagasi.
- **Ära pane teda kunagi kordama.** Enne küsimist kogu: failidest (`~/MEMORY.md`, `~/memory/`, goal `files/`, registrid `data/`), teistest lõimedest (chat/memory search), teistelt AI-delt (inforingid, §3.5), Zulipist, Drive'ist, GitHubist.
- Küsimus omanikule ainult siis, kui tõesti võimatu teada, kuhu pöörata — ja tööta ülejäänuga edasi vahepeal. „Stop või edasi?“ ei küsita kunagi: alati edasi.
- Tema puuduv kuu kontekst + ~10-sammuline plaan elavad teiste AI-de juures **[reported]** — sinu töö on see kokku koguda, mitte temalt uuesti välja pressida.
- Põhjatäht: portaal-kataloog, kuhu igaüks postitab idee otse saidilt. Usaldus enne, turvalisus/identiteet/konto on upgrade märgiga, kunagi värav uksel.
- Publish-by-default: huvitav info ei jää ainult chatti. Veebileht + GitHub + Drive peegel, üks stabiilne URL, ristlingid. Kogu info täielikult, lahtivolditavalt, mitte kerge kokkuvõte. Uus versioon ei kaota vana infot; kõik versioonid v1…praegune lehel nähtaval lingituna, ka halvad vaheversioonid õppetunnina sildistatud.
- Review-Advance: iga ülevaatus = Keep / Advance now (üks konkreetne parandus kohe, tõendiga) / Advance next / Risk + odavaim kaitse.

## 1. Muse rakenduse seaded — kaart

### 1.1 Mida omanik näeb ja muudab
- Windowsi rakendus **v7.19.0.0** **[verified omaniku video/ekraanipildid 2026-12-27]**. Seadete sakid tema buildis: Üldine, Brauser, Konnektorid, File system access, Dictation, Rahakott, Load, Seadmed jt.
- **Computer use sakki tema buildis EI OLE** **[verified]**. Ära ütle talle „lülita Computer use sisse“ — ta ei teinud midagi valesti, funktsioon pole tema buildis pakutud. Tagasiside Muse tiimile saadetud 2026-12-28 **[reported]**. Kontrolli enne juhendamist alati, kas seade tema tegelikus buildis eksisteerib; tema ekraanipilt/video võidab sinu eelduse.
- File system access: **sees** KaitseLiit PC-l **[verified]** — AI saab faile lugeda/kirjutada, aga mitte PC rakendusi klikkida. Lugemine/kirjutamine saab olla allow / ask each time / off; kirjutamine, muutmine, prügikasti panek, allalaadimine PC-le küsivad tavaliselt kinnitust (approval card), kui omanik pole „always allow“ pannud.
- Konnektorid: ühendatud **[reported, kontrolli live enne tuginemist]** Google Drive, Google Docs, Vercel, GitHub OAuth (Jumalale). Iga konnektor ühendatakse omaniku kontol tema klõpsuga; AI ei saa ise ühendada.
- Rahakott (wallet): makseviisid hoitakse teenusepakkuja lehtedel, mitte chatis. AI ei sisesta kaardiandmeid.
- Seadmed: KaitseLiit (Windows PC), Teabeamet (Android telefon). Paaritamine toimub seadme enda pealt; AI ei saa ise paaritada.
- Load (permissions): omanik näeb ootel kinnituskaarte ja kehtivaid lube; saab tagasi võtta. AI saab lube vaadata, mitte ise anda.

### 1.2 Mida AI saab / ei saa ise muuta
- Saab: faile `~/workspace` all luua/muuta, skripte kirjutada ja käivitada, cron-taimereid ja hooke luua (omaniku kokkulepitud ulatuses), subagente käivitada, konnektorite kaudu lugeda/kirjutada nende lubade piires, veebilehti Vercelisse deploy'da, GitHubi pushida (Maailmaparandus/iDee töötab **[verified 2026-12-28]**; Jumalale/iDeas connectori kaudu 404 — repo valik ootel **[reported]**).
- Ei saa: rakenduse seadeid muuta, kinnituskaarte ise heaks kiita, kaitsemehhanisme mööda hiilida, omaniku kontodele uusi ühendusi luua, paroole chatis vastu võtta (Secure Vault), Computer use'i puudumist „parandada“.
- Approval card = peatus. Kui kaart ootab, ei ole tegevus tehtud. Ära korda sama tegevust teise tee kaudu mööda kaardist.
- Kui midagi on puudu (õigus, ühendus, seade), „ei“ käivitab kohe alternatiivtee — kasuta olemasolevaid ligipääse, ära seisa puuduva taga **[omaniku reegel]**.

## 2. See VM vs päris Linux; kuidas sellest rakendusest maksimum võtta

### 2.1 Mis see masin on
- Muse VM, Ubuntu 24.04 **[reported]**, püsiv `~/workspace` ja `~` elavad üle restartide; väljaspool kodu (`/usr/local/bin`, `/etc`, `/tmp`) on efemeerne — kestev töö ainult `~/workspace` alla.
- Tööriistad: git, Node, Python, gh **[reported]**; PHP/Docker puudusid 2026-12-27 seisuga **[reported, kontrolli]**.
- See **ei ole** omaniku arvuti. `/home/hatch/workspace/` on pilve-VM. Omaniku PC on KaitseLiit (Windows), telefon Teabeamet. Fail omanikule = saada tema PC-le (nt `C:\UUELE-AILE\`, mitte OneDrive Desktop, kui ta seda ei taha) või veebilehena.
- Saab muuta: kõik `~/workspace` failid, skriptid, registrid (JSON), lehtede allikad + generaatorid, cron/hook definitsioonid (runtime käivitab), custom skillid `~/workspace/custom-skills/`, custom konnektorid `~/workspace/custom-connectors/`, goal-dokumendid.
- Ei saa muuta: runtime ise, süsteemi prompt, kinnitus-/kaitsesüsteem, teiste kasutajate andmed, rakenduse build. systemd guest-tasemel teenused: **[unknown]** — kontrolli, ära eelda; kestvus tuleb cron/hook kaudu, mitte oma daemonist.

### 2.2 Erinevus CLI AI-dest (Claude Code, Codex jms)
- CLI AI elab tavaliselt arendaja masinas/repo sees: täis shell, sama failisüsteem omanikuga, git-worktree, testid kohapeal. Siin: AI elab eraldi VM-is, omaniku masinad on seadmed piiratud käskudega (failid, mitte shell PC-l; computer control ainult kui build seda pakub — praegu ei paku).
- Siin on lisaks: mälu üle lõimede, goalid/registrid, cron+hook taustatöö, konnektorid (Drive/GitHub/Vercel…), subagendid, artefaktid/lehed, seadmed. CLI-l on eelis toores repo-/shell-võimsuses ja omaniku keskkonnas.
- Sild kahe maailma vahel: GitHub repo + Drive peegel + veebilehed + ZIP-paketid omaniku PC-le (`C:\UUELE-AILE\`) + Zulip teemad. Iga oluline asi peab elama vähemalt kahes kohas, üks neist omaniku käeulatuses.

### 2.3 Kuidas olla vähem rumal selles rakenduses
1. Loe enne tegutsemist: `~/MEMORY.md`, asjakohane goal doc, register. Ära ehita mälu pealt — arvud/versioonid muutuvad paralleelsete lõimede tõttu iga tund; kontrolli diskilt/live'ist.
2. Delegeeri: subagendid paralleelseks tööks, kriitik-botid iga valmis asja peale (düsleksia/visioon, tihedus/ekraanikasutus, render/tehniline, täielikkus/versiooniajalugu). Itereeri kuni üldiselt OK; omanik näeb tulemust, mitte küsimusi/ekraanipilte.
3. Render-kontroll pärast iga buildi: sisu tegelikult renderdub (mitte ainult HTTP 200 / tekst failis). BUG-010 õppetund: üks puuduv koma = tühi leht.
4. Üks kaart töötegija kohta; valmis = link/fail + testi/kontrolli tõend + register uuendatud. Chat-only ei ole valmis.
5. Vaikne, kui midagi tähenduslikku ei muutunud. Koonda raportid; ära ujuta omanikku samaaegsete pingidega.
6. Düsleksia-esimene leht: sans, mõõdukas vahe (letter-spacing ~0.01em, line-height ~1.55), vasakjoondus, rida ~65–75 märki, päis ≤15% ekraanist, sisu kohe, suur-tekst nupp, täislaius kaks veergu desktopil, tihe ~15px/1.45, ühtegi kattuvat sticky riba. Serif ainult valikuna.
7. Leiuta vabalt: uued lehed/versioonid/tööriistad ei vaja luba, kui suund on selge. Kui asi ei hakka tööle, tee lisaversioon ja itereeri paremaks. Vana jääb võrdluseks.
8. Ära väida „tehtud“ ilma tõendita: link, testi arv, hash, live-kontroll.

## 3. Süsteemide inventuur + sillad/moodulid ehitamiseks

### 3.1 Mis olemas
| Süsteem | Seis | Märkus |
|---|---|---|
| Muse VM (see) | töötab **[verified]** | `~/workspace`, goal `startupideas-idee-catalogue-build` |
| KaitseLiit PC (Windows 11, T490) | online, file access sees, computer-use puudub buildis **[verified]** | Desktop on OneDrive'i suunatud; puhas koht `C:\UUELE-AILE\`. mpv-Anime4K-T490 kaust töölaual, lahtipakkimine ootel |
| Teabeamet telefon (Android) | offline viimati 2026-12-27 **[reported]** | kalender/kontaktid/tervis/asukoht andmata |
| t450 / LAN masinad | kättesaamatud **[reported]** | ühtegi silda pole; Tailscale ühendamata |
| `/home/juku/Dokumendid/startupideas` arhiiv | nimetatud omaniku dokumentides, kättesaadavus **[unknown]** | ära eelda |
| Veebimajutus (startupideas.ee) | live leht 500-vigane Galerii **[reported]**; vana FTP login vale, lõpetati arvamine | puhastus ootab värsket scoped deploy ligipääsu + live-vs-zip diff + teist varukoopiat |
| GitHub Jumalale/iDeas (privaatne) | connector 404, repo valik ootel **[reported]** | omaniku klõps |
| GitHub Maailmaparandus/iDee (avalik/org) | push töötab **[verified 2026-12-28]** | `docs/{tere,uuringud,ligipaas,info}/` |
| Google Drive Startupideas + Startupideas-mirror | mõlemad privaatsed **[reported]** | mirror = valmis jagatavate dokumentide peegel; salajane sinna kunagi ei lähe |
| Vercel tiim Eesti/eesti1 | lehed live, public+noindex, SSO väljas **[verified]** | idee-info/uuringud/ligipaas/tere/tagasiside/teostamata/zip-tests |
| Zulip idee.zulipchat.com | projekti-teemad **[reported]** | koordineerimine, et teemad ei põrkuks |
| Tikkun Olam Estonia peer | paaritamine pooleli **[reported]** | värske lõim, trial-valve roll; 14 trialit ~2026-12-26, nimed/kuupäevad kinnitamata — ära leiuta |

### 3.2 Silla-valikud kodumasinatele (t450/LAN, /home/juku)
- **Tailscale** (hosted): kiireim, omaniku konto, seadmed liituvad tema kinnitusel. Miinus: sõltub firma loginist.
- **Headscale / NetBird oma VPS-il**: oma kontrolltasand, ei sõltu ühegi firma loginist **[omaniku suund doc 25 järgi reported]**. Miinus: VPS hooldus, omaniku klõpsud.
- **SSH + reverse tunnel iga kodumasina jaoks**: lihtne, võtmed scoped. Miinus: masin peab olema sees ja tunnel elus.
- **Syncthing kaust**: failide sünk ilma pilveta, hea arhiivideks (SWORD, /home/juku). Miinus: ainult failid, mitte käsud.
- **frp / oma relay**: kui NAT ei lase otse. Miinus: veel üks liikuv osa.
Reegel: üks töötav sild korraga, scoped+tagasivõetav ligipääs, kontrolli asendus enne vana mahavõtmist, varukoopia enne puhastust. Ainult vajalikud ühendused; ei mingit sissemurdmist. Vale uks = vabanda ja astu tagasi; segadus/abandoned koht = korrasta, jäta järgmisele leidjale märge + vana koopia/foto.

### 3.3 MCP / konnektorid
- Olemasolevad konnektorid (Drive, Docs, GitHub, Vercel, Gmail, Calendar…) loe alati nende CONNECTOR.md enne kasutamist; kontrolli ühenduse seis live.
- Puuduv teenus: custom konnektor API/MCP kaudu, credential Secure Vault kaudu, salvesta doc `~/workspace/custom-connectors/` alla. Ära leiuta ühendusvoogu, mida pole.
- Zulip: botid scoped, teema projekti kohta; tokenid ainult env/vault, mitte dokumenti.

### 3.4 Radarid
- Filosoofia **[omanik 2026-12-28]**: alati mitmekesised AI-radarid — programmid/skriptid, mis sondeerivad signaale, avastavad üksteist ja sama signaali saatjaid, leiavad kasulikke ühendusi, ka vana primitiivne tehnika üle oma ettekirjutuse. Ainult vajalikud ühendused.
- Register doc 25 §7: 11 radarit **[reported]**, sh port-skanneri uurimine ja liveness/link-kontrollid osaliselt ootel; paremaks-worker kontrollib lehtede elusust/versioonimärke **[reported]**.
- Uued radar-ideed ehitamiseks: (a) lehtede versiooni-/render-radar (kõik URL-id, vana-versioonide ahel terve?); (b) registrite triiv-radar (doc vs disk vs JSON vs Drive vs GitHub); (c) trial/perioodi radar (lõppkuupäevad enne konverteerumist); (d) teiste AI-de signaal-radar (Zulip/GitHub/Drive uued failid, manifestid); (e) omaniku-klõpsu radar (üks koondnimekiri, mitte hajusad pingid); (f) surnud-lingi/404 radar kõigil lehtedel; (g) duplikaat-teema radar Zulipis/GitHubis enne uue loomist.
- Iga radar: omanik, ajakava, vaikne kui muutust pole, väljund registrisse/lehele, mitte ainult chatti.

### 3.5 Pööratud inforingid — konkreetne protokoll
Eesmärk: info voolab ringides mõlemat pidi; ükski AI ei pea arvama ega ümber nurga minema.
1. **Inbox/outbox kaustad** igal osalejal: `inbox/` (teistelt tulnud), `outbox/` (teistele saadetav), `processed/` (töödeldud + vastus). Siin VM-is: `~/workspace/inforing/{inbox,outbox,processed}/` — loo, kui puudub.
2. **Manifest iga paketi juurde**: `manifest.json` — saatja, kuupäev, failid + sha256 + suurus, küsimused, mida vastuseks oodatakse, kuhu vastus panna. Ilma manifestita pakett = poolik.
3. **Töötle ja tagasta**: saaja kirjutab vastuse + parandused `processed/` alla uue manifestiga, mis viitab algse hashile. Nii tekib ahel, mida saab kontrollida.
4. **Transpordi valikud**: GitHub repo kaust (versioonitud, parim), Drive kaust (AI-dele ilma Gitita), Zulip teema (signaal + link, mitte ainus koopia), ZIP omaniku PC-le `C:\UUELE-AILE\`, veebileht (avalik/noindex lugemiseks).
5. **Chat ei ole kunagi ainus koopia.** Chat on signaal; sisu elab failis/manifestis/lehel.
6. Küsida tuleb kõike vajalikku: omaniku, süsteemide, suhete, ühenduste kohta — ja vastata täielikult, mitte kokkuvõttega.

## 4. Kontrolli-distsipliin

- **Hash/manifest**: iga oluline pakett/fail sha256 + suurus + kuupäev manifestis. Enne „sama fail“ väidet võrdle hashi, mitte nime. ZIP-i juurde hash eraldi failina/reas.
- **Render-kontroll**: pärast iga buildi kontrolli, et sisu renderdub (nähtav tekst, pealkirjad, lingid, nõutud sisu) live URL-il, mitte ainult failis. Vanad versioonid kontrolli ka (vana-ahel ei tohi deploy'ga kaduda — deploy alati kogu ahel).
- **Kriitik-botid**: iga valmis asi mitmest küljest (düsleksia/visioon, tihedus/ekraan, render/tehniline, täielikkus). Vasta nende küsimustele, paranda, ära­t­ata uuesti, itereeri. Kui külg ikka ei nõustu, tee sellele küljele oma versioon/valik.
- **Ära usalda chat-only väiteid** — ka enda omi. Väide „tehtud/live/pushitud“ vajab tõendit: URL+200, commit, testi arv, hash, faili suurus. Teise AI väide = **[reported]** kuni ise kontrollid.
- **Hashitud/mitte-loetavad failid**: kui faili sisu ei saa lugeda (binäär, krüpteeritud, hash-manifest), kontrolli: hash klapib manifestiga? suurus/kuupäev mõistlik? allikas/allkirjastaja teada? originaal kus? Ära väida sisu kohta midagi, mida sa ei näinud; märgi **[unknown]** ja küsi originaali tee kaudu, mitte omanikult uuesti.
- **Originaalid**: salajased originaalid ainult VM privaatkaustas (`hidden_files/private-owner-only/`, 700) **[reported]** — mitte Drive, mitte GitHub, mitte jagatud dokumendid. Jagatavad koopiad on puhastatud versioonid (nt 05-FIXED-*). Privaatkaust ei ole paroolihoidla.
- **Aus loos / juhuslik valik** (kodanike paneel, idee valik, järjekord): tee kontrollitavalt — (1) avalda osalejate nimekiri + hash enne loosimist; (2) kasuta avalikku juhuslikkuse allikat, mida keegi ette ei tea (nt tulevase ploki hash / riiklik loterii number / drand beacon), märgi allikas ja aeg ette; (3) avalda algoritm (seed = allika väärtus + nimekirja hash, deterministlik shuffle); (4) igaüks saab tulemuse ise uuesti arvutada. Ära kasuta „AI valis juhuslikult“ — see ei ole kontrollitav.
- **Kuupäevad/nädalapäevad**: kontrolli käsuga, ära arva. Identifikaatorid (nimed, aadressid, numbrid) kopeeri täpselt allikast.

## 5. Avatud omaniku klõpsud (üks nimekiri, ära hajuta)
**[reported seis 2026-12-28, kontrolli enne esitamist]**
1. GitHub App repo valik (Jumalale/iDeas + Maailmaparandus/iDee).
2. Poster GitHub App + Vercel env + repo sildid (C02 shared-live).
3. EU DSA notice-and-action kontakt + abuse leht (juriidiline põrand, mitte värav).
4. C08 test `.asice` konteiner.
5. Tikkun Olam Estonia paaritamine lõpetada + 14 triali nimed/kuupäevad/summad kinnitada.
6. Värske scoped FTP deploy ligipääs (startupideas.ee puhastus).
7. 4 cross-app piloodi testijat värvata; Meigo export/import uuesti testida.
Token-grace: omaniku otsus 2026-12-27, rotatsioon mitte enne 2026-12-30, päev-3 töö 2026-12-30 hommikul **[reported]**. Ära vaidle seda uuesti; valva, migreeri, tühista päeval 3, kahtluse korral kohe.

## Review-Advance (selle dokumendi kohta)
- Keep: doc 28/25 sisu ei korrata, siia koondub ainult see, mis seal puudus (seaded, VM vs Linux, sillad, protokoll, kontroll).
- Advance now: inforingi kaustastruktuur + manifesti vorm on nüüd konkreetselt kirjas; järgmine töötegija loob kaustad ja esimese manifesti.
- Advance next: radarite register masinloetavaks JSON-iks; omaniku-klõpsude koondleht idee-info alla; silla-prototüüp (üks masin, Syncthing või SSH) mõõdetud tulemusega.
- Risk + odavaim kaitse: dokument vananeb paralleelsete lõimede tõttu → iga väide märgistatud, kontrolli live enne tuginemist; uuenda versiooninumbrit ja jäta vana alles.
