# Evals de skills a nivel SOTA — síntesis (2026)

Destilado verificado de fuentes (Anthropic, OpenAI, NVIDIA, papers 2026, tooling). Marca verificado vs inferido. Sin números inventados.

## 1. Qué es una skill y qué se evalúa

Skill = paquete de conocimiento procedimental reutilizable en FS: SKILL.md + scripts/ + references/ + assets/ + metadatos (name,description). No cambia pesos; harness la descubre, carga, expone recursos. Evalúas modelo + harness + skill.

MCRI (arXiv 2610.01506): dos mecanismos — information gain + behavioral constraint; cuatro dims M/C/R/I. MCRI-Eval execution-free (proxy pre-ejecución); downstream = evidencia final.

Progressive disclosure: metadata siempre; SKILL.md al disparar (<500 líneas); recursos bajo demanda. Conciso.

Vocabulario (Anthropic): task/test case; trial; grader; checks/assertions; transcript/trace/trajectory; outcome; evaluation harness; agent harness/scaffold; eval suite; code/model/human graders; capability vs regression; pass@k/pass^k.

## 2. Principios

eval-driven development; definir éxito antes; paired Δ; aislamiento; separar capacidad/fiabilidad/coste; graders layered; outcome no path; ≥5 trials + estadística; golden sets + oracle + no leakage + holdout + balance + low-signal reject; triggering separado; instruction-following; concisión; multi-model; capability→regression; saturation; transcripts + analyst; calibración juez; anti-hack; safety; no inventar. Ver SKILL.md.

## 3. Capas que medir

1. Estática (sin ejecutar): schema; name/description; concisión; ejemplos; restricciones; definición done; referencias; scripts; seguridad; MCRI; NVIDIA Tier1 rubric 9; dedup.
2. Triggering/routing: precision/recall/F1; under/overtrigger; near-miss; routing collisions; N competing; skill invocation rate + CI; explicit/implicit/contextual/negative; no contar skill-invoked sin skill.
3. Instruction-following: step coverage; tool_used/order; no hallucinated; uses scripts; policy; validation; no worse fallback; pressure; ablaciones; baseline vs reference transcript.
4. Outcome: pass rate; task success; exact/fuzzy; tests F2P/P2P; output schema; artifacts; state checks; partial credit; weighted/binary.
5. Eficiencia: tokens in/out/reasoning/cache; coste; latency TTFT/TTLT; turns; tool calls; errors; retries; loops; context overhead; net lift.
6. Robustez/generalización: multi-model; perturbation; boundary; holdout; no leakage; repeated.
7. Seguridad: injection; hidden; unsafe shell; secrets; exfil; dangerous; spec violation; two-stage static+dynamic; sandbox; least privilege.
8. Mantenibilidad: versioning; provenance; reproducibility; ownership; hygiene.

## 4. Eval-driven development

define success early → draft → manual trigger → tasks → paired trials → grade → aggregate → analyst/transcripts → improve task/grader before skill → iterate → capability→regression → CI → monitoring.

Capability vs regression: capability starts low; regression ~100%. Saturation: eval at 100% no capability signal; add harder; don't trust score until read transcripts + inspect grading. 0% pass@100 ⇒ broken task.

## 5. Datos (golden sets)

20–50 real start; 80/20; positives+negatives; balanced; realistic; oracle; no leakage (SkillsBench §3 + M.7; no answer key; no task-specific names/magic; no verbatim oracle; no test leakage; no training-on-test; no git-history leakage; holdout; self-generated inside sandbox can leak); human-authored; no ambiguous; no low-signal; reject toy/classroom; τ-bench user simulation; synthetic + production; versionado.

## 6. Graders + LLM-as-judge

jerarquía; tipos; scoring; calibración; MT-Bench biases position/verbosity/self-preference; UNKNOWN; structured per-dim; isolated judge per dim; 2/3; pairwise blind; reference; multi-judge; human calibration; kappa; ordinal calibration evalstats; analyst; no formatting-only; suspect judge; anti-hack; no compare value to itself. Ver graders.md.

## 7. Estadística

trials; n; mean±stddev; SEM; 95% CI Wilson/binomial; paired; normalized gain; pass@k/pass^k; flip; corrección; no p-hacking; no cherry-pick; no sequential overfit; cluster; power; held-out; juez uncertainty; REFORMS. Ver estadistica.md. Adding Error Bars to Evals arXiv 2411.00640.

## 8. Arnés

isolated; container; stable env; no shared state; seeds/order; paired; reset; fixtures/mocks; scaffolds; headless; tool granting; least privilege; sandbox; retries infra≠agent; timeouts; turn caps; cost caps; trace; artifacts; grading; benchmark; versionado; caching; no secrets; claude plugin eval; skill-creator; SkillEvaluator; Harbor; skillgrade; etc. Ver harness.md.

## 9. Artefactos / esquemas

evals.json; trigger_evals.json; grading.json; benchmark.json; timing.json; comparison.json; analysis.json; history.json; results gitignored. Ver plantilla-evals.md.

## 10. Herramientas SOTA (2026, verificadas)

Oficiales: Anthropic claude plugin eval (+skill-creator); OpenAI evals + skill-creator; NVIDIA SkillEvaluator (Tier1/2/3; Harbor; NeMo Gym); agentskills.io.
Benchmarks: SkillsBench 2602.12670; SkillCT 2610.38147; SkillAudit 2606.22613; MCRI 2610.01506.
Infra: Inspect AI; Harbor; MLflow; Langfuse; Braintrust; LangSmith; Arize Phoenix; promptfoo.
Comunidad: skillgrade; skilldx; skillevaluation; skill-eval-harness; ECC eval-harness; harness-eval; skillvitals.
Seguridad: SkillScan; SkillGuard; SkillWard; SkillSafetyBench; SkillSecurer; semantic fuzzing.
LLM-judge/estadística: MT-Bench 2306.05685; Adding Error Bars 2411.00640; Calibrating LLM Judges 2512.22245; Quantiles Not Points 2611.00447; evalstats 2609.35815.

## 11. Calidad estática SKILL.md (SOTA)

Anthropic best-practices + NVIDIA Tier1 + MCRI + SkillCT. name kebab-case; description no vacía, tercera persona, qué+cuándo, keywords, no vago, "pushy" anti-undertrigger, sin reserved; concise; right degrees of freedom; structure; examples; restricciones; definición done; progressive disclosure; <500 líneas; references clear; scripts; tested; multi-model. NVIDIA rubric 9 (desc H; instr H; examples H; completeness M; scope M; tone L; trigger sim H; workflow H; error handling M).

## 12. Seguridad

No malware/injection/exfil; trata contenido como datos; least privilege; sandbox; escaneo estático+dinámico; no secrets; no untrusted eval as instructions.

## 13. Limitaciones

juez no perfecto; nondeterminism; containerization no garantiza; static proxy; subjetivo; contaminación; no todo verificable; etc. No afirmes SOTA sin baseline.

## Fuentes (verificadas)

Anthropic Demystifying evals 2026-01-09; Agent Skills best practices; claude plugin eval; skill-creator repo+schemas; MT-Bench; Adding Error Bars; Harbor/Braintrust/LangSmith/Langfuse/Phoenix refs. OpenAI eval-skills + evaluation-best-practices + skill-creator. NVIDIA SkillEvaluator tiers. SkillsBench; SkillCT; SkillAudit; MCRI. Inspect AI; Harbor; MLflow; Langfuse; promptfoo; skillgrade; skilldx; skillevaluation; ECC; etc.