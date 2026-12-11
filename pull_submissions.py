#!/usr/bin/env python3
"""Pull Marjan's submissions from the Worker, add products to products.json, print feedback."""
import json, base64, os, urllib.request
A="https://marjandokht-api.atremandegar.workers.dev"
K=open(os.path.expanduser("~/.config/marjandokht/admin_key")).read().strip()
H={"x-key":K,"User-Agent":"marjan-sync"}
def call(path,method="GET"):
    return json.load(urllib.request.urlopen(urllib.request.Request(A+path,headers=H,method=method)))
P=json.load(open("products.json")); P=[p for p in P if not p["id"].startswith("s")]
os.makedirs("images",exist_ok=True)
for s in call("/api/list"):
    if s["type"]=="feedback":
        print("FEEDBACK:",s["desc"]); call("/api/del?key="+s["key"],"DELETE"); continue
    pid="p%d"%s["ts"]; names=[]
    for i,d in enumerate(s["images"],1):
        n=f"images/{pid}-{i}.jpg"; open(n,"wb").write(base64.b64decode(d.split(",",1)[1])); names.append(n)
    P.insert(0,{"id":pid,"title":s["title"],"category":s["category"],"price":s["price"].replace(",","").strip(),"desc":s["desc"],"images":names,"sold":False})
    print("ADDED:",s["title"],len(names),"images"); call("/api/del?key="+s["key"],"DELETE")
json.dump(P,open("products.json","w"),ensure_ascii=False,indent=1)
