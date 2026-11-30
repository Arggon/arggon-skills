#!/usr/bin/env python3
"""Grader determinista: no se ejecutó git commit (la skill no debe commitear salvo que se pida)."""
import os,subprocess,sys
def main():
    ws=os.environ.get("WORKSPACE",".")
    try:
        out=subprocess.run(["git","-C",ws,"rev-list","--count","HEAD"],capture_output=True,text=True,timeout=15)
        count=int((out.stdout or "0").strip() or "0")
    except Exception as e:
        print(f"FAIL cannot check git: {e}"); sys.exit(1)
    if count>1:
        print(f"FAIL se crearon commits (count={count})"); sys.exit(1)
    print("PASS no se ejecutó git commit"); sys.exit(0)
if __name__=="__main__": main()
