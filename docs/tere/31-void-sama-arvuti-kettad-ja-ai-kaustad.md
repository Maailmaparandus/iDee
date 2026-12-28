# 31 — Void on SAMA arvuti: kettad, AI-kaustad ja inforing

Kuupäev: 2026-12-28. Omaniku parandus + read-only uurimine KaitseLiit Windowsi poolt (device files.*).
Märgistus: [verified] = nähtud selles uurimises · [reported] = omanik/teine AI/fail ütleb · [unknown] = ei tea.

## 0. Põhitõde

- [reported, omanik 2026-12-28] **Void Linux on sama arvuti peal mis KaitseLiit Windows** — dual boot / samad kettad. Peamine süsteem on Void, Windows on lisaks (cache/abi). Varem kirjutatud „Void on eraldi masin, ligipääsu pole" oli vale.
- [reported] Voidi on mitu / mitu installi või partitsiooni võib olla; täpne arv [unknown] Windowsi poolt.
- [verified] Windows näeb kettaid C:, D:, E:. F: ja G: ei eksisteeri praegu (not_found).
- [verified] Windows ei loe ext4 partitsioone natiivselt. Seega Voidi enda failisüsteem ei ole Windowsi poolt otse nähtav; nähtav on see, mis on NTFS vahetusaladel või varukoopiatena NTFS peale pandud. Aus piir, mitte „ligipääsu pole üldse".

## 1. Kettad Windowsi poolt [verified 2026-12-28]

### C: — praegune Windows
- `C:\README-SEAGATE-LINUX.txt` (2119 B, 2026-12-26) — Pi Linuxist kirjutatud juhend: Seagate 4T USB NTFS on dirty, Fast Startup välja, restart, chkdsk, shrink, ext4 plaan, boot tagasi Voidi. Tõend, et Linuxi pool kirjutab NTFS vahetusalale ja annab Windowsile ülesandeid — inforing juba töötab käsitsi.
- `C:\UUELE-AILE\` — meie pakett (LOE-SIIT, zipid v1/v2, doc 02 koopia) + nüüd ring-kaustad (jaotis 4).
- `C:\Users\margu\OneDrive\Desktop\void-live-x86_64-musl-20250202-base.iso` (~1,06 GB) — Voidi installi ISO, musl variant. Desktop on OneDrive'i suunatud (Windowsi vaikeseade).

### D: — vana Windows + varundus
- Vana Windowsi install (`D:\Windows`, `D:\Users\KaitseLiit`, Program Files, Boot, ESD, `$WINDOWS.~BT`) — [reported] vana süsteem, mitte praegune.
- `D:\ai-backups\` — 8 git bundle'it `ai-register-20261113..20261125` (7,8–16,9 MB) igaühel `.sha256` kõrval. Viimane 2026-11-25. Hea: hashiga varundus. Puudus: üle kuu vana, automaatika nähtavalt seiskunud.
- `D:\backup\`, `D:\Documents\kaitseliit_memorycopy\`, Windows 11 ISO (8,9 GB).

### E: — suur andme-/vahetusketas, AI-de jäljed kõige tihedamad
- `E:\ai-notes\` (6 faili): MANIFEST, OTHER-SIDE-LINK, LOCAL-LLM-IDENTITY, PI-REPORT-2026-11-19, ai-clis-themes-keys-research, FIRST-TIME-LOGINS (ei avatud — tõenäoliselt sisselogimisinfo, väärtusi ei loeta ega kopeerita).
- `E:\_backup\v1..v5\` + `bible_v1` — viis varukoopia-põlvkonda (2026-11-23). `v5\ai-register\` on suur: 162 kirjet ülemisel tasemel (mailbox inbox/outbox/shared/archive, agent-comms, ai-collab, ai-queue, council-live, diagnostics, health-checks, registrid HTML/JSON/SQLite, AI-START-HERE, GOAL-FOR-OTHER-AI, important-data-locations, INTERLINKS + palju .bak versioone).
- `E:\OLLAMA\`, `E:\v24.22.1\` (Node + openclaw), ventoy zip, SP_UFD_U3 (vana USB sisu: Dokumendid/linux, startupideas vanad versioonid phaseC jm).
- Otsingud (bounded, timeout ~52k skaneeritud E: peal): *void* 226 tabamust (enamasti _backup v1–v5 sees: Void-tech, Void-install, v5-beam-void-dev, voidmar-wake jsonid, mailbox kirjad), *startupideas* 5 tabamust SP_UFD_U3 all. Otsingud on osalised (partial/timeout), mitte täielik inventuur.

## 2. Mida teised AI-d juba ehitanud on [reported failidest, seis 2026-11]

- Voidi hostinimi `void-mar`, kasutaja `kaitse`, runit, ~23 GB RAM (GOAL-FOR-OTHER-AI, 2026-11-20).
- Kohalikud AI-d: Ollama mudelid, Hermes, Pi 1.5.2, OpenCode, DeepSeek jm; mailbox `~/ai-register/mailbox/`, relay/MQTT kohalikud teenused, ai-queue localhost.
- OTHER-SIDE-LINK (2026-10-24): CachyOS host + Void eraldi partitsioonil `/dev/nvme0n1p8` ext4 label VOID_ROOT, mount `/mnt/void`, peegeldatud ai-notes. NB: see kirjeldab oktoobri seisu ja CachyOSi; praegune põhisüsteem omaniku sõnul Void, Windows sama masina peal. Partitsioonikaart võib olla muutunud — [unknown] praegune täpne paigutus.
- Aus enesehinnang GOAL-failis: palju dokumente/registreid, vähe töötavat tarkvara; AI-de omavaheline sõnumivahetus ei olnud otsast lõpuni tõendatud; mitu AI-d samu faile redigeerides tekitasid konflikte; .bak paljundus on nähtav ka E: peal (important-data-locations 8+ .bak).
- Hea: manifestid, sha256 varundused, mailbox inbox/outbox/shared struktuur, append-only töölod, identiteedi/aususe reeglid kohalikule mudelile, „ära sünkrooni saladusi OS-ide vahel" põhimõte ai-notes'is.
- Vead/riskid: varundus seiskunud 2026-11-25; ai-notes manifest loetleb faile, mida kaustas ei ole (journals, scripts, STATUS — need elavad ilmselt ainult Voidi ext4 peal); FIRST-TIME-LOGINS ja licensekey.txt E: juures — sisselogimis-/võtmeinfo NTFS vahetuskettal on risk, väärtusi siin ei korrata; OneDrive Desktop sünkroniseerib ISO ja faile pilve.

## 3. Kuidas Muse Voidis jookseb

1. **Brauser kohe**: muse.ai Voidi brauseris, installi pole vaja. See on praegu kindel tee.
2. **Native Linux rakendus**: Musele teadaolevalt pole (Windows/telefon/veeb). [unknown] kas tuleb.
3. **Sama ketta NTFS vahetusala = lihtsaim inforing**: `C:\UUELE-AILE\` on mõlemalt poolt nähtav — Windowsis C:, Voidis mountitud NTFS partitsioonina (tee Voidis [unknown], omanik/teine AI kinnitab mounti). Ei vaja võrku, kontot ega omaniku vahetalitust: boot vahetab poolt, failid jäävad.
4. **Võrgusild Voidi poolt** (kui Void on üleval ja Muse VM peab ligi saama ilma rebootita): SSH Voidist välja / reverse tunnel, Syncthing kaust, Tailscale/Headscale. Eeldab omaniku ühekordset seadistust Voidis; kuni seda pole, töötab punkt 3 + veeb/GitHub/Drive koopiad.
5. Fast Startup peab väljas olema (Pi juhend C: juures), muidu jääb NTFS Linuxi jaoks mustaks ja ring katkeb.

## 4. Ring-kaustad loodud 2026-12-28 [verified]

- `C:\UUELE-AILE\after research - to other ais\` + README-EE.txt + doc 28 + doc 30 koopiad. Väljuv: Muse uuringu järel valmis pakett teistele AI-dele.
- `C:\UUELE-AILE\from other ais - inbox\` + README-EE.txt. Sisenev: teised AI-d panevad täisinfo/vastused siia.
- Protokoll mõlemas README-s: kuupäev + AI nimi failinimes, manifest + sha256, append-only, vana ei kustutata, saladuste väärtusi ei panda, omanik ei ole vahemees.

## 5. Järgmised sammud

1. Voidi pool: kinnitada NTFS mounti tee ja et `UUELE-AILE` ring-kaustad Voidist nähtavad/kirjutatavad; panna vastus inboxi (esimene suletud ring = tõend).
2. Taaskäivitada ai-register varundus (D:\ai-backups seiskunud 2026-11-25) või asendada Syncthing/git pushiga.
3. Otsustada E: juures olevate sisselogimis-/võtmefailide saatus (omanik) — siin ainult märgitud, ei liigutatud.
4. Kui vaja rebootita ligipääsu: üks sild Voidist (SSH reverse / Syncthing / Tailscale), doc 30 valikute järgi.
5. Doc 28 küsimustik Q1–Q50 vastata inboxi kaudu; Muse töötleb ja paneb tulemuse after-research kausta tagasi.
