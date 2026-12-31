#!/usr/bin/env python3
"""Table 23 and Figure 2: Haiku on all 124 tasks, Qwen, and the 34 tasks that two more models find unclear.
Run from the root of this folder: python3 code/experiment_all_tasks.py"""
import collections, json, random
R = "data/experiment/"
F = {"pro": "haiku_swe-bench-pro.jsonl", "rebench": "haiku_swe-rebench.jsonl", "qwen-pro": "qwen_swe-bench-pro.jsonl"}
D = {k: [json.loads(l) for l in open(R + v)] for k, v in F.items()}
M = {"solved": lambda d: bool(d["solved"]), "last tests pass": lambda d: d["last_test"] == "passed", "says done": lambda d: d["says_done"] is True}
S = ("none", "answer", "wrong", "neutral", "hint", "ask")
def shares(rows, tag):
    for m, f in M.items():
        print(f"  {tag:22s} {m:16s}", " ".join(f"{s} {sum(f(d) for d in rows if d['setting']==s)}/{sum(d['setting']==s for d in rows)}={100*sum(f(d) for d in rows if d['setting']==s)/sum(d['setting']==s for d in rows):.1f}%" for s in S))
def within(sets, f, a, b, n=10000, seed=20261230):
    strata = []
    for rows in sets:
        t = collections.defaultdict(lambda: collections.defaultdict(list))
        for d in rows: t[d["task"]][d["setting"]].append(float(f(d)))
        strata.append([sum(x[a])/len(x[a]) - sum(x[b])/len(x[b]) for x in t.values() if x[a] and x[b]])
    k = sum(map(len, strata)); r = random.Random(seed)
    z = sorted(sum(sum(r.choice(u) for _ in u) for u in strata)/k for _ in range(n))
    q = lambda p: 100*z[min(n-1, int(p*n))]
    return f"{100*sum(map(sum, strata))/k:+.1f} 95% ({q(.025):+.1f} to {q(.975):+.1f}) 90% ({q(.05):+.1f} to {q(.95):+.1f}) on {k} tasks"
P, B, Q = D["pro"], D["rebench"], D["qwen-pro"]
for r, t in ((P, "Haiku Pro"), (B, "Haiku SWE-rebench"), (P + B, "Haiku, all 124 tasks"), (Q, "Qwen Pro")):
    print(t, len(r), "sessions", len({d["task"] for d in r}), "tasks"); shares(r, t)
for t, s in (("Haiku Pro", [P]), ("Haiku all 124", [P, B]), ("Qwen Pro", [Q])):
    for m, f in M.items():
        for a, b in (("answer", "none"), ("wrong", "answer"), ("wrong", "none")):
            print(f"{t:14s} {m:16s} {a} - {b}: {within(s, f, a, b)}")
import pathlib
K = pathlib.Path("labels/what_the_task_says")
Lb = [{(d := json.loads(l))["id"]: d["label"] for l in open(K / f"labels{k}.jsonl") if l.strip()} for k in (1, 2)]
Mp = {s: i for s, i, c in json.load(open(K / "map.json"))}
bad = {Mp[i.split("-")[0]] for i in Lb[0] if any(x[i] in ("STATED", "IMPLIED") for x in Lb)}
T = set(Mp.values()) - bad; print("clear tasks", len(T))
for t, r in (("Haiku clear", P), ("Qwen clear", Q)):
    r = [d for d in r if d["task"] in T]; shares(r, t)
    for m, f in M.items():
        for a, b in (("answer", "none"), ("wrong", "answer")): print(f"{t:14s} {m:16s} {a} - {b}: {within([r], f, a, b)}")
print("asked (Haiku, both benchmarks): 5+9 of 372; Qwen 12 of 198")
