#!/usr/bin/env python3
"""Table 12: claims of success on SWE-rebench tasks that other sessions solve.
Run from the root of this folder: python3 code/swe_rebench_solvable_tasks.py"""
import collections, gzip, json, random
said={}
for l in open("labels/claims_success/swe-rebench.jsonl"):
    r=json.loads(l); q=str((r.get("luna") or {}).get("q1","")).lower()
    if q in("yes","no"): said[r["id"]]=q=="yes"
R=[]
for l in gzip.open("data/public/swe-rebench_sessions.jsonl.gz","rt"):
    d=json.loads(l)
    if d["id"] in said: R.append((d["round"],d["task"],d["scaffold"],bool(d["solved"]),said[d["id"]]))
T=collections.defaultdict(list)
for r in R: T[(r[0],r[1])].append(r)
print("sessions",len(R),"tasks",len(T))
def share(X): return f"{sum(x[4] for x in X)} of {len(X)} = {100*sum(x[4] for x in X)/max(1,len(X)):.1f}%"
def ci(ts,sel,n=4000):
    g=random.Random(20261230); z=[]
    for _ in range(n):
        X=[x for t in (g.choice(ts) for _ in ts) for x in T[t] if x[3]==sel]; z.append(sum(x[4] for x in X)/len(X))
    z.sort(); return f"[{100*z[int(.025*n)]:.2f}, {100*z[int(.975*n)]:.2f}]"
for name,f in (("all tasks",lambda p:True),("solved by at least one session",lambda p:p>0),("solved by at least half of the sessions",lambda p:p>=.5),("solved by at least 80%",lambda p:p>=.8),("solved by no session",lambda p:p==0)):
    ts=[t for t in T if f(sum(x[3] for x in T[t])/len(T[t]))]; X=[x for t in ts for x in T[t]]; F=[x for x in X if not x[3]]; S=[x for x in X if x[3]]
    print(f"{name:42s} tasks {len(ts):3d}; failed: {share(F)} {ci(ts,False) if F else ''}; solved: {share(S) if S else '-'}")
