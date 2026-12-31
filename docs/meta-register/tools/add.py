#!/usr/bin/env python3
"""Intuitiivne lisamine meta-registrisse — üks käsk, ülejäänu automaatne.

  python3 tools/add.py account vercel teine "Vercel — teine konto" https://vercel.com/teine team
  python3 tools/add.py item vercel:eesti "Uus leht" https://uus.vercel.app/ page
  python3 tools/add.py email github:jumalale nimi [at] naide.ee login
  python3 tools/add.py member github:maailmaparandus person:owner admin
  python3 tools/add.py agent uus-Muse "Uus Muse"
  python3 tools/add.py collection "Uus kogum" "Kirjeldus"
  python3 tools/add.py mirror vercel:eesti idee-meta-register github:maailmaparandus https://github.com/... duplikaat

Kes lisab: keskkonnamuutujad META_AGENT ja META_ACCOUNT, vaikimisi
agent:startupideas-eesti / github:jumalale. Iga lisamine paneb updated
templi (kes, millise konto alt, millal), valideerib ja ehitab kataloogi uuesti.
Duplikaati ei lisata — öeldakse, et juba olemas.
"""
import json, os, re, subprocess, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENT = os.environ.get("META_AGENT", "agent:startupideas-eesti")
BY_ACCOUNT = os.environ.get("META_ACCOUNT", "github:jumalale")

def stamp(note=""):
    return {"at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).isoformat(timespec="seconds"),
            "by_agent": AGENT, "by_account": BY_ACCOUNT, "note": note}

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def load(path):
    with open(path, encoding="utf-8") as f: return json.load(f)

def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2); f.write("\n")

def find_file(entity_id):
    for sub in ("accounts", "agents", "people", "collections"):
        d = os.path.join(ROOT, sub)
        if not os.path.isdir(d): continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".json"):
                p = os.path.join(d, fn)
                if load(p).get("id") == entity_id: return p
    return None

def rebuild():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py")],
                       capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    return r.returncode == 0

def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    cmd, args = argv[1], argv[2:]
    if cmd == "account":
        service, handle, display, url, kind = (args + ["", "", "", "", "personal"])[:5]
        eid = f"{service}:{slug(handle)}"
        path = os.path.join(ROOT, "accounts", f"{service}-{slug(handle)}.json")
        if os.path.exists(path) or find_file(eid):
            print(f"Juba olemas: {eid}"); return 0
        save(path, {"schema": 1, "id": eid, "service": service, "handle": handle, "kind": kind,
                    "display_name": display, "url": url or None, "visibility": "public",
                    "owner": "person:owner", "notes": "", "identities": [], "members": [],
                    "agents": [], "items": [], "relations": [], "updated": stamp("Uus konto lisatud add.py-ga.")})
        print(f"Lisatud konto {eid} -> accounts/{os.path.basename(path)}")
    elif cmd == "agent":
        name, display = (args + ["", ""])[:2]
        eid = f"agent:{slug(name)}"
        path = os.path.join(ROOT, "agents", f"{slug(name)}.json")
        if os.path.exists(path) or find_file(eid):
            print(f"Juba olemas: {eid}"); return 0
        save(path, {"schema": 1, "id": eid, "kind": "agent", "display_name": display or name,
                    "visibility": "public", "owner": "person:owner", "notes": "",
                    "acts_via": [], "identities": [], "relations": [], "updated": stamp("Uus agent lisatud add.py-ga.")})
        print(f"Lisatud agent {eid}")
    elif cmd == "collection":
        display, notes = (args + ["", ""])[:2]
        eid = f"collection:{slug(display)}"
        path = os.path.join(ROOT, "collections", f"{slug(display)}.json")
        if os.path.exists(path) or find_file(eid):
            print(f"Juba olemas: {eid}"); return 0
        save(path, {"schema": 1, "id": eid, "kind": "collection", "display_name": display,
                    "visibility": "public", "owner": "person:owner", "notes": notes,
                    "identities": [], "members": [], "agents": [], "items": [], "relations": [],
                    "updated": stamp("Uus kogum lisatud add.py-ga.")})
        print(f"Lisatud kogum {eid}")
    elif cmd in ("item", "email", "member", "mirror"):
        target = args[0]
        path = find_file(target)
        if not path:
            print(f"Ei leia olemit {target}. Lisa konto enne: add.py account ..."); return 1
        e = load(path)
        if cmd == "item":
            name, url, kind = (args[1:] + ["", "", "page"])[:3]
            iid = f"{target}/{slug(name)}"
            if any(i.get("id") == iid or (url and i.get("url") == url) for i in e.get("items", [])):
                print(f"Juba olemas {target} all: {name}"); return 0
            e.setdefault("items", []).append(
                {"id": iid, "name": name, "kind": kind, "url": url or None, "visibility": "public",
                 "updated": datetime.date.today().isoformat(), "notes": ""})
            print(f"Lisatud asi {iid}")
        elif cmd == "email":
            email, role = (args[1:] + ["", "login"])[:2]
            if any(i.get("email") == email and i.get("role") == role for i in e.get("identities", [])):
                print(f"Juba olemas: {email} ({role})"); return 0
            e.setdefault("identities", []).append(
                {"email": email, "role": role, "status": "kinnitatud", "visibility": "private", "notes": ""})
            print(f"Lisatud email {target} külge ({role}). Täis aadress jääb privaatsesse kihti.")
        elif cmd == "mirror":
            item_ref, account, url, kind = (args[1:] + ["", "", "", "duplikaat"])[:4]
            it = next((i for i in e.get("items", []) if i.get("id") == item_ref or i.get("name") == item_ref), None)
            if not it:
                print(f"Ei leia asja {item_ref} olemi {target} all"); return 1
            if any(m.get("account") == account and m.get("url") == url for m in it.get("mirrors", [])):
                print("Peegel juba olemas"); return 0
            it.setdefault("mirrors", []).append({"account": account, "url": url, "kind": kind})
            print(f"Lisatud peegel: {it['name']} -> {account}")
        else:
            who, role = (args[1:] + ["", "member"])[:2]
            if any(m.get("who") == who for m in e.get("members", [])):
                print(f"Juba liige: {who}"); return 0
            e.setdefault("members", []).append({"who": who, "role": role, "notes": ""})
            print(f"Lisatud liige {who} rolliga {role} -> {target}")
        e["updated"] = stamp(f"Lisamine add.py-ga ({cmd}).")
        save(path, e)
    else:
        print(__doc__); return 2
    return 0 if rebuild() else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
