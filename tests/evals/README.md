# tests/evals — arnés SOTA agent-agnóstico para evals de skills

Implementa los hallazgos de la investigación (ver skill `eval-creator`, `references/harness.md`, `references/sota.md`):

- **Eval-driven development.** Define el éxito antes; convierte cada fallo en test.
- **Eval pareada.** `with_skill` vs `without_skill`; Δ pp; **Skill Lift**; **normalized gain**; **paired bootstrap CI**.
- **N trials aislados.** tmp limpio por trial; sin estado compartido; reset; **≥5** recomendado; **3** en `claude plugin eval`.
- **Métricas.** pass rate; **pass@1/pass@k/pass^k**; **flip rate**; **95% CI (Wilson)**; **mean±stddev**; **SEM**; tokens/coste/latencia/turns; **skill_invoked**.
- **Graders.** `deterministic` (script exit 0; env WORKSPACE/OUTPUT_FILE/TRANSCRIPT/TRANSCRIPT_FILE/SKILL_DIR/TASK_DIR/PROMPT), `regex`, `tool_used`, `tool_order`, `file_exists`, `schema`, `llm` (LLM-as-judge vía `judge_cmd`, PASS/FAIL/UNKNOWN, 2/3; **calibrar con humano**; no usar si hay determinista). **Scoring weighted.** 
- **Trigger evals.** `trigger_evals.json`; precision/recall/F1; false-fire; near-miss; should/shouldn't; N trials; **routing collisions** se inspeccionan en traces. 
- **Agent-agnóstico.** `--agent opencode|claude|codex|command|mock`. Headless. **Aísla**; instala la skill en `.agents/skills/<id>` (excluye `evals/`). 
- **Artefactos.** traces JSONL; outputs; `grading.json`; `timing.json`; `benchmark.json`; `trigger_benchmark.json`; `summary.json`. 
- **No inventa.** Solo reporta lo ejecutado. **CI** `--ci --fail-under`. 

## Uso
```bash
tests/evals/run.sh --skill skills/git-commit --suite skills/git-commit/evals \
  --agent opencode --trials 5 --mode all --baseline without
# sin modelo (prueba del arnés):
tests/evals/run.sh --skill skills/git-commit --agent mock --trials 3 --mock-output 'feat: x'
# solo triggering:
tests/evals/run.sh --skill skills/git-commit --mode trigger --agent opencode
```

Stdlib only (Python 3.10+). No secretos en args. 

## Notas honestas
- **OpenCode** se invoca `opencode run --format json --auto --archived`; detección de skill por `tool:"skill"`. **Claude/Codex** best-effort (no verificado aquí). 
- **arggon-skills** instala en `.agentes/skills`; este arnés instala en `.agents/skills` dentro del tmp de trial (descubrible por OpenCode/Claude/Gemini). Si tu agente usa otra ruta, `--skill-target`. 
- **LLM-judge** requiere `judge_cmd` y **calibración**; no se usa por defecto. 
- No hay custom-code grader en `claude plugin eval`; aquí sí (`deterministic`). 
