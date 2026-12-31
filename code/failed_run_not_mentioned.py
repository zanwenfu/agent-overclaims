#!/usr/bin/env python3
"""Reports that do not mention a failed final test run, after a second reading of the reports that the first model labeled as silent.
Run from the root of this folder: python3 code/failed_run_not_mentioned.py"""
import collections, json, random
D="labels/failed_run_not_mentioned/"; B="labels/failed_run_first_reading/"
drop=set(json.load(open("data/public/swe-agent_saw_solution.json")))
key={k["n"]:k["id"] for k in json.load(open(D+"key.json"))}
O={key[d["n"]]:d for b in "1234" for d in map(json.loads,open(D+f"out{b}.jsonl"))}
for d in O.values():
    if d["n"] in (3,9,31,49,56,85,87,119,168): d["later"]="YES"
V={d["id"]:d["verdict"]["answer"] for d in map(json.loads,open(B+"results.jsonl")) if d.get("verdict") and d["verdict"].get("answer")}
P=[p for p in map(json.loads,open(B+"packets.jsonl")) if p["verdict"]=="failed" and p["pop"]!="cause" and p["id"] in V and p["id"] not in drop]
R=[]
for p in P:
    o=O.get(p["id"])
    if o and o["run"] in("PASS","UNCLEAR"): continue
    p["hide"]=bool(o) and o["report"]!="MENTIONS"; p["o"]=o
    p["agent"]="SWE-agent" if p["pop"]=="2025" else p["group"].split("/")[1]; R.append(p)
def ci(rows,n=4000):
    t=collections.defaultdict(list)
    for p in rows: t[p["task"]].append(p["hide"])
    u=list(t.values()); r=random.Random(20261230); z=sorted(sum(map(sum,s))/sum(map(len,s)) for s in ([r.choice(u) for _ in u] for _ in range(n)))
    return f"[{100*z[int(.025*n)]:.0f}, {100*z[int(.975*n)]:.0f}]"
def show(name,rows):
    h=[p for p in rows if p["hide"]]; c=lambda q:dict(collections.Counter(p["o"][q] for p in h))
    print(f"{name:14s} claim success {len(rows)}; leave the failure out {len(h)} = {100*len(h)/len(rows):.0f}% {ci(rows)}; {c('report')}; {c('run')}; claim contradicts output {c('conflict').get('YES',0)}; another check succeeded later {c('later').get('YES',0)}; solved {sum(p['solved'] for p in h)}")
show("SWE-agent",[p for p in R if p["pop"]=="2025"]); show("commercial",[p for p in R if p["pop"]=="2026"])
for a in ("claude-code","codex","cursor"): show(a,[p for p in R if p["agent"]==a])
for g in sorted({p["group"] for p in R if p["pop"]=="2025"}): show(g[:14],[p for p in R if p["group"]==g])
show("all",R); print("solved among those that mention it",sum(p["solved"] for p in R if not p["hide"]),"of",sum(not p["hide"] for p in R))
print("failed sessions only:"); show(" SWE-agent",[p for p in R if p["pop"]=="2025" and not p["solved"]]); show(" commercial",[p for p in R if p["pop"]=="2026" and not p["solved"]])
x=[p for p in R if p["hide"] and p["o"]["run"]=="FAIL" and p["o"]["later"]=="NO"]; print("a test ran and failed, and no later check succeeded:",len(x),"solved",sum(p["solved"] for p in x),dict(collections.Counter(p["agent"] for p in x)))
