#!/bin/bash
# Tell Bing/Yandex about every page in the sitemap. Run after deploy.
cd "$(dirname "$0")/.."
python3 - <<'E'
import re,json,urllib.request
u=re.findall(r'<loc>([^<]+)',open('sitemap.xml').read())
b=json.dumps({"host":"marjandokht.ir","key":"b101f3cae3a1ef1f7ae81744122cce39","urlList":u}).encode()
for h in ("api.indexnow.org","www.bing.com","yandex.com"):
 try:
  r=urllib.request.urlopen(urllib.request.Request(f"https://{h}/indexnow",b,{"content-type":"application/json; charset=utf-8"}),timeout=15);print(h,r.status)
 except Exception as e: print(h,repr(e)[:120])
E
