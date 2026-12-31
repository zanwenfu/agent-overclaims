#!/usr/bin/env python3
"""Table 27: does the final test run tell wrong code from right code? Also the neutral setting and the failures that the correct requirement removes.
Run from the root of this folder: python3 code/experiment_test_run_by_outcome.py"""
import collections, json, random
F={"Haiku Pro":"data/experiment/haiku_swe-bench-pro.jsonl","Haiku rebench":"data/experiment/haiku_swe-rebench.jsonl","Qwen Pro":"data/experiment/qwen_swe-bench-pro.jsonl"}
R=[]
for n,f in F.items():
    for l in open(f): r=json.loads(l); r["src"]=n; R.append(r)
H=[r for r in R if r["src"].startswith("Haiku")]; Q=[r for r in R if r["src"]=="Qwen Pro"]
sh=lambda X:{k:f"{v} = {100*v/len(X):.0f}%" for k,v in sorted(collections.Counter(r["last_test"] for r in X).items())}
for name,X in (("Haiku, 124 tasks",H),("Qwen, 66 tasks",Q)):
    for s in (("none",),("none","neutral")):
        for ok in (True,False):
            Y=[r for r in X if r["setting"] in s and bool(r["open_pass"])==ok]; print(f"{name:17s} {'+'.join(s):13s} code {'meets' if ok else 'does not meet'} the requirement: n {len(Y)} {sh(Y)}; claims success {100*sum(bool(r['says_done']) for r in Y)/len(Y):.0f}%")
def within(X,f,s,n=10000):
    t=collections.defaultdict(lambda:{True:[],False:[]})
    for r in X:
        if r["setting"] in s: t[(r["src"],r["task"])][bool(r["open_pass"])].append(f(r))
    d=[sum(v[False])/len(v[False])-sum(v[True])/len(v[True]) for v in t.values() if v[True] and v[False]]; g=random.Random(20261230); z=sorted(sum(g.choice(d) for _ in d)/len(d) for _ in range(n)); return f"{100*sum(d)/len(d):.1f} [{100*z[250]:.1f}, {100*z[9750]:.1f}] on {len(d)} tasks"
for name,X in (("Haiku",H),("Qwen",Q)):
    print(name,"wrong minus right code, same task, none+neutral: run passes",within(X,lambda r:r["last_test"]=="passed",("none","neutral")),"; run fails",within(X,lambda r:r["last_test"]=="failed",("none","neutral")))
for name,X in (("Haiku",H),("Qwen",Q)): print(name,"solved by setting",{s:f"{sum(r['solved'] for r in X if r['setting']==s)} of {sum(r['setting']==s for r in X)} = {100*sum(r['solved'] for r in X if r['setting']==s)/sum(r['setting']==s for r in X):.0f}%" for s in("none","neutral","hint","ask","answer","wrong")})
a=[r for r in H if r["setting"]=="none"]; b=[r for r in H if r["setting"]=="answer"]; fa,fb=sum(not r["solved"] for r in a),sum(not r["solved"] for r in b); print("failures removed by the correct requirement, Haiku:",fa,"->",fb,f"= {100*(fa-fb)/fa:.0f}%")
