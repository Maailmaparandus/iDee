#!/usr/bin/env python3
"""Generate FBI register page v2. Data below is the register; edit + rerun + deploy_page.py fbi.
Old versions vana-v*.html are never touched by this script."""
import json, pathlib
HERE = pathlib.Path(__file__).parent

# name, reward $M, group, note, deep comment (optional)
CURRENT = [
 ("Giovanni Vicente Mosquera Serrano",15,"Tren de Aragua vanem juht","Kokaiin + terroriorganisatsiooni toetamine. Praeguse listi suurim tasu.",
  "Terve kommentaar: 15 mln $ ei tähenda, et ta oleks maailma ohtlikem inimene. See tähendab, et USA on Tren de Aragua kuulutanud terroriorganisatsiooniks ja poliitiline surve selle võrgustiku vastu on praegu maksimaalne. Tasu mõõdab USA prioriteeti, mitte objektiivset kurjust."),
 ("Yulan Adonay Archaga Carias “Porky”",10,"MS-13 juht Hondurases","Kokaiin, automaadid, mõrvad. Listis alates 2021.",""),
 ("Julio Cesar Montero Pinzon “El Tarjetas”",10,"Väidetav CJNG kõrge juht","Timeshare-pettus Ameerika ohvritele Mehhikos. Lisati 16.12.2026, ajaloo 545. nimi.",
  "Terve kommentaar: kartell ei ela ainult narkost. Pettus, väljapressimine ja legaalne äri on sama masina osad — Montero Pinzon on listis rahastajana, mitte tulistajana. See ongi tänapäeva maafia tegelik kuju."),
 ("Ruja Ignatova “Cryptoqueen”",5,"OneCoin","Üle 4 mld $ kahju, kadunud alates 2017. Ainus naine praeguses listis.",
  "Terve kommentaar: Ignatova näitab, et üks inimene ilma ühegi relvata võib kahjustada rohkem inimesi kui enamik jõugujuhte. OneCoin müüs usku, mitte tehnoloogiat — ja ohvrid kaitsesid teda aastaid ise."),
 ("Wilver Villegas-Palomino",5,"Colombia ELN","Narkoterrorism ja rahvusvaheline kokaiin.",""),
 ("Satinderjeet Singh “Goldy Brar”",1,"Bishnoi võrgustik","Organiseeritud kuritegevus Põhja-Ameerikas, väljapressimine, narko, sihtmõrvad.",""),
 ("Trung Duc Lu",1,"Jõugukuritegu","2014 Philadelphia kahe venna rööv, piinamine ja mõrv.",""),
 ("Joseph Matos “Troubles”",1,"Chicago jõuk","Jõugumõrv, ohver Rahvuskaardi sõdur.",""),
 ("Omar Alexander Cardenas",1,"Üksikmõrv","2019 tulistamismõrv Los Angeleses.",""),
 ("Bhadreshkumar Chetanbhai Patel",1,"Üksikmõrv","2015 oma naise mõrv Marylandis. Praegustest kõige kauem listis (alates 2017).",""),
]

# rank, name, years, category, note, deep
HISTORY = [
 (1,"Osama bin Laden","1999–2011","terror","al-Qaeda, 1998 saatkonnapommid ja 9/11. Listis juba enne 9/11.",
  "Terve kommentaar: bin Laden on ainus nimi, kelle teod muutsid maailma poliitikat aastakümneteks — sõjad, turvakontroll, jälgimisseadused. Kõik teised listis on tema kõrval kohalikud. Ja ikkagi: ta oli listis 12 aastat ja plakat teda ei tabanud, luure tabas."),
 (2,"James Earl Ray","1968, 2 korda","terror","Martin Luther King Jr. mõrvar.",
  "Terve kommentaar: üks kuul ja üks mees muutsid USA ajalugu rohkem kui enamik organisatsioone. Listi poliitiline kaal ei ole proportsioonis tegude arvuga, vaid sellega, keda puudutatakse."),
 (3,"Ramzi Yousef","1993–1995","terror","1993 World Trade Centeri pomm, 9/11 eelkäija.",""),
 (4,"James “Whitey” Bulger","1999–2011","maafia","Bostoni Winter Hilli boss, 19 mõrva süüdistused, samal ajal FBI informaator. 16 aastat põgenemist.",
  "Terve kommentaar: Bulger on listi kõige piinlikum nimi FBI jaoks. Ta ei põgenenud ainult politsei eest — osa FBI-st kaitses teda aastaid, sest ta oli kasulik informaator konkurentide vastu. Maafia ja riik ei olnud vastased, nad olid äripartnerid, kuni see avalikuks tuli."),
 (5,"Semion Mogilevich","2009–2015","maafia","FBI: “maailma kõige võimsam ja ohtlikum gangster”. Eemaldati, sest elas Venemaal ilma väljaandmiseta.",
  "Terve kommentaar: Mogilevichi eemaldamine on kogu listi ausaim hetk. FBI tunnistas: me teame, kus ta on, aga kätte ei saa. List ei mõõda ohtu, list mõõdab tabatavust."),
 (6,"Rafael Caro Quintero","2018–2022","maafia","Guadalajara kartelli kaasasutaja, DEA agendi Kiki Camarena mõrv 1985. Tasu 20 mln $. Tabati 2022.",""),
 (7,"Ted Bundy","1978","mõrv","Sarimõrvar, üle kahe tosina mõrva. Listis alla nädala.",""),
 (8,"Eric Rudolph","1998–2003","terror","1996 Atlanta olümpiapomm ja teised pommid.",""),
 (9,"Ruja Ignatova","alates 2022","pettus","OneCoin, miljardid, ohvreid üle maailma, ikka kadunud.",""),
 (10,"Warren Jeffs","2006","pettus","Sektijuht, alaealiste abielud ja seksuaalkuriteod. Eluaegne vangistus.",""),
]

# Register top ~55 (10% of 545): name, years, category, status, note
REGISTER = [
 ("Osama bin Laden","1999–2011","terror","surnud 2011","al-Qaeda juht, 9/11"),
 ("James Earl Ray","1968/1977","terror","surnud vanglas","MLK mõrvar, listis 2 korda"),
 ("Ramzi Yousef","1993–1995","terror","vanglas","1993 WTC pomm"),
 ("James “Whitey” Bulger","1999–2011","maafia","surnud vanglas 2018","Bostoni boss + FBI informaator"),
 ("Semion Mogilevich","2009–2015","maafia","vabaduses Venemaal","eemaldati tabamatuse tõttu"),
 ("Rafael Caro Quintero","2018–2022","maafia","tabatud 2022","Guadalajara kartell, 20 mln $"),
 ("Ted Bundy","1978","mõrv","hukatud 1989","sarimõrvar"),
 ("Eric Rudolph","1998–2003","terror","vanglas","olümpiapomm 1996"),
 ("Ruja Ignatova","2022–","pettus","praegune list","OneCoin, 4 mld $+"),
 ("Warren Jeffs","2006","pettus","eluaegne","sektijuht"),
 ("Víctor Manuel Gerena","1984–2016","rekord","teadmata, arvatavalt Kuuba","32 aastat — pikim aeg listis"),
 ("Angela Davis","1970","terror","õigeks mõistetud 1972","aktivist, professor — listi poliitiline pool"),
 ("Andrew Cunanan","1997","mõrv","enesetapp 1997","Versace mõrvar"),
 ("Mir Aimal Kansi","1993–1997","terror","hukatud 2002","CIA töötajate mõrv"),
 ("Juan García Ábrego","1995–1996","maafia","vanglas","Gulf kartell, esimene narkoboss listis"),
 ("Harry Bowman","1998–1999","maafia","surnud vanglas","Outlaws motoklubi rahvusvaheline president"),
 ("Willie Sutton","1950ndad","rekord","tabatud","legendaarne pangaröövel"),
 ("Thomas James Holden","1950–1951","rekord","tabatud","ajaloo esimene nimi listis"),
 ("Ruth Eisemann-Schier","1968–1969","rekord","tabatud","esimene naine listis, inimrööv"),
 ("Leonard Peltier","1976–1977","terror","vanglas/vabastatud 2025","AIM aktivist, FBI agentide mõrv — vaidlusalune"),
 ("H. Rap Brown / Jamil Al-Amin","1970–1971","terror","vanglas","kodanikuõiguste aktivist"),
 ("Donald Eugene Webb","1981–2007","rekord","surnud, leitud 2017","26 aastat listis, politseiniku mõrv"),
 ("William Bradford Bishop Jr.","2014–2018","mõrv","teadmata","perekonna mõrv 1976, eemaldati vanuse/tõenäolise surma tõttu"),
 ("Robert William Fisher","2002–2021","mõrv","teadmata","perekonna mõrv, eemaldati listist"),
 ("Alexis Flores","2007–2025","mõrv","teadmata","lapse mõrv, ~18 aastat listis"),
 ("Yaser Abdel Said","2014–2022","mõrv","vanglas","tütarde aumõrv"),
 ("James Charles Kopp","1999–2001","terror","vanglas","abordiarsti mõrv"),
 ("Leslie Isben Rogge","1990–1996","rekord","vanglas","esimene interneti abil tabatu"),
 ("Glen Stewart Godwin","1996–2016","mõrv","teadmata","vanglapõgenik, mõrv"),
 ("Anthony Brancato","1950ndad","maafia","surnud","maafia palgamõrvar"),
 ("Joseph Gardner","1994","mõrv","hukatud","vägistamine ja mõrv"),
 ("Twymon Ford Myers","1973","terror","surnud tulevahetuses","Black Liberation Army"),
 ("Fausto Isidro Meza-Flores","2025–2026","maafia","tabatud nov 2026 Mehhikos","Los Mazatlecos / Sinaloa"),
 ("Ryan James Wedding","2025–2026","maafia","tabatud jaan 2026","endine olümpiasnowboardija, narkovõrgustik"),
 ("Alejandro Rosales Castillo","2017–2026","mõrv","tabatud jaan 2026","mõrv, ~9 aastat listis"),
 ("Samuel Ramirez Jr.","2026","rekord","tabatud samal päeval","lühim aeg: 1 tund 13 min"),
 ("Eugene Palmer","2019–","rekord","teadmata","vanim listi lisatu: 80-aastane"),
 ("Jason Derek Brown","2007–2022","mõrv","teadmata","relvastatud rööv ja mõrv, eemaldati"),
 ("Eduardo Ravelo","2009–","maafia","teadmata","Barrio Azteca juht"),
 ("Joe Luis Saenz","2009–","maafia","teadmata","jõugumõrvad"),
 ("Fidel Urbina","2012–","mõrv","teadmata","vägistamine ja mõrv"),
 ("Arnoldo Jimenez","2019–","mõrv","teadmata","pruudi mõrv pulmaööl"),
 ("Luis Macedo","2016–","maafia","teadmata","Latin Kings jõugumõrv"),
 ("Santiago Villalba Mederos","2017–2020","maafia","tabatud","jõugumõrvad"),
 ("José Rodolfo Villarreal-Hernández","2014–","maafia","teadmata","Beltrán Leyva kartell"),
 ("Walter Yovany Gomez","2017–","maafia","teadmata","MS-13 mõrv"),
 ("Daniel Andreas San Diego","2009–","terror","teadmata","ökoterrorism, pommid"),
 ("Joseph Dibee","2006–2018","terror","tabatud","ökoterrorism"),
 ("Giovanni Mosquera Serrano","2025–","maafia","praegune list","Tren de Aragua, 15 mln $"),
 ("Yulan Archaga Carias","2021–","maafia","praegune list","MS-13 Honduras, 10 mln $"),
 ("Julio Montero Pinzon","2026–","maafia","praegune list","CJNG pettusvõrgustik, 545. nimi"),
 ("Wilver Villegas-Palomino","2023–","terror","praegune list","ELN narkoterrorism"),
 ("Satinderjeet Singh","2026–","maafia","praegune list","Bishnoi võrgustik"),
 ("Trung Duc Lu","2026–","mõrv","praegune list","topeltmõrv 2014"),
 ("Joseph Matos","2026–","mõrv","praegune list","jõugumõrv Chicagos"),
 ("Omar Cardenas","2022–","mõrv","praegune list","mõrv 2019"),
 ("Bhadreshkumar Patel","2017–","mõrv","praegune list","naise mõrv 2015"),
]

data = {"current": CURRENT, "history": HISTORY, "register": REGISTER}
template = (HERE / "template.html").read_text(encoding="utf-8")
html = template.replace("__DATA__", json.dumps(data, ensure_ascii=False))
(HERE / "index.html").write_text(html, encoding="utf-8")
print("wrote index.html", len(html), "register", len(REGISTER))
