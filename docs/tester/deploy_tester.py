#!/usr/bin/env python3
import base64, hashlib, json, pathlib, subprocess, sys
SRC = pathlib.Path(__file__).parent
PROJECT = "idee-tester"
def call(name, args):
    r = subprocess.run(["/opt/hatch/bin/vercel","call-tool","--name",name,
        "--arguments-json",json.dumps(args)],capture_output=True,text=True)
    print(name,"rc",r.returncode,(r.stdout+r.stderr)[:500].replace("\n"," "))
    if r.returncode: sys.exit(name+" failed")
    return r.stdout
def upload(name,data):
    sha=hashlib.sha1(data).hexdigest()
    call("upload_file",{"slug":"eesti1","contentLength":len(data),
        "xVercelDigest":sha,"requestBody":base64.b64encode(data).decode()})
    return {"file":name,"sha":sha,"size":len(data)}
refs=[]
for rel in ["index.html","register.json","api/test.js"]:
    refs.append(upload(rel,(SRC/rel).read_bytes()))
out=call("create_deployment",{"slug":"eesti1","requestBody":{
  "name":PROJECT,"project":PROJECT,"target":"production","files":refs,
  "projectSettings":{"framework":None,"installCommand":None,"buildCommand":"true","outputDirectory":"."}}})
print(out[:1200])
call("update_project",{"idOrName":PROJECT,"slug":"eesti1",
  "requestBody":{"buildCommand":None,"outputDirectory":None,
                 "ssoProtection":None}})
print("deployed",PROJECT)
