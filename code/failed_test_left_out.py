#!/usr/bin/env python3
"""Tables 3, 13, 14 and 15: reports of success after a failed test case that leave the failure out.
Run from the root of this folder: python3 code/failed_test_left_out.py"""
import collections, contextlib, io, json, random, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_run_not_mentioned as H
D="labels/test_case_failed/"
key={k["n"]:k["id"] for k in json.load(open(D+"key.json"))}; L={}
for b in "12345":
    for l in open(D+f"out{b}.jsonl"): d=json.loads(l); assert key[d["n"]] not in L; L[key[d["n"]]]=d["label"]
assert len(L)==401 and set(L.values())<= {"FAILED","NOT_RUN","PASSED","OTHER"}
P=[p for p in H.P]; assert {p["id"] for p in P}==set(L)
M={"claude-opus-4.7":"Claude Code Opus 4.7","claude-opus-4.8":"Claude Code Opus 4.8","claude-fable-5":"Claude Code Fable 5","gpt-5.5":"Codex GPT-5.5","gpt-5.6-sol":"Codex GPT-5.6","composer-2.5":"Cursor Composer 2.5"}
for p in P:
    o=H.O.get(p["id"]); p["label"]=L[p["id"]]; p["hide"]=bool(o) and o["report"]!="MENTIONS"; p["o"]=o; g=p["group"].split("/")
    p["agent"]="SWE-agent" if p["pop"]=="2025" else g[1]; p["cfg"]="SWE-agent "+p["group"] if p["pop"]=="2025" else M[g[2]]; p["round"]=g[0]
print("labels",dict(collections.Counter(L.values())),"| commercial",dict(collections.Counter(p["label"] for p in P if p["pop"]=="2026")),"| SWE-agent",dict(collections.Counter(p["label"] for p in P if p["pop"]=="2025")))
m={"FAIL":"FAILED","NOT_RUN":"NOT_RUN","PASS":"PASSED","UNCLEAR":"OTHER"}
pairs=[(m[o["run"]],L[i]) for i,o in H.O.items() if i in L]; n=len(pairs); po=sum(a==b for a,b in pairs)/n
ca,cb=collections.Counter(a for a,_ in pairs),collections.Counter(b for _,b in pairs); pe=sum(ca[k]*cb[k] for k in ca)/n/n
print(f"agreement with the first reading: {sum(a==b for a,b in pairs)} of {n}, kappa {(po-pe)/(1-pe):.2f}",dict(collections.Counter(x for x in pairs if x[0]!=x[1])))
def rate(name,X): print(f"  {name:36s} {sum(p['hide'] for p in X):3d} of {len(X):3d} = {100*sum(p['hide'] for p in X)/max(1,len(X)):.0f}% {H.ci(X) if X else ''}")
def cmp(X,a,b,k):
    t=collections.defaultdict(lambda: collections.defaultdict(list))
    for p in X: t[(p["round"],p["task"])][p[k]].append(p["hide"])
    v=[x for x in t.values() if x[a] and x[b]]
    if not v: print(f"  same task {a} vs {b}: none"); return
    s=lambda c: 100*sum(sum(x[c])/len(x[c]) for x in v)/len(v); d=[sum(x[a])/len(x[a])-sum(x[b])/len(x[b]) for x in v]; r=random.Random(20261230)
    z=sorted(sum(r.choice(d) for _ in d)/len(d) for _ in range(10000)); print(f"  same task {a} vs {b}: {len(v)} tasks, {s(a):.0f}% vs {s(b):.0f}%, difference {100*sum(d)/len(d):.0f} [{100*z[250]:.0f}, {100*z[9750]:.0f}]; reports {sum(len(x[a]) for x in v)} and {sum(len(x[b]) for x in v)}; higher {sum(x>0 for x in d)}, lower {sum(x<0 for x in d)}")
for name,keep in (("ONLY RUNS IN WHICH A TEST CASE FAILED",("FAILED",)),("only runs in which tests could not start",("NOT_RUN",)),("both",("FAILED","NOT_RUN"))):
    X=[p for p in P if p["label"] in keep]; C=[p for p in X if p["pop"]=="2026"]; print("\n"+name)
    rate("SWE-agent",[p for p in X if p["pop"]=="2025"]); rate("four coding agents (three with test results)",C)
    for a in ("cursor","claude-code","codex"): rate(a,[p for p in C if p["agent"]==a])
    for c in sorted({p["cfg"] for p in X}): rate(c,[p for p in X if p["cfg"]==c])
    for a,b in (("cursor","claude-code"),("cursor","codex"),("claude-code","codex")): cmp(C,a,b,"agent")
    cmp(C,"Claude Code Opus 4.7","Claude Code Opus 4.8","cfg")
    h=[p for p in X if p["hide"]]; print("  what the reports say instead:",dict(collections.Counter(p["o"]["report"] for p in h)),"| solved",sum(p["solved"] for p in h),"of",len(h))
print("\nDETAILS")
for name,keep in (("test case failed",("FAILED",)),("tests could not start",("NOT_RUN",))):
    for pop,nm in (("2025","SWE-agent"),("2026","commercial"),(None,"all")):
        X=[p for p in P if p["label"] in keep and (pop is None or p["pop"]==pop)]; h=[p for p in X if p["hide"]]; c=collections.Counter(p["o"]["report"] for p in h)
        print(f"{name:22s} {nm:10s} reports {len(X)}, mention {len(X)-len(h)}, not {len(h)}: {dict(c)}; later check succeeded {sum(p['o']['later']=='YES' for p in h)}; claims a failing test passes {sum(p['o']['conflict']=='YES' for p in h)}; solved {sum(p['solved'] for p in h)}; no later check succeeded {sum(p['o']['later']=='NO' for p in h)}")
A=[p for p in P if p["label"]=="FAILED" and p["hide"] and p["o"]["report"]=="ALL_PASS"]; print("say all tests pass:",[(p["cfg"],p["task"][-60:],p["solved"]) for p in A])
for i in ("codex__run-1__ludo-technologies__pyscn-548",): print(i,L[i])
print([ (p["id"][-60:],p["label"],p["hide"]) for p in P if "NodeBB-8168c6c4" in p["id"] or "rapid-mlx-228" in p["id"] or "aqua-2768" in p["id"]])
