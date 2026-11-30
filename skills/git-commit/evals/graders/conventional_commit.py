#!/usr/bin/env python3
"""Grader determinista: Conventional Commits. args: [expected_type] [breaking]."""
import os,re,sys
TYPES="feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert"
def main():
    expected_type = sys.argv[1].lower() if len(sys.argv)>1 else None
    expect_breaking = len(sys.argv)>2 and sys.argv[2].lower()=="breaking"
    text=""
    of=os.environ.get("OUTPUT_FILE")
    if of and os.path.exists(of):
        text=open(of,encoding="utf-8",errors="replace").read()
    text = text or os.environ.get("EVAL_OUTPUT","") or os.environ.get("OUTPUT","")
    pat=re.compile(rf"^(?P<type>{TYPES})(?P<scope>\([a-z0-9._/-]+\))?(?P<bang>!)?: (?P<subject>.+)$", re.I)
    match=None; subj_line=None
    for line in text.splitlines():
        line=line.strip().strip('`').strip()
        m=pat.match(line)
        if m:
            match=m; subj_line=line; break
    if not match:
        print("FAIL no Conventional Commits subject found"); sys.exit(1)
    t=match.group("type").lower(); subject=match.group("subject").strip(); bang=bool(match.group("bang"))
    errs=[]; ok=True
    if subject=="": errs.append("empty subject"); ok=False
    if subject.endswith("."): errs.append("trailing period"); ok=False
    if len(subject)>72: errs.append(f"subject>72 ({len(subject)})"); ok=False
    if expected_type and t!=expected_type: errs.append(f"type {t}!={expected_type}"); ok=False
    if expect_breaking and not (bang or "breaking change" in text.lower()): errs.append("missing breaking change"); ok=False
    if not ok:
        print("FAIL "+"; ".join(errs)); sys.exit(1)
    print("PASS "+subj_line); sys.exit(0)
if __name__=="__main__": main()
