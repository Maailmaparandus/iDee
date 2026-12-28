#!/usr/bin/env python3
"""Deploy uuringud/ to Vercel project idee-uuringud (team eesti1) via upload_file SHA.

Why parts: the connector CLI passes arguments as one argv string (kernel limit
~128KB), so a >97KB file cannot be base64-uploaded in one call. Full-data
index.html is ~137KB. Solution: upload index in 2 parts via upload_file SHA,
deployment buildCommand cats them into index.html (served single file, static,
no JS needed), then project buildCommand is reset to null so future plain
deploys are unaffected. All vana-v*.html uploaded as-is via SHA.
"""
import base64, hashlib, json, pathlib, subprocess, sys

SRC = pathlib.Path(__file__).parent
PROJECT = "idee-uuringud"

def call(name, args):
    r = subprocess.run(["/opt/hatch/bin/vercel", "call-tool", "--name", name,
                        "--arguments-json", json.dumps(args)], capture_output=True, text=True)
    print(name, "rc", r.returncode, (r.stdout + r.stderr)[:300].replace("\n", " "))
    if r.returncode != 0:
        sys.exit(f"{name} failed")
    return r.stdout

def upload(name, data):
    sha = hashlib.sha1(data).hexdigest()
    call("upload_file", {"slug": "eesti1", "contentLength": len(data),
                         "xVercelDigest": sha, "requestBody": base64.b64encode(data).decode()})
    print("uploaded", name, len(data), sha[:10])
    return {"file": name, "sha": sha, "size": len(data)}

refs, cats = [], []
for f in [SRC / "index.html"] + sorted(SRC.glob("vana-v*.html")):
    data = f.read_bytes()
    if len(data) > 95000:  # split: base64 arg limit
        cut = data.rfind(b"><", 0, len(data) // 2) + 1
        stem = "_" + f.stem.replace("-", "_")
        refs.append(upload(stem + "-p1.txt", data[:cut]))
        refs.append(upload(stem + "-p2.txt", data[cut:]))
        cats.append(f"cat {stem}-p1.txt {stem}-p2.txt > {f.name}")
    else:
        refs.append(upload(f.name, data))
print("build cats:", cats)
out = call("create_deployment", {"slug": "eesti1", "requestBody": {
    "name": PROJECT, "project": PROJECT, "target": "production", "files": refs,
    "projectSettings": {"framework": None, "installCommand": None,
                        "buildCommand": " && ".join(cats) or "true",
                        "outputDirectory": "."}}})
print(out[:1200])
# restore project settings so future plain deploys are unaffected
call("update_project", {"idOrName": PROJECT, "slug": "eesti1",
                        "requestBody": {"buildCommand": None, "outputDirectory": None}})
print("buildCommand reset to null")
