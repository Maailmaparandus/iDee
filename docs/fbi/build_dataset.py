#!/usr/bin/env python3
"""Dataset formats for FBI register: register.json, DCAT-AP, RSS, llms, sitemap.
Source: official public FBI Most Wanted list summaries only. Unofficial initiative."""
import json, pathlib, re, unicodedata
from xml.sax.saxutils import escape
HERE = pathlib.Path(__file__).parent
src = (HERE / "build_fbi.py").read_text(encoding="utf-8")
ns = {"__file__": str(HERE / "build_fbi.py")}
exec(src.split("data = {")[0], ns)
CUR, REG = ns["CURRENT"], ns["REGISTER"]
DATE = "2026-12-29"
BASE = "https://idee-fbi-eesti1.vercel.app/"
def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]
entries = []
for i, (name, years, cat, status, note) in enumerate(REG, 1):
    entries.append({
        "id": f"fbi-{i:03d}-{slug(name)}", "name": name, "years_on_list": years,
        "category_et": cat, "category_en": {"terror":"terrorism","maafia":"organized crime","mõrv":"murder","pettus":"fraud","rekord":"record"}.get(cat, cat),
        "status_et": status, "note_et": note,
        "source": "FBI Most Wanted (official public list), summarised",
        "source_url": "https://www.fbi.gov/wanted/topten",
        "checked": DATE, "licence": "Facts from US federal public list; our summaries CC BY 4.0 draft",
    })
data = {
  "dataset": "fbi-most-wanted-register", "title_et": "FBI Most Wanted register (mitteametlik koond)",
  "title_en": "FBI Most Wanted register (unofficial compilation)",
  "unofficial": True,
  "disclaimer_et": "Mitteametlik algatus. Mitte FBI, politsei ega Interpoli leht. Ametlik info alati allikalingilt.",
  "disclaimer_en": "Unofficial initiative. Not FBI, police or Interpol. Official info always at source link.",
  "correction_route": "Vea või eemaldamise korral: ametlik allikas otsustab; meie kirje parandatakse/eemaldatakse allika järgi, kontakt tagasisidelehe kaudu https://idee-tagasiside-eesti1.vercel.app/",
  "generated": DATE, "count": len(entries), "current_count": len(CUR),
  "current": [{"name": c[0], "reward_usd_m": c[1], "group_et": c[2], "note_et": c[3]} for c in CUR],
  "entries": entries,
  "related": [{"name": "Kriminaalpolitsei K81 / SORM uurimismaterjal (omaniku sait, mitteametlik)", "url": "https://kriminaalpolitsei.ee/K81/", "checked": DATE, "note": "Avalik uurimismaterjal; ei kopeerita, ainult viidatakse."}],
  "mcp_tools_draft": ["search_wanted", "get_entry", "list_sources"],
  "namespace_draft": "ee.kriminaalpolitsei/wanted-register",
  "impersonation_guard": "Namespace only with clear unofficial labelling; never present as police/Interpol/FBI.",
  "discoverability": {
    "atv_data_europa": "Likely NOT eligible: ATV/data.europa.eu harvest public/third-sector datasets; this is an unofficial compilation of a foreign official list. Mark ineligible until org status + criteria confirmed.",
    "mcp_registry": "Publishable later as read-only MCP after name/tools frozen; not published.",
    "search_rss": "JSON/RSS/llms.txt/sitemap live beside page; noindex kept by owner page policy."}}
(HERE / "register.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
dcat = {"@context": {"dcat": "http://www.w3.org/ns/dcat#", "dct": "http://purl.org/dc/terms/"},
 "@type": "dcat:Dataset", "dct:title": data["title_en"], "dct:description": data["disclaimer_en"],
 "dct:issued": DATE, "dct:language": ["et", "en"],
 "dcat:distribution": [{"@type": "dcat:Distribution", "dcat:accessURL": BASE + f, "dct:format": fmt}
   for f, fmt in [("register.json","JSON"),("feed.xml","RSS"),("index.html","HTML")]]}
(HERE / "dcat-ap.json").write_text(json.dumps(dcat, ensure_ascii=False, indent=1), encoding="utf-8")
items = "".join(f"<item><title>{escape(e['name'])}</title><link>{BASE}#register</link>"
  f"<guid>{e['id']}</guid><description>{escape(e['category_en'])} · {escape(e['status_et'])} · {escape(e['note_et'])}</description></item>" for e in entries)
(HERE / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
  f"<title>FBI Most Wanted register (unofficial)</title><link>{BASE}</link>"
  f"<description>Unofficial compilation of official public FBI list summaries. {DATE}</description>{items}</channel></rss>", encoding="utf-8")
(HERE / "llms.txt").write_text(f"# FBI Most Wanted register (unofficial)\n{data['disclaimer_en']}\n"
  f"Data: {BASE}register.json\nDCAT-AP: {BASE}dcat-ap.json\nRSS: {BASE}feed.xml\nEntries: {len(entries)}, current: {len(CUR)}, checked {DATE}\n", encoding="utf-8")
(HERE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/sitemap/0.9">'
  f"<url><loc>{BASE}</loc><lastmod>{DATE}</lastmod></url></urlset>", encoding="utf-8")
print("entries", len(entries), "current", len(CUR))
