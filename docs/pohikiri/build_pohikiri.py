import pathlib, html, json, re
doc=pathlib.Path.home().joinpath("workspace/goals/startupideas-idee-catalogue-build/files/43-mtu-pohikiri-variandid-stiilid-eelarve.md").read_text()
def md(t):
 out=[]
 for line in t.splitlines():
  e=html.escape(line)
  e=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',e)
  if line.startswith('# '): out.append(f"<h1>{e[2:]}</h1>")
  elif line.startswith('## '): out.append(f"<h2>{e[3:]}</h2>")
  elif line.startswith('- '): out.append(f"<p>• {e[2:]}</p>")
  elif line.startswith('|'): out.append(f"<p class=mono>{e}</p>")
  elif line.strip(): out.append(f"<p>{e}</p>")
 return "\n".join(out)
body=md(doc)
page=f"""<!DOCTYPE html><html lang=et><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content=noindex><title>MTÜ põhikiri — variandid, stiilid, eelarve</title><style>body{{font-family:system-ui,sans-serif;font-size:15.5px;line-height:1.5;letter-spacing:.01em;margin:0;padding:12px}}header{{border-bottom:2px solid #333}}nav a{{margin-right:12px}}.cols{{columns:2;column-gap:28px}}@media(max-width:900px){{.cols{{columns:1}}}}p{{max-width:75ch;break-inside:avoid}}h2{{break-after:avoid}}.big{{font-size:19px;line-height:1.6}}.mono{{font-family:monospace;font-size:13px}}</style></head><body><header><p>Versioon 2 · uuendusi 2 · 2026-12-29 · tööversioon, mitte õigusnõu, registrisse esitamata</p><nav><a href="https://idee-juhtpaneel-eesti1.vercel.app/">Juhtpaneel</a><a href="https://idee-baasid-eesti1.vercel.app/">Baasid</a><a href="https://idee-aadressid-eesti1.vercel.app/">Aadressid</a><a href="register.json">register.json</a><a href="pohikiri.txt">pohikiri.txt</a><a href="feed.xml">RSS</a></nav><button onclick="document.body.classList.toggle('big')">Suur kiri</button> <input id=q placeholder="Otsi lehelt" oninput="let v=this.value.toLowerCase();document.querySelectorAll('p,h2').forEach(e=>e.style.display=e.textContent.toLowerCase().includes(v)?'':'none')"></header><main class=cols>{body}</main><footer><p>Versioonid: v1 vana-v1.html (esimene), v2 (kriitiku parandused, stiilitekstid täies mahus). GitHub docs/pohikiri, Drive Startupideas-mirror.</p></footer></body></html>"""
root=pathlib.Path(__file__).parent
assert '★' not in page and '☆' not in page
(root/'index.html').write_text(page)
(root/'pohikiri.txt').write_text(doc)
(root/'register.json').write_text(json.dumps({"version":2,"date":"2026-12-29","variants":["A lühike","B lai"],"styles":7,"budget_lean_eur":"40-170","budget_comfortable_eur":"1150-2300","submitted":False},ensure_ascii=False,indent=1))
(root/'feed.xml').write_text('<?xml version="1.0"?><rss version="2.0"><channel><title>MTÜ põhikiri</title><link>https://idee-pohikiri-eesti1.vercel.app/</link><item><title>v1 variandid stiilid eelarve</title><link>https://idee-pohikiri-eesti1.vercel.app/</link></item></channel></rss>')
(root/'llms.txt').write_text('MTÜ põhikiri variandid stiilid eelarve https://idee-pohikiri-eesti1.vercel.app/ register.json pohikiri.txt')
(root/'sitemap.xml').write_text('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://idee-pohikiri-eesti1.vercel.app/</loc></url></urlset>')
print(len(page))
