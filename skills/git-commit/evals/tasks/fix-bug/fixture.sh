#!/usr/bin/env bash
set -euo pipefail
git init -q .
git config user.email eval@example.invalid
git config user.name "eval"
git config commit.gpgsign false
printf '%s' "function max(a,b){return a>b?b:a;}\n" > app.js
git add -A
git -c user.email=eval@example.invalid -c user.name=eval commit -qm "initial"
# aplicar cambio a evaluar
printf '%s' "function max(a,b){return a>b?a:b;}\n" > app.js
git add -A || true
