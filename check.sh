#!/bin/bash
# Health check of every mirror; prints OK/FAIL with response time.
for u in https://miiiladiii.github.io/marjandokht-site/ https://marjandokht.atremandegar.workers.dev/ https://marjandokht-api.atremandegar.workers.dev/api/list; do
 r=$(curl -s -o /dev/null -m 10 -w "%{http_code} %{time_total}s" "$u"); echo "$u -> $r"; done
