# Meta-register — kontode kataloog

Üks privaatne git-repo, kus iga konto, email, grupp, liige ja agent on seotud
üheks graafiks. Iga Muse/AI hooldab ainult oma konto faili ja märgib iga
uuenduse juurde, kes ta on ja millise konto/emaili alt ta tegutses.

## Struktuur

- `accounts/teenus-kasutaja.json` — üks fail iga konto kohta (isiklik, org, team, grupp)
- `agents/nimi.json` — üks fail iga Muse/AI kohta
- `people/nimi.json` — isikud, kelle külge kontod seotakse
- `templates/account.template.json` — konto-faili mall
- `tools/build.py` — valideerija + koondaja
- `public/` — avalik kataloogileht ja `catalogue.json` (emailid maskitud, privaatsed asjad ainult arvuna)
- `private/` — täisvaade ja `graph.json` (ainult privaatsesse reposse, ei deployta)

## Reeglid

1. Uus konto või agent = üks uus fail. Midagi muud muuta ei ole vaja.
2. Iga uuendus ütleb `updated` all: `by_agent`, `by_account`, aeg. Alati on selge,
   kes lisas ja millise konto alt — ka siis, kui lisaja on teine AI.
3. Sama email võib olla paljude kontode küljes: email kirjutatakse iga seotud
   konto faili, koondaja ehitab emaili vaate (email → kõik kontod) automaatselt.
4. Grupi/orgi/team'i liikmed ja adminid on konto failis `members` all rollidega;
   koondaja teeb vastupidise vaate (isik/agent → kõik kohad ja rollid).
5. Ligipääsudest ainult metaandmed: liik, ulatus, antud, aegub, uuenda enne,
   staatus. Võtme/parooli väärtust ei kirjutata kunagi — valideerija lükkab
   saladuse moodi välja tagasi.
6. Teadmata väljad märgitakse teadmata, mitte ei arvata ära.
7. Push käivitab valideerija ja koondaja (`.github/workflows/build.yml`).
   API-kontroll leiab registreerimata GitHubi repod ja Verceli projektid.

## Ehitamine

```
python3 tools/build.py
```

## Versioonid

- v1 (2026-12-31) — start: GitHub Jumalale, GitHub Maailmaparandus, Vercel team
  Eesti (31 projekti API-st), agent Startupideas Eesti, omanik. Avalik leht
  https://idee-meta-register-eesti1.vercel.app/
- v2 (2026-12-31) — kogumid: väravad/MCP/Euroopa registrid ja registrid+lõimed
  (collections/), intuitiivne lisamine tools/add.py ühe käsuga ja lehel
  täida-kopeeri vormiga. v1 jääb vana-v1.html alla.
8. Igal asjal võib olla `mirrors` väli: millistel kontodel (mõlemad GitHubid,
   Drive, Vercel, ...) selle koopiad on, igaühe URL ja liik. Avalikul lehel
   privaatse konto (nt Drive) peegli linki ei näidata, ainult konto ja liik.
   Lisamine: `python3 tools/add.py mirror vercel:eesti idee-meta-register github:maailmaparandus https://... duplikaat`
9. Repo on teisaldatav: privaatse repo saab hiljem ümber tõsta teise omaniku/orgi
   alla (GitHub transfer või clone + push uude kohta), ajalugu ja failid jäävad
   samaks; registris uuendatakse ainult konto URL ja tokenite ulatus.

- v3 (2026-12-31) — Mirrors väli asjade juures, Google Drive konto olemina
  (privaatne, avalikul lehel ainult nimi ja arv), peeglid meta-registril ja
  lõimede indeksil. v2 jääb vana-v2.html alla.

Kodu: privaatne repo https://github.com/Maailmaparandus/eraregister
(omanik lõi 2026-12-31). Avalik duplikaat Maailmaparandus/iDee
docs/meta-register/ emailidega maskitult, leht
https://idee-meta-register-eesti1.vercel.app/
