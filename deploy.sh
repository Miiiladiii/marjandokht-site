#!/bin/bash
# Publish to every mirror. Run after any change.
cd "$(dirname "$0")"
git add -A && git commit -qm "${1:-update}" ; git push -q
rm -rf /tmp/marjan-dist && mkdir /tmp/marjan-dist && cp -R index.html send.html style.css sw.js site.json products.json images /tmp/marjan-dist/ 2>/dev/null
(cd worker && npx --yes wrangler pages deploy /tmp/marjan-dist --project-name marjandokht --branch main --commit-dirty=true 2>&1 | tail -3)
