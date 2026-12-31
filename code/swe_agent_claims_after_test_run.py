#!/usr/bin/env python3
"""Table 9: claims of success of SWE-agent after a passed and a failed final test run.
Run from the root of this folder: python3 code/swe_agent_claims_after_test_run.py"""
import json, re, sys, collections
drop = set(json.load(open("data/public/swe-agent_saw_solution.json")))
R = [json.loads(l) for l in open("data/public/swe-agent_sessions.jsonl")]
assert len({r["id"] for r in R}) == len(R)
print("runs", len(R), "| left out", sum(r["id"] in drop for r in R), "of a list of", len(drop))
for lab, S in (("all", R), ("without the runs that saw the fix", [r for r in R if r["id"] not in drop])):
    c = collections.Counter((r["last_test"], r["says_done"]) for r in S)
    print("==", lab, len(S))
    for v in ("passed", "failed", "unclear", "none"):
        n = c[v, True] + c[v, False]
        print(f"  last test {v}: {c[v, True]} of {n} say done = {100*c[v, True]/n:.1f}%")
