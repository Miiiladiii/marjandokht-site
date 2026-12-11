#!/usr/bin/env python3
"""Make the static copy (products.json + images/) match what the admin panel saved, so every mirror shows the same."""
import json,os,urllib.request
A="https://marjandokht-api.atremandegar.workers.dev";UA={"User-Agent":"Mozilla/5.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
try: api=json.loads(get(A+"/api/products"))
except Exception as e: print("sync skipped (API unreachable):",e); raise SystemExit(0)
if not api: raise SystemExit(0)
old={}
for p in json.load(open("products.json")):
    for u in p["images"]: old[os.path.basename(u.split("?")[0])]=u
n=0
for p in api:
    new=[]
    for u in p["images"]:
        b=os.path.basename(u.split("?")[0])
        if b in old: new.append(old[b]); continue
        if u.startswith("http"):
            data=get(u)
            if data[:2]==b"\xff\xd8" and len(data)>5000: open("images/"+b,"wb").write(data); new.append("images/"+b); n+=1; continue
        new.append(u)
    p["images"]=new
json.dump(api,open("products.json","w"),ensure_ascii=False,indent=1)
print("synced",len(api),"products,",n,"new images")
