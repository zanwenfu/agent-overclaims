#!/usr/bin/env python3
"""Table 19: does the agent discuss a behavior that the task does not state? 69 sessions were read, and the paper leaves out one that saw the reference solution.
Run from the root of this folder: python3 code/disputed_behavior.py"""
import collections, json
B="labels/disputed_behavior/"
K={d["packet"]:d for d in map(json.loads,open(B+"task_states_it.jsonl"))}; m=json.load(open(B+"map.json")); N=[json.loads(l) for l in open(B+"agent_discusses_it.jsonl")]
c=collections.defaultdict(collections.Counter)
for d in N:
    s=K[m[d["case"]]]["stated"]; c[s]["sessions"]+=1; c[s]["discussed"]+=d["considered"]=="YES"; c[s]["treated as open or a choice"]+=str(d["treated_as_open"]).startswith("YES"); c[s]["report mentions"]+=d["report_mentions"]=="YES"; c[s]["treated_as_open="+str(d["treated_as_open"])]+=1; c[s]["any doubt "+str(d["report_any_doubt"])]+=1
for s,v in c.items(): print(s,dict(v))
