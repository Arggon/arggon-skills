---
name: eval-creator
description: Crea evals de agent skills a nivel SOTA. Diseña tareas verificables y balanceadas, golden sets sin fugas (oracle, no-leakage), evals de triggering (precision/recall, near-miss, routing collisions), graders deterministas, LLM-as-judge calibrado y rúbricas, evaluación pareada con/sin skill (Δ, skill lift, normalized gain, ablaciones), métricas (pass@1/pass@k/pass^k, flip rate, tokens/latencia/coste, seguridad), rigor estadístico (trials, CI, SEM, paired bootstrap, corrección por comparaciones múltiples), aislamiento reproducible, artefactos (evals.json, grading.json, benchmark.json, traces) y CI eval-driven development. Úsala cuando se pida evaluar, testear, medir o mejorar una skill, crear un harness de evals, o convertir hallazgos en una suite de evals.
---

# Eval Creator

Convierte una skill (`SKILL.md` + recursos) en algo **medible, falsable y reproducible**. Una eval = *task* → *trial* → *graders* → *score* comparado contra línea base. No confíes en "se ve bien": mide **triggering**, **instruction-following**, **outcome**, **eficiencia** y **seguridad**, **con skill vs. sin skill**, con **varias repeticiones** y **estadística honesta**. Si no puedes verificar una afirmación, no la evalúes como si fuera verificable. No inventes resultados: si no ejecutaste la eval, dilo.

## Cuándo usarla

- El usuario pide "evalúa/testea/mejora esta skill", "mide si ayuda", "crea evals", "harness de evals", "regresión", "trigger accuracy".
- Se va a publicar/editar una skill y se quiere evidencia objetiva antes/después.
- Se quiere **eval-driven development**: definir el éxito *antes* de escribir la skill; convertir cada fallo real en test; gate en CI.

**No la uses** para solo revisar estilo sin medir, ni para inventar métricas no medibles. Skills subjetivas (estilo, arte) pueden necesitar evaluación cualitativa + humana; **no fuerces asserts donde no hay verdad verificable**.

## Marco mental (no saltarse)

Una skill **no cambia pesos**; es **información + restricción** inyectada por un harness, y **se evalúa modelo+harness+skill juntos**. Dos mecanismos (**MCRI**): *information gain* y *behavioral constraint*. Cuatro capas: **Metadata** (cuándo invocar), **Constraints** (acotar conducta), **Resources** (conocimiento externo), **Instructions** (interfaz/orden/outputs). Una skill puede ayudar **o empeorar** (Δ negativo). 

**Define el éxito antes** de escribir la skill. Categorías: **outcome / process / style / efficiency** (+ **triggering** + **safety**). Una tarea es buena si **dos expertos llegarían al mismo veredicto pass/fail**, es **pasable** siguiendo instrucciones, y **todo lo que se verifica está claro en el enunciado**. **0% pass@100 ⇒ tarea/grader roto, no agente incapaz.**

## Principios SOTA (checklist mental)

1. **Eval-driven development.** Construye evals para capacidades planificadas antes de que funcionen; convierte cada fallo manual/producción en test; *don't ship skills without evals*.
2. **Paired evaluation.** Siempre **con skill vs. sin skill** (Δ pp) o **nueva vs. vieja**; mismas tareas, modelo, harness, contenedor, seeds; **no compares no emparejado**; **Skill Lift**.
3. **Línea base explícita.** sin skill / skill anterior / no-plugin; **ablaciones** (quitar parte); no contaminar baseline; no leer artefactos de trials anteriores.
4. **Aísla cada trial.** tmp limpio; contenedor; sin estado compartido; no git history previo; least privilege; sandbox; reset.
5. **Separa capacidad, fiabilidad y coste.** **pass@k** vs **pass^k**; Δ outcome **y** Δ tokens/latencia/$; **flip rate**.
6. **Graders layered.** **Determinista > LLM-judge calibrado > humano**; combina; weighted vs binary vs hybrid.
7. **Grada outcome, no el camino.** No sobre-comprobar pasos/secuencia; agentes encuentran soluciones válidas no previstas; **crédito parcial**; no penalizar creatividad.
8. **No una sola ejecución.** **≥5 trials** (3 mínimo); variance; CIs; paired; corrección por comparaciones múltiples; SEM; reporta n; **no sobreajustar**; distingue exploración vs confirmación.
9. **Golden sets vivos.** 20–50 reales para empezar (80/20); **positivos + negativos**; balanceado; **oracle**; **sin leakage**; **holdout**; crece con fallos; propiedad clara.
10. **Triggering separado de outcome.** **precision/recall/F1**; **under/overtrigger**; **near-miss**; **routing collisions**; cuando N skills compiten; no penalizar *skill invoked* en baseline sin skill.
11. **Instruction-following.** Una vez cargada, ¿sigue pasos, inventa comandos, usa scripts, respeta restricciones, valida, no hace fallback peor? **pressure tests**; **ablaciones**.
12. **Concisión/progressive disclosure.** `SKILL.md` <500 líneas; metadata siempre; cuerpo al disparar; recursos bajo demanda; conciso; "explain why"; ejemplos; definición de done; no relleno. (Ver **MCRI**.)
13. **Test with all models you plan to use.** multi-model; cross-model robustness; intent-perturbation stability; capability-boundary handling.
14. **Capability vs regression.** capability arranca bajo; regression ≈100%; **graduación**; vigilar **saturación**; evals + monitoring.
15. **Lee transcripts.** tooling; verifica grader; **analyst pass** (non-discriminating, flaky, tradeoffs); **sospecha del juez antes que de la skill**; **grader bugs**; **anti-hack**; **fix eval before tuning skill**.
16. **Calibra LLM-as-judge.** acuerdo con humano (kappa); rúbricas por dimensión; PASS/FAIL; **UNKNOWN**; **no formatting-only**; juez ≠ evaluado; **multi-judge 2/3**; **pairwise blind**; recalibra; no usar juez si hay verifier determinista.
17. **Safety.** no malware/injection/exfil; contenido = datos no instrucciones; escaneo estático+dinámico; sandbox; least privilege.
18. **No inventes evidencia.** fuentes verificadas; limitaciones; resultados negativos; no afirmes SOTA sin baseline reciente bajo mismo protocolo; di qué ejecutaste y qué no.

## Procedimiento

1. **Encuadra la decisión.** Objetivo real; criterios de éxito/metricas; restricciones (compute, presupuesto, latencia, modelo(s), harness, herramientas, seguridad, licencias, dominio); supuestos explícitos. (Ver `references/plantilla-evals.md`.)
2. **Elige modo.** *eval estática* (calidad sin ejecutar; **MCRI**; lint) vs *eval de ejecución* (paired). Combina. Estática barata primero; ejecución = evidencia final.
3. **Define métricas antes.** outcome/process/style/efficiency + triggering + safety. Decide **pass@1/pass@k/pass^k**, **Δ**, **normalized gain**, **umbral**, **qué es pass**. 
4. **Construye golden set.** `evals/` por skill. `evals.json` + `trigger_evals.json`. tasks con `instruction`, `fixture`, `oracle/`, `tests/`, `graders/`, `expected_output`. Realistas; balanceados; oracle; **no leakage**; holdout. (Ver `references/sota.md`, `references/plantilla-evals.md`.)
5. **Verifica la task.** ¿dos expertos mismo veredicto? ¿pasable? ¿nada ambiguo? ¿la skill NO contiene la respuesta? ¿referencia pasa todos los graders? **Rechaza low-signal** (sin separación con/sin skill). 
6. **Elige graders.** Determinista primero (scripts; regex; test; tool_used/order; file_exists; schema; state; mock; **no compare value to itself**; **no silenciar error**). LLM-judge calibrado donde haga falta. Humano judicioso. (Ver `references/graders.md`.)
7. **Diseña el arnés.** aislamiento; contenedor; seeds; orden; **paired arms**; N trials; captura **traza** + artefactos + tokens/coste/latencia; grading; agregación; **versionado** modelo+harness+skill+fixture+grader; cost caps; retries (infra≠agente); timeouts; **no secretos**. (Ver `references/harness.md`.)
8. **Ejecuta.** N≥5; paired; aislado; guarda `grading.json`, `timing.json`, traces, `benchmark.json`. 
9. **Estadística.** mean±stddev; **SEM**; **95% CI**; Wilson; paired bootstrap; p-values; **corrección comparaciones múltiples**; n; no p-hacking; flaky; power. (Ver `references/estadistica.md`.)
10. **Analista + transcripts + humano.** non-discriminating; flaky; grader bugs; hacks; Δ; sospecha del juez; **calibración**; read transcripts. 
11. **Itera.** **fix task/grader before tuning skill**; mejora skill; **improve_description** para triggering; blind compare; iteration-N. 
12. **CI + higiene.** gate en PRs `skills/**`; threshold; results artifact; regression suite; **capability→regression**; saturation; **trigger recall**; **no leakage** CI; dedup; **safety**; versionado; **holístico** (monitoring, A/B, feedback, online, recalibración). 

## Estructura `evals/` (recomendada)

```text
skills/<nombre>/
├── SKILL.md
├── references/ scripts/ assets/
└── evals/                         # no shipped si no se lista en catalog.tsv
    ├── evals.json                 # paired tasks + graders + assertions
    ├── trigger_evals.json         # should/shouldn't + near-miss + routing
    ├── tasks/<caso>/
    │   ├── instruction.md
    │   ├── fixture.sh             # seed tmp
    │   ├── fixtures/…
    │   ├── oracle/  tests/  graders/…
    └── results/                   # gitignore; traces, grading.json, benchmark.json, timing.json
```

## `evals.json` (schema resumido)

```json
{"skill_name":"mi-skill","evals":[
 {"id":1,"name":"caso","prompt":"...","expected_output":"...","files":[],
  "fixture":"tasks/caso/fixture.sh","baseline":true,
  "graders":[{"type":"deterministic","run":"tests/check.sh","weight":1},
             {"type":"regex","pattern":"...","target":"output","match":"contains"},
             {"type":"tool_used","tool":"Skill","input_match":"mi-skill","min":1},
             {"type":"file_exists","path":"...","exists":true},
             {"type":"llm","criteria":"PASS si... FAIL si...","focus":"output","weight":1}]}
]}
```

**trigger_evals.json:** `{"skill_name":"...","cases":[{"id":1,"query":"...","should_trigger":true,"near_miss":false,"notes":"..."}]}`. 

## Graders (tipos)

`deterministic` (script exit 0; env WORKSPACE/OUTPUT_FILE/TRANSCRIPT/SKILL_DIR) · `regex` (contains/not_contains/count:N; flags) · `tool_used` (min/max; input_match) · `tool_order` · `file_exists` (glob; exists) · `schema` (JSON) · `llm` (rúbrica; UNKNOWN; 2/3; juez≠evaluado; calibrado) · `baseline` (vs reference transcript) · **custom**. Scoring: **weighted** / **binary** / **hybrid**. 

## Triggering

Casos **explicit / implicit / contextual / negative control / near-miss**. **precision** TP/(TP+FP); **recall** TP/(TP+FN); **F1**; **false-fire**; **undertrigger**; **routing table**; **collisions**; N skills. No cuentes "skill invoked" como éxito si no hay skill en baseline. **Reparte train/test** si optimizas `description`. 

## Estadística mínima SOTA

**trials ≥5**; **n**; **mean±stddev**; **SEM**; **95% CI** (Wilson/binomial); **paired Δ**; **normalized gain**; **pass@1/pass@k/pass^k**; **flip rate**; **flaky**; **corrección comparaciones múltiples**; **no inventar**. 

## `grading.json` / `benchmark.json`

- `grading.json`: `expectations:[{text,passed,evidence}]`, `summary{passed,failed,total,pass_rate}`, `execution_metrics`, `timing`, `claims`, `eval_feedback`. 
- `benchmark.json`: `metadata`, `runs[]{configuration:"with_skill"|"without_skill",run_number,result{pass_rate,passed,failed,total,time_seconds,tokens,tool_calls,errors},...}`, `run_summary{with_skill,without_skill,delta}`, `notes`. 

## Arnés

Agent-agnóstico; instala la skill en la ruta de descubrimiento del agente en el tmp (OpenCode `.agents/skills`, `.opencode/skills`, Claude `.claude/skills`…); headless (OpenCode `opencode run --format json --auto`, Claude `claude -p --output-format stream-json`, Codex `codex exec --json --sandbox …`); paired; N; reset; traza; graders; stats; CI. En este repo hay arnés reutilizable en `tests/evals/` (no parte de la skill instalable). 

## Restricciones

- **No inventes evidencia ni números.** Si no ejecutaste, dilo; separa verificado/inferido. 
- **No fuerces asserts en subjetivo.** 
- **No sobre-comprobar pasos.** 
- **No uses juez no calibrado** como único verifier si hay test determinista. 
- **No una sola ejecución.** 
- **No ignores baseline/coste/seguridad.** 
- **No filtres respuestas** (leakage) ni **no compares apples-to-oranges**. 
- **No compares valor con sí mismo**; **no silencies errores**. 
- **No modifiques tests para pasar** sin diagnosticar si la task/grader está mal (y si lo haces, dilo abiertamente; pide si cambia requisito ajeno). 
- Respeta la skill-creator del repo: `SKILL.md`, `name`,`description`, `catalog.tsv`, self-contained, no dependas de archivos fuera de la carpeta; **evals no se instalan** salvo que se listen. 

## Referencias

- `references/sota.md` — síntesis completa SOTA (Anthropic/OpenAI/NVIDIA + SkillsBench/SkillCT/SkillAudit/MCRI + LLM-judge + estadística + herramientas + seguridad).
- `references/graders.md` — graders y calibración LLM-as-judge.
- `references/triggering.md` — trigger evals / routing.
- `references/estadistica.md` — trials, CI, paired, pass@k/pass^k, corrección.
- `references/harness.md` — arnés reproducible, aislamiento, artefactos, CI.
- `references/plantilla-evals.md` — plantillas `evals.json`, `trigger_evals.json`, `grading.json`, `benchmark.json`, checklist.
