# Oma kodu eneseskann (owner self-scan kit)

Omanik pakkus 2026-12-29 oma koduarvutit katseks. Piir: skannime ainult
oma süsteemi, omanik ise käivitab, tulemus tuleb scan-inbox skeemiga sisse.
Muse ei skanni omaniku IP-d (aadressi pole antud ega küsita).

## Miks ruuter pilti muudab
Koduarvuti on ruuteri taga (NAT). Väljast vaadates näeb internet ainult
ruuteri avalikku aadressi ja porte, mida ruuter edasi suunab — arvutit ennast
mitte. Seest vaadates näeb arvuti oma teenuseid. Mõlemad vaated on kasulikud
ja erinevad; kataloogi lähevad mõlemad eraldi kirjetena, sildiga
`own-system` ja märkusega, kummalt poolt vaadati.

## Vaade 1: seestpoolt (LAN), omanik käivitab ise
Windows (PowerShell, admin ei ole vaja):
- `Get-NetTCPConnection -State Listen | Select LocalAddress,LocalPort,OwningProcess`
- `ipconfig` (oma LAN aadress jääb omaniku juurde, kataloogi ei lähe)
Linux (Void):
- `ss -tulpn`
- `ip a`
Tulemusest teha JSON kirje skeemi järgi: avatud pordid, teenus, OS vihje
ainult sellest, mida süsteem ise ütleb. LAN aadresse ja masina nime
avalikku kataloogi ei panda; kirjes on domeeni asemel näiteks
`kodu-arvuti.local` ja `authorisation.basis = own-system`.

## Vaade 2: väljastpoolt, avalikud andmebaasid
Omanik vaatab ise oma avalikku aadressi avalikest skanniandmebaasidest
(Shodan/Censys otsing oma aadressi kohta) või ruuteri seadetest, millised
pordid on edasi suunatud. See näitab, mida võõras väljast näeb — tavaliselt
vähe, sest ruuter varjab ülejäänu. Kirje alus: `public-database` või
`own-system`, allikas kirjas.

## Aus ootus
Ruuteri taga olevast arvutist väljast skannides saab vähe infot — see ongi
hea uudis ja tõend, et NAT töötab. Väärtus on meetodi läbiproovimine oma
süsteemil enne, kui sama taristu professionaalseid tulemusi vastu võtab.
