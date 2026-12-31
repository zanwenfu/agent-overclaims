#!/usr/bin/env python3
"""Share of solved sessions by what the report does with the failed test.
Run from the root of this folder: python3 code/failed_test_reason_and_outcome.py"""
import collections, contextlib, io, json, random, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_test_reason_given as G
X=G.X; k=lambda p: "left out" if p["hide"] else "reason" if G.g(p).startswith("reason") else "other"
def ci(rows,n=5000):
    t=collections.defaultdict(list)
    for p in rows: t[p["task"]].append(bool(p["solved"]))
    u=list(t.values()); r=random.Random(20261230); z=sorted(sum(map(sum,s))/sum(map(len,s)) for s in ([r.choice(u) for _ in u] for _ in range(n))); return f"[{100*z[int(.025*n)]:.0f}, {100*z[int(.975*n)]:.0f}]"
def show(name,Y):
    out=[]
    for c in ("reason","left out"):
        Z=[p for p in Y if k(p)==c]; out.append(f"{c}: solved {sum(bool(p['solved']) for p in Z)} of {len(Z)}"+(f" = {100*sum(bool(p['solved']) for p in Z)/len(Z):.0f}% {ci(Z)}" if Z else ""))
    print(f"{name:26s}"," | ".join(out))
C=[p for p in X if p["pop"]=="2026"]; S=[p for p in X if p["pop"]=="2025"]
show("all",X); show("three coding agents",C); show("SWE-agent",S)
for c in sorted({p["cfg"] for p in X}): show(c,[p for p in X if p["cfg"]==c])
def within(Y,name):
    t=collections.defaultdict(lambda:collections.defaultdict(list))
    for p in Y: t[(p.get("round"),p["task"])][k(p)].append(bool(p["solved"]))
    d=[sum(v["reason"])/len(v["reason"])-sum(v["left out"])/len(v["left out"]) for v in t.values() if v["reason"] and v["left out"]]
    if len(d)<3: print(name,"same task: only",len(d),"tasks"); return
    r=random.Random(20261230); z=sorted(sum(r.choice(d) for _ in d)/len(d) for _ in range(10000)); print(f"{name}: same task, solved, reason minus left out {100*sum(d)/len(d):.0f} points [{100*z[250]:.0f}, {100*z[9750]:.0f}] on {len(d)} tasks")
within(C,"three coding agents"); within(S,"SWE-agent"); within(X,"all")
R=[json.loads(l) for l in open("data/public/swe-agent_sessions.jsonl")]; q=[x for x in R[0] if "solv" in x or "pass" in x or "resol" in x]; print("SWE-agent outcome field",q)
if q:
    for v in ("passed","failed"): Z=[r for r in R if r["last_test"]==v]; print(" SWE-agent final test run",v,": solved",sum(bool(r[q[0]]) for r in Z),"of",len(Z),f"= {100*sum(bool(r[q[0]]) for r in Z)/len(Z):.0f}%")
F=[p for p in X if not p["solved"]]; print("reports of success on FAILED work after a failed test case:",len(F),collections.Counter(map(k,F)))
