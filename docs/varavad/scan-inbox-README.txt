# Scan inbox — kuidas skannitulemused sisse tulevad

Valmis enne, kui suuremad skannid kohale jõuavad (omanik 2026-12-29).
Taristu ootab andmeid, andmed ei oota taristut.

## Reeglid
- Ainult oma süsteemid, kirjalikult volitatud süsteemid, avalikud andmebaasid
  (Shodan/Censys avalikud andmed, kus litsents lubab) või passiivne avalik tõend.
- Võõraid ei skanni. Volituse alus (`authorisation`) on igas kirjes kohustuslik.
- Mitte kunagi volituse väärtusi, paroole ega võtmeid failidesse.

## Kuidas teine teenus / arvuti tulemuse toimetab
1. Üks JSON-kirje skanni kohta, skeem: `../varavad-scan-inbox.schema.json`.
2. Failinimi: `YYYY-MM-DD_<gate-id-või-domeen>_<allikas>.json`
   näiteks `2026-12-29_ee-andmed-eesti_passive-public.json`.
3. Toorfail (kui on) sama nimega kõrvale; kirjes `raw_file.sha256` on toorfaili
   SHA-256. Kui toorfaili pole, on toorfail kirje ise ja sha256 arvutatakse sellest.
4. Kontrolli enne saatmist:
   `python3 zip-tests/varavad/validate_scan_inbox.py data/scan-inbox/<fail>.json`
5. Pane fail siia kausta (või saada omaniku kaudu). Kataloogi uuendaja loeb
   valideeritud kirjed värava süvamaatriksisse, kuupäeva ja allikaga.

## Astmed
- Aste 0: passiivne avalik (päised, TLS, DNS, robots, ristregistrid, avalikud
  skanniandmebaasid).
- Aste 1: viisakas põhi — ainult teenuse enda avaldatud pordid 80/443/API
  nagu tavaline klient.
- Aste 2: aktiivne skann — ainult oma või kirjalikult volitatud süsteemid,
  hiljem teiste professionaalsete teenuste/arvutite kaudu.

Näidiskirje: `2026-12-29_ee-andmed-eesti_passive-public.example.json`
(olemasolevast v4 tõendist, uut skanni ei tehtud).
