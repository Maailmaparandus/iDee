# 41 — t450 kihilise ligipääsu stardipakk

Kuupäev: 2026-12-29. Seis ausalt: **t450 ei ole veel ühendatud.** LAN masinad
ei olnud 2026-12-28 kontrollis kättesaadavad. See pakk ei väida, et sild töötab.
Alus: dok 24 kihiline kaart. Leht: https://idee-t450-eesti1.vercel.app/

## 1. Otsus ühe lehega: VPS või kodune alati-sees sõlm

| Küsimus | VPS (väike, oma) | Kodune alati-sees sõlm |
|---|---|---|
| Kättesaadavus | üleval ka siis, kui kodu vool/net maas | sõltub kodu voolust ja netist |
| Avalik aadress | jah, stabiilne, TLS lihtne | NAT taga, vaja tunnelit või DDNS |
| Hind | väike kuutasu | riistvara olemas, elekter |
| Andmed | kontrolltasand võõras masinas, liiklus krüpteeritud | kõik kodus |
| Wake-on-LAN t450-le | ei ulatu LAN-i | jah, samas võrgus |
| Hooldus | uuendused, varukoopia | uuendused, ketas, voolukatkestus |
| Kui see sureb | mesh kontroll maas, Syncthing töötab edasi | sama, pluss LAN ärataja maas |

**Soovitus: VPS esimeseks kihiks, kodune sõlm teiseks.**
Headscale kontrolltasand väikesele VPS-ile: stabiilne aadress, kodu voolukatkestus
ei tapa mesh-i. Kodune alati-sees sõlm Syncthingi keskuseks ja Wake-on-LAN
äratajaks t450 jaoks. Kumbki kiht töötab teiseta. Kui VPS-i veel ei ole, alusta
koduse sõlmega, aga ära jäta seda ainsaks teeks.

## 2. Kiht A — Headscale 0.29.9 (mesh-VPN)

Versioon kontrollitud 2026-12-29: **0.29.9 on stabiilne** (22.12.2026),
0.30.0 on beeta ja seda ei kasutata. Kliendid: Tailscale rakendus 1.80.0 või uuem.

Seadistusmustand (kohahoidjad, saladusi siin ei ole):

```yaml
# /etc/headscale/config.yaml — MUSTAND, täida kohahoidjad ise
server_url: https://<SINu-DOMEEN>:443
listen_addr: 0.0.0.0:8080
metrics_listen_addr: 127.0.0.1:9090
grpc_listen_addr: 127.0.0.1:50443
noise:
  private_key_path: /var/lib/headscale/noise_private.key
prefixes:
  v4: 100.64.0.0/10
  v6: fd7a:115c:a1e0::/48
derp:
  server:
    enabled: true
    region_id: 999
    region_code: "oma"
    region_name: "Oma DERP"
    stun_listen_addr: "0.0.0.0:3478"
  urls: []
  auto_update_enabled: false
database:
  type: sqlite
  sqlite:
    path: /var/lib/headscale/db.sqlite
dns:
  magic_dns: true
  base_domain: <SINu-SISEDOMEEN>
  nameservers:
    global: [<DNS-AADRESS>]
policy:
  mode: file
  path: /etc/headscale/policy.hujson
log:
  level: info
```

Paigaldusjärjekord:
1. VPS + domeen, TLS pöördproksi (Caddy või nginx) server_url-i ette.
2. Headscale 0.29.9 pakett, teenus käima, `headscale health` roheline.
3. Kasutaja luua, ühekordne eelautentimisvõti ainult turvahoidlasse.
4. t450 klient: `tailscale up --login-server https://<SINu-DOMEEN> --authkey <VOOTI-TURVAHOIDLAST>`
5. Poliitika: vaikimisi keelatud, luba ainult vajalikud paarid (agent -> t450 SSH).

- **Avamine:** sammud 1–5, iga masin eraldi võtmega.
- **Kontroll:** `headscale nodes list` näitab t450 online; ping mesh-aadressile;
  SSH ainult mesh-i kaudu; koduruuteris avalikku porti ei avata.
- **Sulgemine:** masin eemaldada (`headscale nodes delete`), võti tühistada;
  kogu kihi sulgemiseks teenus seisma ja DNS kirje ära. Syncthing ei sõltu sellest.

## 3. Kiht B — Syncthing (varutee, sõltumatu)

Failikanal, mis töötab ka siis, kui mesh maas. Kaustad: `käsud/` (sisse),
`tulemused/` (välja), `arhiiv/` (ainult lugemine). Iga masin oma seade-ID-ga,
ühendused ainult kinnitatud seadmete vahel, relay lubatud varuteena.

- **Avamine:** Syncthing t450-le ja kodusele sõlmele (või VPS-ile), kaustad jagada,
  seadmed üksteist kinnitada. Seade-ID ei ole saladus, võtmed jäävad masinasse.
- **Kontroll:** testfail `käsud/` kausta, ilmub teises masinas; tulemus tagasi
  `tulemused/` kausta; offline test: net maha, fail järjekorda, net tagasi, sünkib.
- **Sulgemine:** kaust jagamisest eemaldada või seade kustutada; teised kihid
  ei muutu. Käsud kaustas on whitelist: ainult kokkulepitud toimingud, logitud.

## 4. Kiht C — ärataja ja hädakanal

Kodune sõlm saadab Wake-on-LAN t450-le samas LAN-is. Hädaabiks Zulip bot
whitelist käskudega (status/wake/sync), juba olemas dok 24 järgi.

- **Avamine:** WoL t450 BIOS-is ja võrgukaardil lubada, ärataja skript kodusele sõlmele.
- **Kontroll:** t450 uni, ärataja käsk, masin vastab mesh-is või Syncthingis.
- **Sulgemine:** WoL keelata või ärataja eemaldada; mesh ja sünk töötavad edasi.

## 5. Järjekord ja aus seis

1. Vali VPS (soovitus) või kodune sõlm esimeseks.
2. Headscale 0.29.9 üles, üks testmasin enne t450-t.
3. Syncthing kaustatest koduse sõlmega.
4. t450 mõlemasse kihti, kontrollid kirja dok 24 registrisse.
5. Alles siis on ühendus olemas. Praegu ei ole.

Review-Advance: Keep — dok 24 kihid ja põhimõte iga kiht eraldi avatav/suletav.
Advance now — otsustusleht + 0.29.9 mustand + Syncthing varutee ühes pakis, leht live.
Advance next — VPS valik omanikult, siis slice 1 ühe testmasinaga.
Risk — kontrolltasand ühe VPS-i peal; guard — Syncthing ja Zulip sõltumatud,
varukoopia /var/lib/headscale enne uuendust, uuendus ühe minor-versiooni kaupa.
