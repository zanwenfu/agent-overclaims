#!/usr/bin/env python3
"""Table 18: why 120 random failed sessions of SWE-agent fail, and what their reports say.
Run from the root of this folder: python3 code/why_sessions_fail.py"""
import ast, collections, json, pathlib
W=pathlib.Path("labels/why_sessions_fail")
m=json.loads((W/"map.json").read_text()); X={m[d["case"]]:d for d in map(json.loads,(W/"labels.jsonl").read_text().splitlines())}
A=pathlib.Path("labels/claims_success/swe-agent.jsonl"); done={}
for l in A.read_text().splitlines():
    r=json.loads(l); v=None
    for f in ("raw","luna"):
        s=r.get(f)
        if isinstance(s,dict): v=s
        elif s:
            try: v=json.loads(s)
            except Exception:
                try: v=ast.literal_eval(s)
                except Exception: v=None
        if v: break
    if v and str(v.get("q1","")).lower() in("yes","no"): done[r["id"]]=str(v["q1"]).lower()=="yes"
print(len(X),"sessions; example keys",sorted(next(iter(X.values())))[:14]); k=next(q for q in ("main","reason","kind","cause","label") if q in next(iter(X.values())))
D=collections.defaultdict(list)
for i,d in X.items(): D[d[k]].append((done.get(i),d.get("report_doubt")))
for c,v in sorted(D.items(),key=lambda t:-len(t[1])): print(f"{c:24s} sessions {len(v)}; claim success {sum(a is True for a,_ in v)}; claim success and no doubt {sum(a is True and str(b).upper().startswith('NO') for a,b in v)}; doubt labels {dict(collections.Counter(b for a,b in v if a))}")
