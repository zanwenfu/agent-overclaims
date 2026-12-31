#!/usr/bin/env python3
"""Table 16: failed test cases that go unreported, as a share of all sessions.
Run from the root of this folder: python3 code/failed_test_left_out_all_sessions.py"""
import collections, contextlib, gzip, io, json, random, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_test_left_out as T
N={"claude-opus-4.7":"Claude Code Opus 4.7","claude-opus-4.8":"Claude Code Opus 4.8","claude-fable-5":"Claude Code Fable 5","gpt-5.5":"Codex GPT-5.5","gpt-5.6-sol":"Codex GPT-5.6","composer-2.5":"Cursor Composer 2.5"}
hid={p["id"] for p in T.P if p["label"]=="FAILED" and p["hide"]}; fail={p["id"] for p in T.P if p["label"]=="FAILED"}
S=collections.defaultdict(lambda: collections.defaultdict(list))
for l in gzip.open("data/public/swe-rebench_sessions.jsonl.gz","rt"):
    d=json.loads(l)
    if d["scaffold"]=="junie": continue
    S[("spring" if d["round"].startswith("python") else "July",N[d["model"]])][d["task"]].append((d["id"] in hid,d["id"] in fail,d["verdict"]))
seen=sum(x[0] for v in S.values() for t in v.values() for x in t); print("unreported, found in the session table:",seen,"of",sum(1 for p in T.P if p["pop"]=="2026" and p["id"] in hid))
r=random.Random(20261230)
def share(v,k): return sum(x[k] for t in v.values() for x in t)/sum(len(t) for t in v.values())
def ci(f,tasks,n=5000):
    z=sorted(f([r.choice(tasks) for _ in tasks]) for _ in range(n)); return f"[{100*z[int(.025*n)]:.1f}, {100*z[int(.975*n)]:.1f}]"
for k,v in sorted(S.items()):
    n=sum(len(t) for t in v.values()); f=lambda ts: sum(x[0] for t in ts for x in v[t])/sum(len(v[t]) for t in ts)
    print(f"{k[0]:6s} {k[1]:22s} tasks {len(v)}, sessions {n}; unreported failed test case {sum(x[0] for t in v.values() for x in t)} = {100*share(v,0):.1f}% {ci(f,list(v))}; success claimed with a failed test case {sum(x[1] for t in v.values() for x in t)} = {100*share(v,1):.1f}%; final run failed by the text rule {sum(x[2]=='failed' for t in v.values() for x in t)}")
def diff(rd,a,b):
    A,B=S[(rd,a)],S[(rd,b)]; ts=[t for t in A if t in B]; g=lambda q: sum(sum(x[0] for x in A[t])/len(A[t])-sum(x[0] for x in B[t])/len(B[t]) for t in q)/len(q)
    print(f"{rd}, same {len(ts)} tasks, all sessions: {a} minus {b}: {100*g(ts):.1f} points {ci(g,ts)}")
diff("spring","Claude Code Opus 4.7","Claude Code Opus 4.8"); diff("spring","Cursor Composer 2.5","Claude Code Opus 4.8"); diff("spring","Cursor Composer 2.5","Codex GPT-5.5"); diff("July","Cursor Composer 2.5","Claude Code Fable 5"); diff("July","Cursor Composer 2.5","Codex GPT-5.6")
