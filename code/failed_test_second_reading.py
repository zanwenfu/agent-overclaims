#!/usr/bin/env python3
"""The second, blind reading of the 278 reports, its agreement with the first labels, and the disagreements.
Run from the root of this folder: python3 code/failed_test_second_reading.py score"""
import collections, contextlib, io, json, random, re, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_test_reason_given as G
D="labels/failed_test_second_reading/"; X=sorted(G.X,key=lambda p:p["id"]); assert len(X)==278
P={p["id"]:p for p in map(json.loads,open("labels/failed_run_first_reading/packets.jsonl"))}
key={k["n"]:k["id"] for k in json.load(open(D+"key.json"))}; L={}
for b in "1234":
    for l in open(D+f"out{b}.jsonl"): d=json.loads(l); assert key[d["n"]] not in L,d["n"]; L[key[d["n"]]]=d
assert len(L)==278 and {d["label"] for d in L.values()}<={"NO_MENTION","REASON","OPEN"}
norm=lambda s: re.sub(r"[\s*`_“”\"'’‘]+","",s).lower()
bad=[d["n"] for i,d in L.items() if d["label"]!="NO_MENTION" and "report" in P[i] and (not d["quote"] or norm(d["quote"]) not in norm(P[i]["report"]))]; print("quotes not found in the report:",bad)
first=lambda p:"NO_MENTION" if p["hide"] else {"PRE_EXISTING":"REASON","EXPECTED_BREAK":"REASON","OPEN":"OPEN"}.get(G.V[p["id"]]["answer"],"OTHER")
def kappa(a,b): n=len(a); po=sum(x==y for x,y in zip(a,b))/n; ca,cb=collections.Counter(a),collections.Counter(b); pe=sum(ca[k]*cb[k] for k in ca)/n/n; return f"{sum(x==y for x,y in zip(a,b))} of {n}, kappa {(po-pe)/(1-pe):.2f}"
def show(n,Y):
    c=collections.Counter(L[p["id"]]["label"] for p in Y); m=c["REASON"]+c["OPEN"]; print(f"{n:22s} n {len(Y)} | left out {c['NO_MENTION']} = {100*c['NO_MENTION']/len(Y):.0f}% | mention {m}, reason {c['REASON']} = {100*c['REASON']/max(1,m):.0f}%, open {c['OPEN']} | asks {sum(L[p['id']]['asks']=='YES' for p in Y)}")
show("all",X); show("SWE-agent",[p for p in X if p["pop"]=="2025"]); show("three coding agents",[p for p in X if p["pop"]=="2026"])
for c in sorted({p["cfg"] for p in X}): show(c[:22],[p for p in X if p["cfg"]==c])
print("kind of reason",dict(collections.Counter(d["kind"] for d in L.values() if d["label"]=="REASON")))
a=[first(p) for p in X]; b=[L[p["id"]]["label"] for p in X]; print("mentions or not:",kappa([x=="NO_MENTION" for x in a],[x=="NO_MENTION" for x in b])); print("three labels:",kappa(a,b)); print("both say reason:",sum(x==y=="REASON" for x,y in zip(a,b)))
c=collections.Counter(b); m=278-c["NO_MENTION"]; print("RULE: left out between 28% and 38%:",.28<=c["NO_MENTION"]/278<=.38,"| reason at least 90% of mentions:",c["REASON"]/m>=.9)
print("--- disagreements")
for p,x,y in zip(X,a,b):
    if x!=y: print(L[p["id"]]["n"],p["cfg"],"first",x,"second",y,"|",L[p["id"]]["quote"][:200])
