#!/usr/bin/env python3
"""Meta-register koondaja.

Loeb accounts/*.json, agents/*.json, people/*.json (iga konto/agent ainult
oma faili), valideerib, ehitab seosed mõlemas suunas (email -> kontod,
konto -> liikmed/adminid, agent -> kontod, isik -> kõik) ja renderdab:
  public/index.html + public/catalogue.json   (ainult avalik kiht, emailid maskitud)
  private/index.html + private/graph.json     (täisvaade, ainult privaatsesse reposse)

Reegel: võtmete/paroolide väärtusi registris ei ole. Valideerija lükkab tagasi
faili, kus on saladuse moodi väli (token/password/secret väärtusega).
"""
import json, os, re, sys, html, datetime
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "v3"
UPDATES = 3
SECRET_KEYS = {"token", "password", "secret", "api_key", "apikey", "private_key", "value"}

def load_all():
    entities = []
    for sub in ("accounts", "agents", "people", "collections"):
        d = os.path.join(ROOT, sub)
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".json"):
                with open(os.path.join(d, fn), encoding="utf-8") as f:
                    e = json.load(f)
                e["_file"] = f"{sub}/{fn}"
                entities.append(e)
    return entities

def scan_secrets(obj, path, errors):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in SECRET_KEYS and isinstance(v, str) and len(v) > 8:
                errors.append(f"{path}: kahtlane saladuseväli '{k}' — väärtusi registrisse ei kirjutata")
            scan_secrets(v, path, errors)
    elif isinstance(obj, list):
        for v in obj:
            scan_secrets(v, path, errors)

def validate(entities):
    errors, warnings = [], []
    ids = {}
    for e in entities:
        for req in ("schema", "id", "kind", "display_name", "updated"):
            if req not in e:
                errors.append(f"{e['_file']}: puudub '{req}'")
        if e.get("id") in ids:
            errors.append(f"{e['_file']}: id '{e['id']}' on juba failis {ids[e['id']]}")
        ids[e.get("id")] = e["_file"]
        scan_secrets(e, e["_file"], errors)
        upd = e.get("updated", {})
        if not upd.get("by_agent") or not upd.get("by_account"):
            errors.append(f"{e['_file']}: updated peab ütlema by_agent ja by_account (kes, millise konto alt)")
    known = set(ids)
    for e in entities:
        for rel in e.get("relations", []):
            if rel.get("to") not in known:
                warnings.append(f"{e['_file']}: seos tundmatule '{rel.get('to')}' (lisa selle konto fail või märgi väliseks)")
        for a in e.get("agents", []):
            for acc in a.get("access", []):
                if acc.get("renew_by") and acc["renew_by"] < datetime.date.today().isoformat():
                    warnings.append(f"{e['_file']}: ligipääsu uuendamise tähtaeg möödas ({acc['renew_by']}, {a.get('agent')})")
    return errors, warnings

def build_graph(entities):
    by_id = {e["id"]: e for e in entities}
    email_index = defaultdict(list)   # email -> [(entity_id, role, status)]
    member_index = defaultdict(list)  # who -> [(entity_id, role)]
    agent_index = defaultdict(list)   # agent -> [(entity_id, role)]
    items = []
    for e in entities:
        for ident in e.get("identities", []):
            key = ident.get("email") or "(teadmata email)"
            email_index[key].append({"entity": e["id"], "role": ident.get("role"),
                                     "status": ident.get("status"), "notes": ident.get("notes")})
        for m in e.get("members", []):
            member_index[m["who"]].append({"entity": e["id"], "role": m.get("role")})
        for a in e.get("agents", []):
            agent_index[a["agent"]].append({"entity": e["id"], "role": a.get("role"),
                                            "access": a.get("access", [])})
        for it in e.get("items", []):
            items.append({**it, "account": e["id"]})
    return by_id, email_index, member_index, agent_index, items

def mask_email(email):
    if not email or "@" not in email:
        return "(teadmata)"
    local, domain = email.split("@", 1)
    return (local[:1] + "***@" + domain) if local else "***@" + domain

CSS = """
*{box-sizing:border-box}body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;margin:0;color:#1c2420;background:#f7f5ef;line-height:1.55;font-size:16px}
header{background:#17352a;color:#f2efe6;padding:14px 20px}header h1{margin:0;font-size:24px}
header .sub{opacity:.85;font-size:14px}.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:10px}
.bar input,.bar select{font-size:15px;padding:6px 10px;border-radius:6px;border:1px solid #9db4a8}
.bar button{font-size:15px;padding:6px 10px;border-radius:6px;border:1px solid #9db4a8;background:#22473a;color:#fff;cursor:pointer}
main{padding:16px 20px;max-width:1500px;margin:0 auto}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:900px){.grid{grid-template-columns:1fr}}
.card{background:#fff;border:1px solid #ddd6c4;border-radius:10px;padding:12px 16px;margin-bottom:14px}
.card h2{margin:2px 0 8px;font-size:19px}.card h3{margin:10px 0 4px;font-size:16px}
.tag{display:inline-block;background:#e7efe9;border:1px solid #b9cec0;border-radius:20px;padding:0 9px;font-size:13px;margin-right:5px}
.priv{background:#f3e8e8;border-color:#d8b9b9}.muted{color:#5c665f;font-size:14px}
a{color:#14532d}ul{margin:4px 0 8px;padding-left:20px}li{margin:2px 0}
details{margin:4px 0}summary{cursor:pointer;font-weight:600}
code{background:#f0ece0;padding:1px 5px;border-radius:4px;font-size:14px}
pre{background:#17352a;color:#e8f0e9;padding:12px;border-radius:8px;overflow:auto;font-size:13.5px;line-height:1.45}
footer{padding:14px 20px;color:#5c665f;font-size:14px}
"""

JS = """
let fs=16;function font(d){fs=Math.min(22,Math.max(13,fs+d));document.body.style.fontSize=fs+'px'}
function filt(){const q=document.getElementById('q').value.toLowerCase();const s=document.getElementById('svc').value;
document.querySelectorAll('[data-search]').forEach(el=>{const ok=(!q||el.dataset.search.includes(q))&&(!s||el.dataset.svc===s||el.dataset.svc==='');el.style.display=ok?'':'none'})}
"""

def esc(x): return html.escape(str(x or ""))


def mirrors_html(item, by_id, public):
    ms = item.get("mirrors", [])
    if not ms:
        return ""
    parts = []
    for m in ms:
        acc = by_id.get(m.get("account"), {})
        name = acc.get("display_name", m.get("account", ""))
        kind = m.get("kind", "")
        if public and acc.get("visibility") == "private":
            parts.append(f"{esc(name)} ({esc(kind)}, link privaatses kihis)")
        elif m.get("url"):
            parts.append(f"<a href='{esc(m['url'])}'>{esc(name)}</a> ({esc(kind)})")
        else:
            parts.append(f"{esc(name)} ({esc(kind)})")
    return "<br><span class='muted'>Peeglid / Mirrors: " + " · ".join(parts) + "</span>"

def render(entities, graph, public):
    by_id, email_index, member_index, agent_index, items = graph
    accounts = [e for e in entities if e["_file"].startswith("accounts/")]
    agents = [e for e in entities if e.get("kind") == "agent"]
    people = [e for e in entities if e.get("kind") == "person"]
    pub_items = [i for i in items if i.get("visibility") == "public"]
    shown_items = pub_items if public else items
    n_priv = len(items) - len(pub_items)
    title = "Meta-register — kontode kataloog" + ("" if public else " (privaatne täisvaade)")
    out = [f"<!DOCTYPE html><html lang='et'><head><meta charset='utf-8'>"
           f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
           f"<meta name='robots' content='noindex,nofollow'><title>{esc(title)}</title><style>{CSS}</style></head><body>"]
    out.append(f"<header><h1>{esc(title)}</h1><div class='sub'>{VERSION} · uuendusi {UPDATES} · "
               f"{len(accounts)} kontot · {len(email_index)} emaili/identiteeti · {len(agents)} agenti · "
               f"{len(shown_items)} asja" + (f" (+{n_priv} privaatset, ainult arv)" if public and n_priv else "") +
               f" · iga konto hooldab ainult oma faili</div>"
               f"<div class='bar'><input id='q' placeholder='Otsi kontot, lehte, emaili, agenti…' oninput='filt()' size='34'>"
               f"<select id='svc' onchange='filt()'><option value=''>kõik teenused</option>"
               + "".join(f"<option>{esc(s)}</option>" for s in sorted({a.get('service','') for a in accounts}))
               + f"</select><button onclick='font(-1)'>font −</button><button onclick='font(1)'>font +</button></div></header><main>")

    # Kontod
    out.append("<div class='grid'><div>")
    for a in accounts:
        svc = a.get("service", "")
        search = (a["display_name"] + " " + a["id"] + " " + " ".join(i["name"] for i in a.get("items", []))).lower()
        out.append(f"<section class='card' data-svc='{esc(svc)}' data-search='{esc(search)}'>")
        priv_acc = public and a.get("visibility") == "private"
        url = f" — <a href='{esc(a['url'])}'>{esc(a['url'])}</a>" if a.get("url") and not priv_acc else ""
        out.append(f"<h2>{esc(a['display_name'])}</h2><span class='tag'>{esc(svc)}</span><span class='tag'>{esc(a.get('kind'))}</span>"
                   + ("<span class='tag priv'>privaatne konto</span>" if priv_acc else "")
                   + f"<code>{esc(a['id'])}</code>{url}")
        if a.get("notes"): out.append(f"<p>{esc(a['notes'])}</p>")
        if priv_acc:
            out.append(f"<p class='muted'>Asju sellel kontol: {len(a.get('items', []))} (detailid ja lingid ainult privaatses kihis). "
                       f"Peeglina nähtav teiste asjade juures.</p></section>")
            continue
        # identiteedid
        if a.get("identities"):
            out.append("<h3>Emailid / sisselogimised</h3><ul>")
            for ident in a["identities"]:
                em = mask_email(ident.get("email")) if public else (ident.get("email") or "(teadmata)")
                out.append(f"<li><code>{esc(em)}</code> — {esc(ident.get('role'))}"
                           + (f" · {esc(ident.get('status'))}" if ident.get("status") else "")
                           + (f"<br><span class='muted'>{esc(ident.get('notes'))}</span>" if ident.get("notes") and not public else "") + "</li>")
            out.append("</ul>")
        # liikmed
        if a.get("members"):
            out.append("<h3>Liikmed ja adminid</h3><ul>")
            for m in a["members"]:
                who = by_id.get(m["who"], {}).get("display_name", m["who"])
                out.append(f"<li>{esc(who)} (<code>{esc(m['who'])}</code>) — <b>{esc(m.get('role'))}</b>"
                           + (f" · kaudu <code>{esc(m['via_account'])}</code>" if m.get("via_account") else "")
                           + (f"<br><span class='muted'>{esc(m.get('notes'))}</span>" if m.get("notes") else "") + "</li>")
            out.append("</ul>")
        # agendid ja ligipääsud
        if a.get("agents"):
            out.append("<h3>Agendid ja ligipääsud</h3><ul>")
            for ag in a["agents"]:
                name = by_id.get(ag["agent"], {}).get("display_name", ag["agent"])
                out.append(f"<li>{esc(name)} — {esc(ag.get('role'))}<ul>")
                for acc in ag.get("access", []):
                    exp = acc.get("expires") or "teadmata"
                    ren = acc.get("renew_by") or "—"
                    out.append(f"<li>{esc(acc.get('type'))}: {esc(acc.get('scope'))} · antud {esc(acc.get('granted'))} · "
                               f"aegub {esc(exp)} · uuenda enne {esc(ren)} · {esc(acc.get('status'))}</li>")
                out.append("</ul></li>")
            out.append("</ul>")
        # asjad
        its = [i for i in a.get("items", []) if not public or i.get("visibility") == "public"]
        priv_n = len(a.get("items", [])) - len(its)
        out.append(f"<details open><summary>Asjad sellel kontol ({len(its)}" + (f" + {priv_n} privaatset" if public and priv_n else "") + ")</summary><ul>")
        for i in its:
            link = f"<a href='{esc(i['url'])}'>{esc(i['name'])}</a>" if i.get("url") else esc(i["name"])
            out.append(f"<li>{link} <span class='tag'>{esc(i.get('kind'))}</span>"
                       + ("<span class='tag priv'>privaatne</span>" if i.get("visibility") == "private" else "")
                       + (f" <span class='muted'>uuendatud {esc(i['updated'])}</span>" if i.get("updated") else "")
                       + (f"<br><span class='muted'>{esc(i['notes'])}</span>" if i.get("notes") else "")
                       + mirrors_html(i, by_id, public) + "</li>")
        out.append("</ul></details>")
        if a.get("relations"):
            out.append("<h3>Seosed</h3><ul>")
            for r in a["relations"]:
                tgt = by_id.get(r["to"], {}).get("display_name", r["to"])
                out.append(f"<li>{esc(r.get('type'))} → {esc(tgt)} (<code>{esc(r['to'])}</code>)"
                           + (f" — {esc(r['note'])}" if r.get("note") else "") + "</li>")
            out.append("</ul>")
        u = a.get("updated", {})
        out.append(f"<p class='muted'>Viimati uuendas {esc(by_id.get(u.get('by_agent'),{}).get('display_name', u.get('by_agent')))} "
                   f"konto <code>{esc(u.get('by_account'))}</code> alt, {esc(u.get('at'))}. Fail: <code>{esc(a['_file'])}</code></p>")
        out.append("</section>")
    # Kogumid (väravad, registrid, lõimed)
    for c in [e for e in entities if e.get("kind") == "collection"]:
        search = (c["display_name"] + " " + c["id"] + " " + " ".join(i["name"] for i in c.get("items", []))).lower()
        out.append(f"<section class='card' data-svc='' data-search='{esc(search)}'>")
        out.append(f"<h2>{esc(c['display_name'])}</h2><span class='tag'>kogum</span><code>{esc(c['id'])}</code>")
        if c.get("notes"): out.append(f"<p>{esc(c['notes'])}</p>")
        out.append("<ul>")
        for i in c.get("items", []):
            link = f"<a href='{esc(i['url'])}'>{esc(i['name'])}</a>" if i.get("url") else esc(i["name"])
            out.append(f"<li>{link} <span class='tag'>{esc(i.get('kind'))}</span>"
                       + (f"<br><span class='muted'>{esc(i['notes'])}</span>" if i.get("notes") else "")
                       + mirrors_html(i, by_id, public) + "</li>")
        out.append("</ul>")
        u = c.get("updated", {})
        out.append(f"<p class='muted'>Viimati uuendas {esc(by_id.get(u.get('by_agent'),{}).get('display_name', u.get('by_agent')))} "
                   f"konto <code>{esc(u.get('by_account'))}</code> alt, {esc(u.get('at'))}. Fail: <code>{esc(c['_file'])}</code></p></section>")
    out.append("</div><div>")

    # Emaili vaade
    out.append("<section class='card' data-svc='' data-search='email identiteet sisselogimine'><h2>Emailid — mis kontod ühe emaili küljes on</h2>"
               "<p class='muted'>Sama email võib olla paljude kontode ja funktsioonide küljes. See vaade ehitatakse automaatselt iga konto failist, "
               "nii et ükski seos ei jää ühe konto sisse peitu." + (" Avalikul lehel on emailid maskitud, täis aadressid on ainult privaatses repos." if public else "") + "</p><ul>")
    for email, rows in sorted(email_index.items()):
        shown = mask_email(email) if public else email
        out.append(f"<li><code>{esc(shown)}</code><ul>")
        for r in rows:
            ent = by_id.get(r["entity"], {}).get("display_name", r["entity"])
            out.append(f"<li>{esc(ent)} — {esc(r['role'])}" + (f" · {esc(r['status'])}" if r.get("status") else "") + "</li>")
        out.append("</ul></li>")
    out.append("</ul></section>")

    # Isikud ja agendid
    out.append("<section class='card' data-svc='' data-search='agent muse isik omanik'><h2>Isikud ja agendid — kes millega seotud on</h2>")
    for p in people + agents:
        out.append(f"<h3>{esc(p['display_name'])} <code>{esc(p['id'])}</code></h3>")
        if p.get("notes"): out.append(f"<p>{esc(p['notes'])}</p>")
        rows = member_index.get(p["id"], [])
        if rows:
            out.append("<ul>" + "".join(
                f"<li>{esc(by_id.get(r['entity'],{}).get('display_name',r['entity']))} — {esc(r['role'])}</li>" for r in rows) + "</ul>")
        arows = agent_index.get(p["id"], [])
        if arows:
            out.append("<ul>" + "".join(
                f"<li>tegutseb kontol {esc(by_id.get(r['entity'],{}).get('display_name',r['entity']))} — {esc(r['role'])}, "
                f"{len(r['access'])} ligipääsu</li>" for r in arows) + "</ul>")
    out.append("</section>")

    # Kuidas lisada
    out.append("""<section class='card' data-svc='' data-search='kuidas lisada mall reeglid'><h2>Kuidas uus konto, email, liige või agent lisandub</h2>
<ol>
<li>Uus konto = üks uus fail <code>accounts/teenus-kasutaja.json</code> malli järgi. Midagi muud muuta ei ole vaja.</li>
<li>Iga Muse/AI uuendab ainult oma konto faili ja märgib <code>updated</code> alla: kes, millise konto alt, millal. Nii on alati selge, kes lisas ja millise emaili/konto alt, ka siis kui lisaja on teine AI.</li>
<li>Email kirjutatakse iga konto faili, millega ta seotud on. Koondaja ehitab emaili vaate ise kokku.</li>
<li>Grupi/orgi/team'i liikmed ja adminid käivad konto faili <code>members</code> alla, igaüks oma rolliga.</li>
<li>Ligipääsudest kirjutatakse ainult metaandmed: liik, ulatus, antud, aegub, uuenda enne. Võtme või parooli väärtust ei kirjutata kunagi.</li>
<li>Push käivitab valideerija ja koondaja. Valideerija lükkab tagasi saladuse moodi välja ja puuduva tuvastuse.</li>
<li>API-kontroll (GitHub/Vercel) leiab registreerimata projektid ja märgib need, kuni vastav Muse need oma faili võtab.</li>
</ol>
<h3>Lisa intuitiivselt — täida, kopeeri, valmis</h3>
<p class='muted'>Vali liik, täida väljad, leht teeb õige JSON-i ja failinime. Sama ühe käsuga: <code>python3 tools/add.py item vercel:eesti "Uus leht" https://... page</code></p>
<div class='bar' style='margin:6px 0'>
<select id='addkind' onchange='genAdd()'><option value='account'>uus konto</option><option value='item'>asi kontole</option><option value='agent'>uus agent</option></select>
<input id='add1' placeholder='teenus / konto id / agent' oninput='genAdd()' size='22'>
<input id='add2' placeholder='kasutajanimi / asja nimi' oninput='genAdd()' size='24'>
<input id='add3' placeholder='kuvanimi / URL' oninput='genAdd()' size='30'>
<button onclick='copyAdd()'>kopeeri JSON</button></div>
<pre id='addout'></pre>
<script>
function slug(s){return s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}
function genAdd(){const k=document.getElementById('addkind').value,a=document.getElementById('add1').value.trim(),
b=document.getElementById('add2').value.trim(),c=document.getElementById('add3').value.trim();let o,f;
const now=new Date().toISOString();
if(k==='account'){o={schema:1,id:a+':'+slug(b),service:a,handle:b,kind:'personal',display_name:c||b,url:null,visibility:'public',owner:'person:owner',notes:'',identities:[],members:[],agents:[],items:[],relations:[],updated:{at:now,by_agent:'agent:MINU-NIMI',by_account:a+':'+slug(b),note:''}};f='accounts/'+a+'-'+slug(b)+'.json'}
else if(k==='item'){o={id:a+'/'+slug(b),name:b,kind:'page',url:c||null,visibility:'public',updated:now.slice(0,10),notes:''};f='lisa see rida konto '+a+' faili items alla'}
else{o={schema:1,id:'agent:'+slug(a),kind:'agent',display_name:b||a,visibility:'public',owner:'person:owner',notes:'',acts_via:[],identities:[],relations:[],updated:{at:now,by_agent:'agent:'+slug(a),by_account:'teenus:kasutaja',note:''}};f='agents/'+slug(a)+'.json'}
document.getElementById('addout').textContent=f+String.fromCharCode(10)+JSON.stringify(o,null,2)}
function copyAdd(){navigator.clipboard.writeText(document.getElementById('addout').textContent)}
genAdd();
</script>
<details><summary>Konto-faili mall</summary><pre>{
  "schema": 1,
  "id": "teenus:kasutajanimi",
  "service": "github | vercel | facebook | ...",
  "kind": "personal | org | team | group",
  "display_name": "Konto nimi",
  "url": "https://...",
  "visibility": "public | private",
  "owner": "person:owner",
  "notes": "Mis see konto on, mis selles on.",
  "identities": [{"email": "nimi [at] naide.ee", "role": "primary|login|recovery|member",
                  "status": "kinnitatud|teadmata", "visibility": "private", "notes": ""}],
  "members": [{"who": "person:owner", "role": "owner|admin|member", "notes": ""}],
  "agents": [{"agent": "agent:nimi", "role": "maintainer",
              "access": [{"type": "oauth|token|app", "scope": "...", "granted": "2026-01-01",
                          "expires": null, "renew_by": null, "status": "aktiivne", "notes": ""}]}],
  "items": [{"id": "teenus:kasutaja/asi", "name": "Leht", "kind": "repo|page|project",
             "url": "https://...", "visibility": "public|private", "updated": "2026-01-01", "notes": ""}],
  "relations": [{"to": "teenus:teine", "type": "same-person|member-of|linked-login|hosts|mirrors", "note": ""}],
  "updated": {"at": "2026-01-01T00:00:00+02:00", "by_agent": "agent:nimi",
              "by_account": "teenus:kasutajanimi", "note": "Kes ja miks uuendas."}
}</pre></details></section>""")
    out.append("</div></div>")
    out.append(f"</main><footer>Meta-register {VERSION} · versioonid: {VERSION} (see leht) · "
               f"versioonid: <a href='vana-v1.html'>v1</a> · <a href='vana-v2.html'>v2</a> · v3 (see leht) · allikas: privaatne git-repo, iga konto oma failiga · avalik kiht ilma emailide ja saladusteta · "
               f"ehitatud {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} koondajaga tools/build.py</footer>"
               f"<script>{JS}</script></body></html>")
    return "\n".join(out)

def main():
    entities = load_all()
    errors, warnings = validate(entities)
    for w in warnings: print("HOIATUS:", w)
    if errors:
        for e in errors: print("VIGA:", e)
        sys.exit(1)
    graph = build_graph(entities)
    by_id, email_index, member_index, agent_index, items = graph
    for public, sub in ((True, "public"), (False, "private")):
        d = os.path.join(ROOT, sub); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(render(entities, graph, public))
    catalogue = {
        "version": VERSION, "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "accounts": [{"id": e["id"], "service": e.get("service"), "kind": e.get("kind"),
                      "display_name": e["display_name"],
                      "url": e.get("url") if e.get("visibility") != "private" else None,
                      "items_public": [{**i, "mirrors": [{**m, "url": None} if by_id.get(m.get("account"), {}).get("visibility") == "private" else m
                                                          for m in i.get("mirrors", [])]}
                                       for i in e.get("items", []) if i.get("visibility") == "public"],
                      "items_private_count": sum(1 for i in e.get("items", []) if i.get("visibility") != "public")}
                     for e in entities if e["_file"].startswith("accounts/")],
        "emails_masked": {mask_email(k): [r["entity"] for r in v] for k, v in email_index.items()},
    }
    with open(os.path.join(ROOT, "public", "catalogue.json"), "w", encoding="utf-8") as f:
        json.dump(catalogue, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "private", "graph.json"), "w", encoding="utf-8") as f:
        json.dump({"entities": [{k: v for k, v in e.items() if k != "_file"} for e in entities],
                   "email_index": dict(email_index), "items": items}, f, ensure_ascii=False, indent=2)
    print(f"OK: {len(entities)} olemit, {len(items)} asja, {len(email_index)} emaili, hoiatusi {len(warnings)}")

if __name__ == "__main__":
    main()
