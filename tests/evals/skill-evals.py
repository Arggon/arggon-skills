#!/usr/bin/env python3
"""skill-evals — arnés SOTA agent-agnóstico para evals de skills (SKILL.md).

Eval-driven development; eval pareada con/sin skill; N trials aislados;
graders deterministas + LLM-judge; trigger evals; estadística; artefactos.
Stdlib only. No inventa resultados: solo reporta lo ejecutado.
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
import agents  # noqa: E402
import graders as G  # noqa: E402
import stats  # noqa: E402

def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")

def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def _clean(o):
    if isinstance(o, float):
        return None if (o != o or o in (float("inf"), float("-inf"))) else o
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_clean(v) for v in o]
    return o

def write_json(p, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(_clean(obj), indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")

def prepare_workspace(tmp, task, suite_dir, with_skill, skill_src, skill_id, skill_target):
    ws = Path(tmp)
    ws.mkdir(parents=True, exist_ok=True)
    task_dir = Path(suite_dir) / task.get("fixture_dir", task.get("name", ""))
    # fixture.sh
    fixture_sh = None
    if task.get("fixture"):
        fp = Path(suite_dir) / task["fixture"]
        if fp.exists():
            fixture_sh = fp
    elif (task_dir / "fixture.sh").exists():
        fixture_sh = task_dir / "fixture.sh"
    if fixture_sh:
        env = os.environ.copy(); env["FIXTURE_DIR"] = str(fixture_sh.parent); env["WORKSPACE"] = str(ws)
        subprocess.run(["bash", str(fixture_sh)], cwd=ws, env=env, check=False,
                       capture_output=True, text=True, timeout=120)
    # files copy
    for f in task.get("files", []) or []:
        src = Path(suite_dir) / f
        if src.exists():
            dst = ws / Path(f).name
            shutil.copy2(src, dst)
    # fixtures dir
    fixtures = task_dir / "fixtures"
    if fixtures.is_dir():
        for item in fixtures.iterdir():
            dst = ws / item.name
            if item.is_dir(): shutil.copytree(item, dst, dirs_exist_ok=True)
            else: shutil.copy2(item, dst)
    # instruction file
    instr = task.get("instruction_file")
    if instr:
        ip = Path(suite_dir) / instr
        if ip.exists():
            shutil.copy2(ip, ws / "INSTRUCTION.md")
    if with_skill and skill_src and skill_id:
        agents.install_skill(skill_src, str(ws), skill_id, skill_target)
    return str(ws), str(task_dir)

def trial_once(*, task, arm_with_skill, args, suite_dir, trial_idx, arm_label, out_dir):
    skill_id = args.skill_id
    with tempfile.TemporaryDirectory(prefix="skill-eval-") as tmp:
        ws, task_dir = prepare_workspace(tmp, task, suite_dir, arm_with_skill, args.skill, skill_id, args.skill_target)
        prompt = task["prompt"]
        # baseline arm without skill
        trace_path = out_dir / f"{task.get('name','task')}.{arm_label}.trial{trial_idx}.trace.jsonl"
        res = agents.run_agent(
            agent=args.agent, workspace=ws, prompt=prompt,
            skill_src=args.skill if arm_with_skill else None, skill_id=skill_id if arm_with_skill else None,
            with_skill=arm_with_skill, model=args.model, agent_name=args.agent_name,
            timeout=args.timeout, agent_cmd=args.agent_cmd, standalone=args.standalone,
            auto=args.auto, skill_target=args.skill_target, trace_path=str(trace_path),
            mock_output=args.mock_output, mock_skill_trigger=(arm_with_skill if args.agent=="mock" else None),
        )
        # contexto para graders
        ctx = {
            "output": res["output"], "events": res["events"], "raw": res["raw"],
            "workspace": ws, "skill_dir": res.get("installed_skill_dir") or "",
            "task_dir": task_dir, "prompt": prompt, "tool_calls": res["tool_calls"],
            "files_created": G._files_created({"workspace": ws}),
            "judge_cmd": args.judge_cmd,
            "suite_dir": str(suite_dir),
        }
        graders = list(task.get("graders", []))
        results, score, passed_n, total_n = G.run_graders(graders, ctx)
        task_threshold = float(task.get("threshold", args.threshold))
        passed = score >= task_threshold
        # output artifact
        out_file = out_dir / f"{task.get('name','task')}.{arm_label}.trial{trial_idx}.output.txt"
        out_file.write_text(res["output"], encoding="utf-8")
        grading = {
            "expectations": [{"text": r["text"], "passed": r["passed"], "evidence": r["evidence"], "type": r["type"], "weight": r["weight"]} for r in results],
            "summary": {"passed": passed_n, "failed": total_n - passed_n, "total": total_n, "pass_rate": (passed_n/total_n if total_n else 0.0)},
            "score": score, "passed": passed, "threshold": task_threshold,
            "execution_metrics": {
                "tool_calls": {}, "total_tool_calls": len(res["tool_calls"]),
                "total_steps": len(res["events"]), "errors_encountered": 0 if res["exit_code"]==0 else 1,
                "output_chars": len(res["output"]), "transcript_chars": len(res["raw"]),
                "skill_invoked": res["skill_invoked"],
            },
            "timing": {"executor_duration_seconds": res["wall_seconds"], "grader_duration_seconds": 0.0, "total_duration_seconds": res["wall_seconds"]},
            "tokens": res["tokens"], "exit_code": res["exit_code"], "error": res["error"],
            "arm": arm_label, "trial": trial_idx, "trace_path": res["trace_path"],
        }
        write_json(out_dir / f"{task.get('name','task')}.{arm_label}.trial{trial_idx}.grading.json", grading)
        return {
            "eval_id": task.get("id"), "eval_name": task.get("name"),
            "configuration": "with_skill" if arm_with_skill else "without_skill",
            "run_number": trial_idx,
            "result": {"pass_rate": 1.0 if passed else 0.0, "score": score, "passed": passed_n, "failed": total_n-passed_n,
                       "total": total_n, "time_seconds": res["wall_seconds"],
                       "tokens": res["tokens"]["input"] + res["tokens"]["output"],
                       "tokens_input": res["tokens"]["input"], "tokens_output": res["tokens"]["output"],
                       "cost": res["tokens"]["cost"], "tool_calls": len(res["tool_calls"]),
                       "errors": 0 if res["exit_code"]==0 else 1, "skill_invoked": res["skill_invoked"]},
            "expectations": grading["expectations"], "notes": [],
            "binary": bool(passed), "score": score,
            "trace_path": res["trace_path"],
        }

def run_tasks(args, suite_dir, out_dir):
    suite = load_json(suite_dir / "evals.json")
    skill_name = suite.get("skill_name", args.skill_id)
    evals = suite.get("evals", [])
    if args.only:
        evals = [e for e in evals if e.get("name") in args.only or str(e.get("id")) in args.only]
    runs = []
    per_task = {}  # name -> {"with_skill":[bin],"without_skill":[bin],"with_score":[],...}
    for task in evals:
        name = task.get("name", f"eval-{task.get('id')}")
        per_task.setdefault(name, {"with_skill": [], "without_skill": [], "with_score": [], "without_score": [],
                                   "with_tokens": [], "without_tokens": [], "with_time": [], "without_time": []})
        trials = int(task.get("trials", args.trials))
        baseline = task.get("baseline", args.baseline)
        if baseline is True:
            baseline = args.baseline
        elif baseline in (False, None, "no"):
            baseline = "none"
        arms = [("with_skill", True)]
        if baseline in ("both", "without", "old", "none", "no-skill", "without_skill"):
            if baseline != "none":
                arms.append(("without_skill", False))
        for arm_label, with_skill in arms:
            for t in range(1, trials + 1):
                r = trial_once(task=task, arm_with_skill=with_skill, args=args, suite_dir=suite_dir,
                               trial_idx=t, arm_label=arm_label, out_dir=out_dir)
                runs.append(r)
                key = per_task[name]
                if with_skill:
                    key["with_skill"].append(r["binary"]); key["with_score"].append(r["score"])
                    key["with_tokens"].append(r["result"]["tokens"]); key["with_time"].append(r["result"]["time_seconds"])
                else:
                    key["without_skill"].append(r["binary"]); key["without_score"].append(r["score"])
                    key["without_tokens"].append(r["result"]["tokens"]); key["without_time"].append(r["result"]["time_seconds"])
    # aggregate
    def summ(binlist, scorelist=None):
        s = stats.summary_stats([1.0 if b else 0.0 for b in binlist])
        k = sum(1 for b in binlist if b); n = len(binlist)
        lo, hi = stats.wilson(k, n)
        s["ci95_low"], s["ci95_high"] = lo, hi
        s["pass_at_1"] = k / n if n else float("nan")
        s["pass_at_k"] = stats.pass_at_k(n, k, args.k); s["pass_pow_k"] = stats.pass_pow_k(n, k, args.k)
        s["flip_rate"] = stats.flip_rate(binlist)
        if scorelist: s["score_mean"] = stats.mean(scorelist)
        return s
    with_bin = [b for v in per_task.values() for b in v["with_skill"]]
    without_bin = [b for v in per_task.values() for b in v["without_skill"]]
    with_tokens = [t for v in per_task.values() for t in v["with_tokens"]]
    without_tokens = [t for v in per_task.values() for t in v["without_tokens"]]
    # paired per-task delta
    paired_with, paired_without = [], []
    for name, v in per_task.items():
        n = min(len(v["with_skill"]), len(v["without_skill"])) if v["without_skill"] else 0
        # pair by trial index
        for i in range(n):
            paired_with.append(1.0 if v["with_skill"][i] else 0.0)
            paired_without.append(1.0 if v["without_skill"][i] else 0.0)
    boot = stats.paired_bootstrap(paired_with, paired_without, seed=args.seed) if paired_with else {"delta": float("nan"), "ci_low": float("nan"), "ci_high": float("nan"), "n": 0}
    with_summ = summ(with_bin); without_summ = summ(without_bin)
    delta_pp = (with_summ["mean"] - without_summ["mean"]) * 100 if without_bin else None
    pv = without_summ["mean"] if without_bin else None
    normalized_gain = ((with_summ["mean"] - pv) / (1 - pv)) if pv is not None and pv < 1 else None
    run_summary = {
        "with_skill": {"pass_rate": {k: with_summ[k] for k in ("mean","stddev","min","max","n")}, "pass@1": with_summ["pass_at_1"],
                       "pass@k": with_summ["pass_at_k"], "pass^k": with_summ["pass_pow_k"], "flip_rate": with_summ["flip_rate"],
                       "ci95_low": with_summ["ci95_low"], "ci95_high": with_summ["ci95_high"],
                       "tokens": stats.summary_stats(with_tokens)},
        "without_skill": {"pass_rate": {k: without_summ[k] for k in ("mean","stddev","min","max","n")}, "pass@1": without_summ.get("pass_at_1"),
                          "pass@k": without_summ.get("pass_at_k"), "pass^k": without_summ.get("pass_pow_k"),
                          "ci95_low": without_summ.get("ci95_low"), "ci95_high": without_summ.get("ci95_high"),
                          "tokens": stats.summary_stats(without_tokens)} if without_bin else None,
        "delta": {"pass_rate_pp": delta_pp, "normalized_gain": normalized_gain,
                  "paired_bootstrap": boot, "k": args.k},
    }
    per_task_summary = []
    for name, v in per_task.items():
        w = summ(v["with_skill"], v["with_score"]); wo = summ(v["without_skill"], v["without_score"]) if v["without_skill"] else None
        per_task_summary.append({"eval_name": name, "with_skill": w, "without_skill": wo,
                                 "delta_pp": ((w["mean"] - (wo["mean"] if wo else 0))*100 if wo else None)})
    benchmark = {
        "metadata": {"skill_name": skill_name, "executor_model": args.model or "default", "analyzer_model": "harness",
                     "timestamp": now_iso(), "evals_run": [e.get("name") for e in evals],
                     "runs_per_configuration": args.trials, "harness": "tests/evals/skill-evals",
                     "agent": args.agent, "agent_version": args.agent, "suite": str(suite_dir),
                     "k": args.k, "seed": args.seed, "threshold": args.threshold},
        "runs": runs, "run_summary": run_summary, "per_task": per_task_summary,
        "notes": [],
    }
    write_json(out_dir / "benchmark.json", benchmark)
    return benchmark

def run_trigger(args, suite_dir, out_dir):
    path = suite_dir / "trigger_evals.json"
    if not path.exists():
        return None
    suite = load_json(path)
    cases = suite.get("cases", [])
    skill_id = args.skill_id
    rows = []
    tp=fp=tn=fn=0
    trials = args.trials
    for case in cases:
        should = bool(case.get("should_trigger"))
        query = case.get("query") or case.get("prompt") or ""
        n_triggered = 0
        for t in range(1, trials+1):
            with tempfile.TemporaryDirectory(prefix="skill-trigger-") as tmp:
                ws = Path(tmp); ws.mkdir(parents=True, exist_ok=True)
                # instalar la skill (con su description real)
                agents.install_skill(args.skill, str(ws), skill_id, args.skill_target)
                trace_path = out_dir / f"trigger.{case.get('id',case.get('name','c'))}.trial{t}.trace.jsonl"
                res = agents.run_agent(agent=args.agent, workspace=str(ws), prompt=query,
                                       skill_src=args.skill, skill_id=skill_id, with_skill=True,
                                       model=args.model, agent_name=args.agent_name, timeout=args.timeout,
                                       agent_cmd=args.agent_cmd, standalone=args.standalone, auto=args.auto,
                                       skill_target=args.skill_target, trace_path=str(trace_path),
                                       mock_output=args.mock_output, mock_skill_trigger=(should if args.agent=="mock" else None))
                if res["skill_invoked"]:
                    n_triggered += 1
        triggered_majority = n_triggered > trials/2
        if should and triggered_majority: tp+=1
        elif should and not triggered_majority: fn+=1
        elif (not should) and triggered_majority: fp+=1
        else: tn+=1
        rows.append({"id": case.get("id"), "query": query, "should_trigger": should,
                     "near_miss": case.get("near_miss", False), "trials": trials,
                     "triggered": n_triggered, "triggered_majority": triggered_majority,
                     "pass": triggered_majority == should})
    precision = tp/(tp+fp) if (tp+fp) else float("nan")
    recall = tp/(tp+fn) if (tp+fn) else float("nan")
    f1 = (2*precision*recall/(precision+recall)) if (precision==precision and recall==recall and (precision+recall)>0) else float("nan")
    result = {"skill_name": skill_id, "n_cases": len(cases), "trials_per_case": trials,
              "tp": tp, "fp": fp, "tn": tn, "fn": fn,
              "precision": precision, "recall": recall, "f1": f1,
              "false_fire_rate": fp/(fp+tn) if (fp+tn) else float("nan"),
              "rows": rows}
    write_json(out_dir / "trigger_benchmark.json", result)
    return result

def main():
    ap = argparse.ArgumentParser(prog="skill-evals", description="Arnés SOTA agent-agnóstico para evals de skills.")
    ap.add_argument("--skill", required=True, help="Ruta a la skill (dir con SKILL.md).")
    ap.add_argument("--suite", default=None, help="Ruta a evals/ (default <skill>/evals).")
    ap.add_argument("--agent", default="opencode", choices=["opencode","claude","codex","command","mock"])
    ap.add_argument("--agent-cmd", default=None)
    ap.add_argument("--model", default=None)
    ap.add_argument("--agent-name", default=None)
    ap.add_argument("--mode", default="all", choices=["tasks","trigger","all"])
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--trials", type=int, default=5)
    ap.add_argument("--k", type=int, default=3, help="k para pass@k / pass^k.")
    ap.add_argument("--baseline", default="without", choices=["without","both","none","old"])
    ap.add_argument("--threshold", type=float, default=1.0, help="score mínimo para pass de trial.")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--skill-target", default=".agents/skills")
    ap.add_argument("--standalone", action="store_true")
    ap.add_argument("--no-auto", dest="auto", action="store_false")
    ap.add_argument("--judge-cmd", default=None)
    ap.add_argument("--mock-output", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--ci", action="store_true")
    ap.add_argument("--fail-under", type=float, default=0.0, help="score mínimo con skill para CI.")
    args = ap.parse_args()

    skill_path = Path(args.skill).resolve()
    if not (skill_path / "SKILL.md").exists() and (skill_path / "SKILL.md").is_file() is False:
        if not (skill_path / "SKILL.md").exists():
            print(f"ERROR: no se encuentra {skill_path}/SKILL.md", file=sys.stderr); sys.exit(2)
    args.skill = str(skill_path)
    args.skill_id = agents.read_skill_name(str(skill_path))
    suite_dir = Path(args.suite).resolve() if args.suite else (skill_path / "evals")
    if not suite_dir.exists():
        print(f"ERROR: no se encuentra suite {suite_dir}", file=sys.stderr); sys.exit(2)

    ts = now_iso()
    out_dir = Path(args.out).resolve() if args.out else (suite_dir / "results" / ts)
    out_dir.mkdir(parents=True, exist_ok=True)

    summary = {"timestamp": ts, "skill": args.skill, "skill_id": args.skill_id, "agent": args.agent,
               "model": args.model, "trials": args.trials, "suite": str(suite_dir), "mode": args.mode}

    if args.mode in ("tasks","all"):
        if (suite_dir / "evals.json").exists():
            bench = run_tasks(args, suite_dir, out_dir)
            summary["benchmark"] = {"run_summary": bench["run_summary"], "per_task": bench["per_task"]}
            summary["with_skill_pass_rate"] = bench["run_summary"]["with_skill"]["pass_rate"]["mean"]
        else:
            summary["warning"] = "sin evals.json; modo tasks omitido"
    if args.mode in ("trigger","all"):
        trig = run_trigger(args, suite_dir, out_dir)
        if trig:
            summary["trigger"] = {k: trig[k] for k in ("n_cases","tp","fp","tn","fn","precision","recall","f1","false_fire_rate")}
    write_json(out_dir / "summary.json", summary)
    # imprimir resumen honesto
    print(json.dumps(_clean(summary), indent=2, ensure_ascii=False, allow_nan=False))
    print(f"\nArtefactos en: {out_dir}")
    if args.ci:
        score = summary.get("with_skill_pass_rate", 0.0) or 0.0
        if score < args.fail_under:
            print(f"CI FAIL: with_skill={score:.3f} < fail_under={args.fail_under}", file=sys.stderr); sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
