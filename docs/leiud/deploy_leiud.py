#!/usr/bin/env python3
"""Deploy leiud/ (index + raw feeds) to Vercel project idee-leiud (team eesti1).
Files >95KB split into parts + buildCommand cat. Based on deploy_page.py."""
import base64, hashlib, json, pathlib, subprocess
SRC = pathlib.Path(__file__).parent; PROJECT = "idee-leiud"
def call(name, args):
    r = subprocess.run(["/opt/hatch/bin/vercel", "call-tool", "--name", name,
                        "--arguments-json", json.dumps(args)], capture_output=True, text=True)
    print(name, "rc", r.returncode, (r.stdout + r.stderr)[:300].replace("\n", " "))
    if r.returncode != 0: raise SystemExit(f"{name} failed")
    return r.stdout
def upload(name, data):
    sha = hashlib.sha1(data).hexdigest()
    call("upload_file", {"slug": "eesti1", "contentLength": len(data),
                         "xVercelDigest": sha, "requestBody": base64.b64encode(data).decode()})
    print("uploaded", name, len(data)); return {"file": name, "sha": sha, "size": len(data)}
refs, cats = [], []
for fname in ["index.html", "vana-v1.html", "register.txt", "register.json", "feed.xml", "doc10.md"]:
    data = (SRC / fname).read_bytes()
    if len(data) > 95000:
        parts, stem = [], "_" + fname.replace(".", "_").replace("-", "_")
        for i in range(0, len(data), 90000):
            pn = f"{stem}-p{i//90000+1}.txt"; refs.append(upload(pn, data[i:i+90000])); parts.append(pn)
        cats.append(f"cat {' '.join(parts)} > {fname}")
    else:
        refs.append(upload(fname, data))
refs.append(upload("_build.sh", (" && ".join(cats) or "true").encode()))
out = call("create_deployment", {"slug": "eesti1", "requestBody": {
    "name": PROJECT, "project": PROJECT, "target": "production", "files": refs,
    "projectSettings": {"framework": None, "installCommand": None,
                        "buildCommand": "sh _build.sh", "outputDirectory": "."}}})
if "isError" in out and "true" in out.split("isError")[1][:10]: raise SystemExit("create_deployment error: "+out[:500])
print(out[:1200])
call("update_project", {"idOrName": PROJECT, "slug": "eesti1",
                        "requestBody": {"buildCommand": None, "outputDirectory": None, "ssoProtection": None}})
print("deployed", PROJECT)
