#!/bin/bash
# Full pre-release check. Must print "ALL OK" before anything is shown to Marjan.
cd "$(dirname "$0")"; fail=0
bad(){ echo "FAIL: $1"; fail=1; }
for B in https://marjandokht.atremandegar.workers.dev https://miiiladiii.github.io/marjandokht-site; do
 for p in "" admin.html send.html style.css sw.js site.json products.json; do
  c=$(curl -sL -o /dev/null -m 15 -w "%{http_code}" "$B/$p"); [ "$c" = 200 ] || bad "$B/$p -> $c"; done
 # every product image loads, is a real jpeg, correct size, not tiny
 python3 - "$B" <<'PY' || fail=1
import json,sys,urllib.request,struct
B=sys.argv[1]
def U(u):
    import time
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20)
        except Exception as e:
            if k==2: raise
            time.sleep(2)
P=json.loads(U(B+"/products.json").read());ok=True
S=json.loads(U(B+"/site.json").read())
if not S.get("whatsapp","").startswith("98") or len(S["whatsapp"])!=12: print("FAIL whatsapp number",S.get("whatsapp"));ok=False
for p in P:
    if not p["title"] or not p["images"]: print("FAIL product incomplete",p["id"]);ok=False
    for i in p["images"]:
        d=U(B+"/"+i).read()
        if d[:2]!=b"\xff\xd8" or len(d)<20000: print("FAIL bad image",i,len(d));ok=False
        if i.startswith("images/"):
            for v in (i.replace(".jpg",".webp").split("?")[0], i.replace("images/","images/t/").replace(".jpg",".webp").split("?")[0]):
                try:
                    w=U(B+"/"+v).read()
                    if w[:4]!=b"RIFF" or len(w)<3000: print("FAIL bad webp",v);ok=False
                except Exception: print("FAIL missing webp",v);ok=False
print(B,"products:",len(P),"images ok" if ok else "PROBLEMS")
sys.exit(0 if ok else 1)
PY
done
# CSS guard: a later "background:" shorthand on .ph would wipe the photo size (this broke the photos once)
[ "$(grep -c '\.card \.ph{background:' style.css)" -le 1 ] || bad "style.css: .ph background shorthand overridden"
# local files must equal live files
for f in index.html admin.html send.html style.css products.json site.json sw.js; do
 a=$(curl -sL -m 15 https://marjandokht.atremandegar.workers.dev/$f | md5); b=$(md5 -q $f); [ "$a" = "$b" ] || bad "live $f differs from local (not deployed?)"; done
# order/send API: submit test, read back, delete
A=https://marjandokht-api.atremandegar.workers.dev; K=$(cat ~/.config/marjandokht/admin_key)
[ "$(curl -s -m 15 -X POST $A/api/submit -H 'content-type: application/json' -d '{"type":"feedback","desc":"selftest"}')" = '{"ok":true}' ] || bad "api submit"
key=""; for i in $(seq 1 15); do key=$(curl -s -m 15 $A/api/list -H "x-key: $K" -A m | python3 -c "import sys,json;print(([x['key'] for x in json.load(sys.stdin) if x.get('desc')=='selftest']+[''])[0])" 2>/dev/null); [ -n "$key" ] && break; sleep 3; done
if [ -n "$key" ]; then curl -s -m 15 -X DELETE "$A/api/del?key=$key" -H "x-key: $K" -A m >/dev/null; else bad "api list (submission not readable)"; fi
[ $fail = 0 ] && echo "ALL OK" || echo "PROBLEMS FOUND"
