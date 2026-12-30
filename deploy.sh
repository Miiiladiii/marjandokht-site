#!/bin/bash
# Publish to every mirror (GitHub Pages + Cloudflare). Run after any change.
cd "$(dirname "$0")"
python3 sync.py
python3 build.py
git add -A && git commit -qm "${1:-update}" ; git push -q
D=/tmp/marjan-dist; rm -rf $D && mkdir -p $D/public
cp _headers $D/public/ 2>/dev/null; cp -R robots.txt sitemap.xml index.html admin.html send.html style.css sw.js site.json products.json images p c $D/public/ 2>/dev/null
cp google*.html $D/public/ 2>/dev/null
python3 tools/build_edge.py $D/public/_arvan.js  # bundle for the Arvan copy (public content only)
cp edge/worker.js $D/worker.js
cat > $D/wrangler.toml <<T
name = "marjandokht"
main = "worker.js"
compatibility_date = "2024-11-01"
workers_dev = true
[assets]
directory = "./public"
binding = "ASSETS"
run_worker_first = true
[[services]]
binding = "API"
service = "marjandokht-api"
T
# custom domain routes only after the zone is active in Cloudflare (touch .domain_live)
[ -f .domain_live ] && cat >> $D/wrangler.toml <<T
[[routes]]
pattern = "marjandokht.ir"
custom_domain = true
[[routes]]
pattern = "www.marjandokht.ir"
custom_domain = true
T
(cd $D && npx --yes wrangler deploy 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E "https://|Error|ERROR")
