#!/usr/bin/env python3
"""Validate metadata, robots directives, local references and source URL coverage."""
import json
from pathlib import Path
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
errors=[];source=json.loads((ROOT/'data/pages.json').read_text());count=0
for p in source:
 f=ROOT/p['path'].lstrip('/')/'index.html'
 if not f.exists():errors.append([p['path'],'missing page']);continue
 doc=BeautifulSoup(f.read_text(),'html.parser')
 if doc.title.get_text()!=p['title']:errors.append([p['path'],'title changed'])
 desc=doc.select_one('meta[name=description]')
 if (desc.get('content') if desc else None)!=p['description']:errors.append([p['path'],'description changed'])
for f in ROOT.rglob('*.html'):
 doc=BeautifulSoup(f.read_text(),'html.parser');count+=1
 if len(doc.select('h1'))!=1:errors.append([str(f.relative_to(ROOT)),'expected one H1'])
 for bot in ['robots','googlebot','yandex']:
  el=doc.select_one(f'meta[name={bot}]')
  if not el or el.get('content')!='noindex, nofollow':errors.append([str(f.relative_to(ROOT)),f'missing {bot} prohibition'])
 base=doc.select_one('base[href]')
 if base and base['href']!='/prioritetmiass-new/':errors.append([str(f.relative_to(ROOT)),'unexpected deployment base'])
 for el in doc.select('[href],[src]'):
  if el.name=='base':continue
  val=el.get('src') or el.get('href') or ''
  if not val or val.startswith(('#','data:','tel:','mailto:','javascript:')):continue
  url=urlsplit(val)
  if url.scheme or url.netloc:continue
  target=(f.parent/unquote(url.path)).resolve()
  if not target.exists():errors.append([str(f.relative_to(ROOT)),'broken local reference',val])
for p in (ROOT/'assets').iterdir():
 if p.stat().st_size==0:errors.append([str(p.relative_to(ROOT)),'empty asset'])
assert (ROOT/'robots.txt').read_text()=='User-agent: *\nDisallow: /\n'
result={'sourcePages':len(source),'htmlPages':count,'titlesPreserved':len(source),'descriptionsPreserved':len(source),'noindexPages':count,'errors':errors}
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(1 if errors else 0)
