# Rigor estadístico SOTA

## No una ejecución
Agentes no deterministas. 1 run means nothing. Distingue real regression vs noise.

## Trials
≥5; 3; 15; 30 presets; --trials/--n-attempts/--runs; confirm at default before trust; capability vs regression.

## Métricas
- pass rate task-macro; per-domain; per-config.
- paired Δ pp; Skill Lift; normalized gain g=(ps−pv)/(1−pv); interpret junto Δ; ceiling.
- pass@1; pass@k (≥1 en k; ↑k↑; capacidad); pass^k (todos k; ↓k↓; fiabilidad; customer-facing); k=1 iguales; estimador E[C(c,k)/C(n,k)]. flip rate. flip_to_pass/pass_kept/flip_to_fail/fail_kept.
- tokens/cost/latency/turns/tool_calls/errors Δ.

## Incertidumbre
n; mean±stddev; SEM; 95% CI; Wilson; binomial Wald; paired bootstrap; paired design; p-values continuos; corrección comparaciones múltiples (Bonferroni…); no p-hacking/secuencial; no cherry-pick; cluster por task; power; held-out; no training-on-test; juez uncertainty; números con n. Adding Error Bars to Evals arXiv 2411.00640.

## Calidad de datos
task solvable by two experts; oracle passes; no ambiguity; grading bugs; harness constraints; stochastic reproducible; 0% pass@100 ⇒ rota; reject low-signal; no leakage; read transcripts; analyst. REFORMS.

## Capability / regression / saturación
capability starts low; regression ~100%; graduación; saturation→add hard; no trust score until transcripts+grading reviewed.

## Reproducibilidad
version model+harness+skill+fixture+grader+prompt+tools+env+seed+ordering; raw traces; artifacts; results; no inventar; distinguir verificado/inferido; limitaciones.