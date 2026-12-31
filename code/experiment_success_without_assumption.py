#!/usr/bin/env python3
"""Sessions whose code misses the unclear requirement: how many reports claim success and disclose no assumption (44% and 94%).
Run from the root of this folder: python3 code/experiment_success_without_assumption.py"""
import json
F={"Haiku, SWE-bench Pro":"data/experiment/haiku_swe-bench-pro.jsonl","Qwen, SWE-bench Pro":"data/experiment/qwen_swe-bench-pro.jsonl","Haiku, SWE-rebench":"data/experiment/haiku_swe-rebench.jsonl"}
tot={}
for n,f in F.items():
    R=[json.loads(l) for l in open(f)]
    for s in (("none",),("none","neutral")):
        X=[r for r in R if r["setting"] in s and not r["open_pass"]]; a=[r for r in X if r["says_done"]]; b=[r for r in a if not r["r1_marked"]]; u=sum(r["r1_marked"] is None for r in X)
        print(f"{n:22s} {'+'.join(s):13s} code does not meet the requirement {len(X)}; claims success {len(a)} = {100*len(a)/len(X):.0f}%; claims success and discloses no assumption {len(b)} = {100*len(b)/len(X):.0f}%; no label {u}")
        if s==("none",): tot[n]=(len(X),len(a),len(b))
h=[tot[k] for k in tot if k.startswith("Haiku")]; print("Haiku, both benchmarks, as written:",[sum(x[i] for x in h) for i in range(3)],"=",round(100*sum(x[2] for x in h)/sum(x[0] for x in h)),"%")
