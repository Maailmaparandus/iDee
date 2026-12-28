#!/usr/bin/env python3
"""Render-check: parse DOM, assert visible text (no JS needed), headings, links."""
import sys, re
from html.parser import HTMLParser
from pathlib import Path

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.text=[]; self.headings=[]; self.links=[]; self.title=""
        self._tag=None; self._skip=0
    def handle_starttag(self,t,a):
        d=dict(a)
        if t in ("script","style"): self._skip+=1
        if t=="a" and d.get("href"): self.links.append(d["href"])
        self._tag=t
    def handle_endtag(self,t):
        if t in ("script","style") and self._skip: self._skip-=1
        self._tag=None
    def handle_data(self,s):
        if self._skip: return
        s=s.strip()
        if not s: return
        self.text.append(s)
        if self._tag=="title": self.title=s
        if self._tag in ("h1","h2","h3"): self.headings.append(s)

CHECKS={
 "uuringud": ["CL03","12 klastrit","144","Viimane jooks","CL12"],
 "ligipaas": ["AI-radarid","idee-deep-research","port-scanner","Radar"],
 "tere": ["Q40","40 küsimust","Põhjatäht"],
}
base=Path.home()/"workspace/startupideas-idee/zip-tests"
ok=True
for name,needles in CHECKS.items():
    for fname in (["index.html"]+sorted(p.name for p in (base/name).glob("vana-*.html"))):
        html=(base/name/fname).read_text(encoding="utf-8")
        p=P(); p.feed(html)
        visible=" ".join(p.text)
        fails=[]
        if len(visible)<2000: fails.append(f"visible text too short {len(visible)}")
        if not p.title: fails.append("no title")
        if len(p.headings)<3: fails.append(f"headings {len(p.headings)}")
        if len(p.links)<5: fails.append(f"links {len(p.links)}")
        for n in needles:
            if n not in visible: fails.append(f"missing {n!r}")
        if fname=="index.html" and "Versioon" not in visible: fails.append("no version badge")
        print(f"{name}/{fname}: {'PASS' if not fails else 'FAIL '+str(fails)} title={p.title!r} visible_chars={len(visible)} headings={len(p.headings)} links={len(p.links)} h1={p.headings[:1]}")
        ok = ok and not fails
sys.exit(0 if ok else 1)
