#!/bin/bash
# One-shot switch to https://marjandokht.ir (run when the Cloudflare zone is Active)
cd "$(dirname "$0")"
python3 - <<'P'
import json;s=json.load(open('site.json'));s['url']='https://marjandokht.ir';json.dump(s,open('site.json','w'),ensure_ascii=False,indent=2)
P
touch .domain_live
./deploy.sh "switch to marjandokht.ir"
for u in https://marjandokht.ir/ https://www.marjandokht.ir/ http://marjandokht.ir/ https://marjandokht.ir/api/products https://marjandokht.ir/sitemap.xml; do curl -s -o /dev/null -m 20 -w "$u %{http_code} -> %{redirect_url}\n" $u; done
node tools/visual_qa.js /tmp/vqa-domain https://marjandokht.ir/
