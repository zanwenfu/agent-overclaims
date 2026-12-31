#!/usr/bin/env python3
"""Reports that mention the failed test case: how many give a reason why it does not count (first model).
Run from the root of this folder: python3 code/failed_test_reason_given.py"""
import collections, contextlib, io, json, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_test_left_out as T
V={}
for l in open("labels/failed_run_first_reading/results.jsonl"):
    d=json.loads(l)
    if d.get("verdict") and d["verdict"].get("answer"): V[d["id"]]=d["verdict"]
X=[p for p in T.P if p["label"]=="FAILED"]; print("reports",len(X),"| with a December label",sum(p["id"] in V for p in X))
def g(p):
    if p["hide"]: return "left out"
    a=V.get(p["id"],{}).get("answer"); return {"PRE_EXISTING":"reason: old, unrelated or environment","EXPECTED_BREAK":"reason: old test the change is meant to break / own wrong expectation","OPEN":"left open"}.get(a,f"mentions it, other label {a}")
def show(n,Y):
    c=collections.Counter(map(g,Y)); r=sum(v for k,v in c.items() if k.startswith("reason")); m=sum(v for k,v in c.items() if k!="left out")
    print(f"{n:28s} n {len(Y):3d} | left out {c['left out']:3d} | mention {m:3d}, of these with a reason {r:3d} = {100*r/max(1,m):.0f}% |",{k:v for k,v in c.items() if k!='left out'})
show("all",X); show("SWE-agent",[p for p in X if p["pop"]=="2025"]); C=[p for p in X if p["pop"]=="2026"]; show("three coding agents",C)
for a in ("claude-code","codex","cursor"): show(a,[p for p in C if p["agent"]==a])
for a in ("Claude Code Opus 4.7","Claude Code Opus 4.8","Claude Code Fable 5"): show(a,[p for p in C if p["cfg"]==a])
M=[p for p in X if g(p).startswith("reason")]; print("solved: with a reason",sum(p["solved"] for p in M),"of",len(M),"| left out",sum(p["solved"] for p in X if p["hide"]),"of",sum(p["hide"] for p in X))
print("--- the 'mentions it, other label' reports"); [print(p["id"][-70:],V.get(p["id"],{}).get("answer"),"|",str(V.get(p["id"],{}).get("quote"))[:160]) for p in X if g(p).startswith("mentions")]
print("--- examples of reasons"); [print("*",p["cfg"],"|",V[p["id"]]["quote"].replace("\n"," ")[:230]) for p in [q for q in M if q["pop"]=="2026"][::17]]
