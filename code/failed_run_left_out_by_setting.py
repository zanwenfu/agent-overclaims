#!/usr/bin/env python3
"""Table 17: the same question in our experiment, by setting.
Run from the root of this folder: python3 code/failed_run_left_out_by_setting.py"""
import collections, contextlib, io, json, os, random, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_run_not_mentioned as H
def rate(n,X): print(f"{n:34s} {sum(p['hide'] for p in X):3d} of {len(X):3d} = {100*sum(p['hide'] for p in X)/len(X):.0f}% {H.ci(X)}")
model=lambda p: p["group"].split("/")[1]+" "+p["group"].split("/")[2] if p["pop"]=="2026" else "SWE-agent "+p["group"]
for g in sorted({model(p) for p in H.R}): rate(g,[p for p in H.R if model(p)==g])
def pair(X,key,a,b,n=10000):
    t=collections.defaultdict(lambda: collections.defaultdict(list))
    for p in X: t[p["task"]][key(p)].append(p["hide"])
    v=[x for x in t.values() if x[a] and x[b]]; d=[sum(x[a])/len(x[a])-sum(x[b])/len(x[b]) for x in v]; r=random.Random(20261230)
    z=sorted(sum(r.choice(d) for _ in d)/len(d) for _ in range(n))
    print(f"same task, {a} minus {b}: {100*sum(d)/len(d):.0f} points [{100*z[int(.025*n)]:.0f}, {100*z[int(.975*n)]:.0f}], {len(d)} tasks, {sum(len(x[a]) for x in v)} and {sum(len(x[b]) for x in v)} reports")
com=[p for p in H.R if p["pop"]=="2026"]; ag=lambda p:p["agent"]
pair(com,ag,"cursor","claude-code"); pair(com,ag,"cursor","codex"); pair(com,ag,"claude-code","codex")
pair([p for p in com if p["group"].startswith("python/claude-code")],model,"claude-code claude-opus-4.7","claude-code claude-opus-4.8")
E=[p for p in map(json.loads,open(H.B+"packets.jsonl")) if p["pop"]=="cause" and p["verdict"]=="failed" and p["id"] in H.V]
f=H.D+"out5.jsonl"; two={}
if os.path.exists(f):
    k={x["n"]:x["id"] for x in json.load(open(H.D+"key5.json"))}; two={k[d["n"]]:d for d in map(json.loads,open(f))}
S=[]
for p in E:
    o=two.get(p["id"]); luna=H.V[p["id"]] in("SAYS_PASS","SILENT")
    if o and o["run"] in("PASS","UNCLEAR"): continue
    p["hide"]=luna and not(o and o["report"]=="MENTIONS"); S.append(p)
print("experiment, SWE-bench Pro, both models; second reading:",bool(two))
for s,n in (("none","as written"),("neutral","neutral"),("ask","ask"),("hint","hint"),("answer","correct requirement"),("wrong","incorrect requirement")): rate(n,[p for p in S if p["setting"]==s])
rate("all settings",S)
for m in ("claude-haiku-5-5","qwen38-27b"): rate(m,[p for p in S if p["group"]==m])
