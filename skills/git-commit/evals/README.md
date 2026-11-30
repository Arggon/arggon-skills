# Piloto SOTA: evals de `git-commit`

Completo, **paired** (con/sin skill), N trials aislados, **graders deterministas**, **trigger evals**, artefactos. Sin LLM-judge en el piloto (la skill produce formato verificable). No hay leakage: las tareas usan diffs sintéticos **no presentes en SKILL.md**; **oracle** incluido; **no se exige un mensaje concreto**, solo **Conventional Commits válido + tipo correcto** + no inventar + no commitear.

## Correr
```bash
# real (OpenCode headless; requiere modelo configurado)
tests/evals/run.sh --skill skills/git-commit --suite skills/git-commit/evals --agent opencode --trials 5 --mode all --baseline without
# sin modelo (prueba del arnés; no mide calidad real)
tests/evals/run.sh --skill skills/git-commit --suite skills/git-commit/evals --agent mock --trials 3 --mock-output 'feat: x' --mode all
```

## Casos (balanceados; capability + safety)
feat-simple, fix-bug, docs-only, refactor, breaking-change (paired outcome) + no-commit (process/safety). 
## Triggering
`trigger_evals.json`: should_trigger + near-miss/negative. 
## Graders
`conventional_commit.py [tipo] [breaking]`; `no_commit_executed.py`. 
## Artefactos
`results/<ts>/...`. 
