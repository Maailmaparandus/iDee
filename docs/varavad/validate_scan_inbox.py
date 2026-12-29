#!/usr/bin/env python3
"""Validate Väravate kataloog scan-inbox records against
data/varavad-scan-inbox.schema.json rules. No third-party scanning here:
this only checks records other services/computers deliver.
Usage: validate_scan_inbox.py FILE.json [FILE2.json ...] | --test"""
import json, re, sys, pathlib

SECRET_PATTERNS = [r"gh[pousr]_[A-Za-z0-9]{20,}", r"sk-[A-Za-z0-9]{20,}",
                   r"AKIA[0-9A-Z]{16}", r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY",
                   r"(?i)(password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S{8,}"]
BASES = {"own-system", "written-authorised", "public-database", "passive-public"}

def validate(rec):
    errs = []
    if not isinstance(rec, dict):
        return ["record is not a JSON object"]
    for k in ["schema_version", "record_id", "source_service", "scanned_at",
              "target", "authorisation", "findings", "raw_file", "licence"]:
        if k not in rec:
            errs.append(f"missing required field: {k}")
    if rec.get("schema_version") != "1.0":
        errs.append("schema_version must be 1.0")
    if not re.match(r"^scan-[a-z0-9][a-z0-9-]{2,80}$", str(rec.get("record_id", ""))):
        errs.append("record_id must match scan-<slug>")
    tgt = rec.get("target") or {}
    if not re.match(r"^[a-z0-9.-]+\.[a-z]{2,}$", str(tgt.get("domain", ""))):
        errs.append("target.domain missing or invalid")
    auth = rec.get("authorisation")
    if not isinstance(auth, dict):
        errs.append("authorisation missing: basis is mandatory, no exceptions")
    else:
        if auth.get("basis") not in BASES:
            errs.append(f"authorisation.basis must be one of {sorted(BASES)}")
        if len(str(auth.get("note", ""))) < 8:
            errs.append("authorisation.note too short: say who authorised / which public source")
        if rec.get("method_tier") == 2 and auth.get("basis") not in ("own-system", "written-authorised"):
            errs.append("tier 2 active scan requires own-system or written-authorised basis")
    raw = rec.get("raw_file") or {}
    if not re.match(r"^[0-9a-f]{64}$", str(raw.get("sha256", ""))):
        errs.append("raw_file.sha256 must be 64 hex chars")
    if not re.match(r"^[A-Za-z0-9._-]+$", str(raw.get("filename", ""))):
        errs.append("raw_file.filename invalid")
    lic = rec.get("licence") or {}
    for k in ("store", "publish"):
        if not isinstance(lic.get(k), bool):
            errs.append(f"licence.{k} must be boolean")
    for p in (rec.get("findings") or {}).get("ports", []):
        if not (isinstance(p.get("port"), int) and 1 <= p["port"] <= 65535):
            errs.append(f"invalid port: {p.get('port')}")
        if p.get("state") not in ("open", "closed", "filtered", "unknown"):
            errs.append(f"invalid port state: {p.get('state')}")
    blob = json.dumps(rec)
    for pat in SECRET_PATTERNS:
        if re.search(pat, blob):
            errs.append(f"secret-shaped value rejected (pattern {pat[:24]}...)")
    return errs

def main(argv):
    if argv == ["--test"]:
        good = json.loads(pathlib.Path(__file__).resolve().parents[2].joinpath(
            "data/scan-inbox/2026-12-29_ee-andmed-eesti_passive-public.example.json").read_text())
        assert validate(good) == [], validate(good)
        bad = json.loads(json.dumps(good)); del bad["authorisation"]
        assert any("authorisation" in e for e in validate(bad)), validate(bad)
        bad2 = json.loads(json.dumps(good)); bad2["findings"]["notes"] = "api_key=abcd1234efgh5678"
        assert any("secret" in e for e in validate(bad2)), validate(bad2)
        bad3 = json.loads(json.dumps(good)); bad3["method_tier"] = 2
        assert any("tier 2" in e for e in validate(bad3)), validate(bad3)
        print("tests 4/4 PASS: valid sample, missing authorisation fails, secret rejected, tier2 gate")
        return 0
    rc = 0
    for f in argv:
        try:
            rec = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
        except Exception as e:
            print(f"{f}: FAIL unreadable JSON: {e}"); rc = 1; continue
        errs = validate(rec)
        if errs:
            rc = 1
            print(f"{f}: FAIL"); [print("  -", e) for e in errs]
        else:
            print(f"{f}: OK {rec['record_id']} basis={rec['authorisation']['basis']}")
    return rc

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
