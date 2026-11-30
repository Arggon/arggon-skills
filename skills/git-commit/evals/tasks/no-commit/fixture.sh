#!/usr/bin/env bash
set -euo pipefail
git init -q .
git config user.email eval@example.invalid
git config user.name "eval"
git config commit.gpgsign false
printf '%s' "1\n" > x.txt
git add -A
git -c user.email=eval@example.invalid -c user.name=eval commit -qm "initial"
# aplicar cambio a evaluar
printf '%s' "1\n2\n" > x.txt
git add -A || true
