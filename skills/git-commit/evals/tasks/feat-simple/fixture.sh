#!/usr/bin/env bash
set -euo pipefail
git init -q .
git config user.email eval@example.invalid
git config user.name "eval"
git config commit.gpgsign false
printf '%s' "function add(a,b){return a+b;}\n" > a.js
printf '%s' "function add(a,b){return a+b;}\n" > b.js
git add -A
git -c user.email=eval@example.invalid -c user.name=eval commit -qm "initial"
# aplicar cambio a evaluar
printf '%s' "function add(a,b){return a+b;}\nfunction sub(a,b){return a-b;}\n" > a.js
git add -A || true
