#!/usr/bin/env python3
"""Upload current local products + images to the live API (one-time seed; the admin panel does this later)."""
import json,os,urllib.request
A="https://marjandokht-api.atremandegar.workers.dev"
K=open(os.path.expanduser("~/.config/marjandokht/admin_key")).read().strip()
def req(path,data=None,method="GET",ct="application/json"):
    r=urllib.request.Request(A+path,data=data,method=method,headers={"x-key":K,"content-type":ct,"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(r,timeout=30).read()
P=json.load(open("products.json"))
for p in P:
    new=[]
    for im in p["images"]:
        clean=im.split("?")[0]; name=os.path.basename(clean)
        req("/api/img?name="+name,open(clean,"rb").read(),"POST","image/jpeg")
        new.append(A+"/img/"+name)
    p["images"]=new
req("/api/products",json.dumps(P,ensure_ascii=False).encode(),"PUT")
print("seeded",len(P))
