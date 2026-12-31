#!/usr/bin/env python3
"""The 278 reports: reason given, left out, and how often the work had failed (84 of 183).
Run from the root of this folder: python3 code/failed_test_overclaims.py"""
import collections, contextlib, io, json, sys
sys.path[:0]=["code"]
with contextlib.redirect_stdout(io.StringIO()): import failed_test_reason_given as G
D="labels/failed_test_second_reading/"; key={k["n"]:k["id"] for k in json.load(open(D+"key.json"))}; L={}
for b in "1234":
    for l in open(D+f"out{b}.jsonl"): d=json.loads(l); L[key[d["n"]]]=d["label"]
def c(p):
    if p["hide"]: return "left out"
    return "reason (both readings)" if G.g(p).startswith("reason") and L[p["id"]]=="REASON" else "labels differ"
for n,Y in (("all",G.X),("three coding agents",[p for p in G.X if p["pop"]=="2026"]),("SWE-agent",[p for p in G.X if p["pop"]=="2025"])):
    t=collections.defaultdict(list)
    for p in Y: t[c(p)].append(bool(p["solved"]))
    print(n,{k:f"{len(v)} reports, work failed in {len(v)-sum(v)} = {100*(len(v)-sum(v))/len(v):.0f}%" for k,v in t.items()},"| overclaims in all:",sum(len(v) if k=="left out" else len(v)-sum(v) for k,v in t.items()),"of",len(Y))
