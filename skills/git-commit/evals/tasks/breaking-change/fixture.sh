#!/usr/bin/env bash
set -euo pipefail
git init -q .
git config user.email eval@example.invalid
git config user.name "eval"
git config commit.gpgsign false
printf '%s' "module.exports={getUser(id){return id;}};\n" > api.js
git add -A
git -c user.email=eval@example.invalid -c user.name=eval commit -qm "initial"
# aplicar cambio a evaluar
printf '%s' "module.exports={getUser(id,opts){return id;}};\n" > api.js
git add -A || true
