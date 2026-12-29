#!/usr/bin/env python3
"""Foot-in-the-door publish package generator. DRAFTS ONLY - publishes nothing.
Reads data/varavad-register.json, writes MCP server.json drafts, DCAT-AP JSON-LD,
OpenAPI spec, llms.txt, sitemap.xml, checklists into this folder."""
import json, pathlib, datetime, html
from zoneinfo import ZoneInfo
HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[2]
reg = json.load(open(ROOT/"data/varavad-register.json"))
gates = reg["gates"]
now = datetime.datetime.now(ZoneInfo("Europe/Tallinn")).strftime("%Y-%m-%d")
BASE = "https://idee-varavad-eesti1.vercel.app"
KASUTUS = "https://idee-varavad-kasutus-eesti1.vercel.app"

# 1) MCP server.json drafts (two namespace options)
common = {
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
  "description": "Search 35 verified data gates: capabilities, MCP/API, licence, access cards.",
  "version": "0.1.0",
  "repository": {"url": "https://github.com/Maailmaparandus/iDee", "source": "github"},
  "remotes": [{"type": "streamable-http", "url": BASE + "/api/mcp"}],
  "_meta": {"io.modelcontextprotocol.registry/publisher-provided": {
    "status": "DRAFT not published 2026-12-29",
    "tools": ["search_gates", "get_gate", "list_access_cards"],
    "read_only": True, "anonymous": True}}
}
assert len(common["description"]) <= 100
for fname, name in [("server.github-namespace.json", "io.github.maailmaparandus/varavad"),
                    ("server.domain-namespace.json", "ee.startupideas/varavad")]:
    d = dict(common); d["name"] = name
    (HERE/fname).write_text(json.dumps(d, ensure_ascii=False, indent=1))

# 2) DCAT-AP JSON-LD feed: catalogue + one dataset (the register itself) + distributions
dcat = {
 "@context": {"dcat": "http://www.w3.org/ns/dcat#", "dct": "http://purl.org/dc/terms/",
   "foaf": "http://xmlns.com/foaf/0.1/", "vcard": "http://www.w3.org/2006/vcard/ns#"},
 "@type": "dcat:Catalog",
 "@id": BASE + "/#catalog",
 "dct:title": [{"@value": "Väravate kataloog (Arvutiministeerium)", "@language": "et"},
               {"@value": "Catalogue of data gates", "@language": "en"}],
 "dct:description": [{"@value": "35 verified data gates (EE/EU/world): capabilities, API/MCP, licence, deep matrix, access cards. Draft DCAT-AP feed, not yet registered.", "@language": "en"}],
 "dct:publisher": {"@type": "foaf:Organization", "foaf:name": "Startupideas / iDee (Arvutiministeerium)"},
 "dct:issued": "2026-12-29", "dct:modified": now,
 "dcat:dataset": [{
   "@type": "dcat:Dataset", "@id": BASE + "/#varavad-register",
   "dct:identifier": "idee-varavad-register",
   "dct:title": [{"@value": "Väravate register: 35 väravat süvamaatriksiga", "@language": "et"}],
   "dct:description": [{"@value": "Machine register of 35 data gates with verified capabilities, modes, licences, history and passive fingerprint. Checked 2026-12-29.", "@language": "en"}],
   "dcat:keyword": ["data portals", "MCP", "API", "open data", "Estonia", "catalogue"],
   "dct:language": ["http://publications.europa.eu/resource/authority/language/EST",
                    "http://publications.europa.eu/resource/authority/language/ENG"],
   "dct:accrualPeriodicity": "http://publications.europa.eu/resource/authority/frequency/IRREG",
   "dcat:landingPage": BASE + "/",
   "dcat:distribution": [
     {"@type": "dcat:Distribution", "dct:title": "register.json",
      "dcat:accessURL": BASE + "/register.json", "dcat:downloadURL": BASE + "/register.json",
      "dct:format": "http://publications.europa.eu/resource/authority/file-type/JSON"},
     {"@type": "dcat:Distribution", "dct:title": "register.txt",
      "dcat:accessURL": BASE + "/register.txt",
      "dct:format": "http://publications.europa.eu/resource/authority/file-type/TXT"},
     {"@type": "dcat:Distribution", "dct:title": "RSS feed",
      "dcat:accessURL": BASE + "/feed.xml",
      "dct:format": "http://publications.europa.eu/resource/authority/file-type/RSS"}],
   "dcat:contactPoint": {"@type": "vcard:Organization", "vcard:fn": "Startupideas / iDee",
     "vcard:hasURL": BASE + "/"}
 }],
 "dcat:service": [{
   "@type": "dcat:DataService", "@id": BASE + "/api/mcp",
   "dct:title": "Väravate MCP (draft, read-only)",
   "dcat:endpointURL": BASE + "/api/mcp",
   "dct:description": "Planned anonymous read-only MCP: search_gates, get_gate, list_access_cards. Not yet deployed."}]
}
(HERE/"dcat-ap-feed.jsonld").write_text(json.dumps(dcat, ensure_ascii=False, indent=1))

# 3) OpenAPI 3.1 draft
gate_props = {k: {"type": "string"} for k in
  ["id","name","country","url","catalogue_what","api_url","licence","checked","operator","counts"]}
gate_props.update({"machine": {"type": "array", "items": {"type": "string"}},
  "modes": {"type": "array", "items": {"type": "string"}},
  "anonymous_read": {"type": "boolean"}, "auth_write": {"type": "boolean"},
  "offline_export": {"type": "boolean"}})
openapi = {
 "openapi": "3.1.0",
 "info": {"title": "Väravate kataloog API (draft)", "version": "0.1.0",
   "description": "Read-only anonymous API over 35 verified data gates. DRAFT 2026-12-29, endpoints not yet deployed; static register.json is live today at " + BASE + "/register.json",
   "contact": {"name": "Startupideas / iDee", "url": BASE + "/"},
   "license": {"name": "CC BY 4.0 (proposed, owner to confirm)"}},
 "servers": [{"url": BASE + "/api", "description": "Planned Vercel function base"}],
 "paths": {
  "/gates": {"get": {"operationId": "searchGates", "summary": "Search/list gates",
    "parameters": [
      {"name": "q", "in": "query", "schema": {"type": "string"}, "description": "free text, diacritic-folded"},
      {"name": "country", "in": "query", "schema": {"type": "string"}, "example": "EE"},
      {"name": "mode", "in": "query", "schema": {"type": "string"}, "example": "MCP"},
      {"name": "anonymous", "in": "query", "schema": {"type": "boolean"}}],
    "responses": {"200": {"description": "gate list", "content": {"application/json":
      {"schema": {"type": "object", "properties": {"count": {"type": "integer"},
        "gates": {"type": "array", "items": {"$ref": "#/components/schemas/Gate"}}}}}}}}}},
  "/gates/{id}": {"get": {"operationId": "getGate", "summary": "One gate, full deep matrix",
    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "string"},
                    "example": "ee-andmed-eesti"}],
    "responses": {"200": {"description": "gate", "content": {"application/json":
                    {"schema": {"$ref": "#/components/schemas/Gate"}}}},
                  "404": {"description": "unknown gate id"}}}},
  "/access-cards": {"get": {"operationId": "listAccessCards",
    "summary": "Access-card matrix (account x gate, no secret values)",
    "responses": {"200": {"description": "cards", "content": {"application/json":
      {"schema": {"type": "object"}}}}}}}},
 "components": {"schemas": {"Gate": {"type": "object", "required": ["id", "name", "country", "url"],
   "properties": gate_props, "additionalProperties": True}}}}
(HERE/"openapi.json").write_text(json.dumps(openapi, ensure_ascii=False, indent=1))

# 4) llms.txt + sitemap.xml (additions for both pages)
llms = f"""# Väravate kataloog ja kasutus (Arvutiministeerium)

> Catalogue of 35 verified data gates (Estonia, EU, neighbours, world) with deep matrix:
> capabilities, API/MCP/SPARQL/RSS modes, licence, history, passive fingerprint, access cards.
> Companion page explains how to use each gate, send data, and what to preserve.
> Machine data beside every page. Checked 2026-12-29. Estonian first, English summaries.

## Kataloog
- [Väravate kataloog]({BASE}/): 35 gates, search and filters, deep matrix per gate
- [register.json]({BASE}/register.json): full machine register
- [register.txt]({BASE}/register.txt): raw text register
- [RSS]({BASE}/feed.xml): gate feed
- [access-cards.json]({BASE}/access-cards.json): account x gate access matrix, no secrets

## Kasutus
- [Väravate kasutus]({KASUTUS}/): how to use, send, preserve; publish-ourselves routes; discoverability chain
- [kasutus register.json]({KASUTUS}/register.json): usage register
- [kasutus RSS]({KASUTUS}/feed.xml): usage feed

## Optional
- Old versions vana-v1.html ... on both sites, labelled, kept as history.
"""
(HERE/"llms.txt").write_text(llms)
urls = [BASE+"/", BASE+"/register.json", BASE+"/register.txt", BASE+"/feed.xml",
        BASE+"/access-cards.json", KASUTUS+"/", KASUTUS+"/register.json",
        KASUTUS+"/register.txt", KASUTUS+"/feed.xml"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    sm.append(f"<url><loc>{html.escape(u)}</loc><lastmod>{now}</lastmod></url>")
sm.append("</urlset>")
(HERE/"sitemap.xml").write_text("\n".join(sm))
print("package built", now, "gates", len(gates), "files:",
      sorted(p.name for p in HERE.iterdir()))
