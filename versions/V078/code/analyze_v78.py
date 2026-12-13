"""V78 analysis: summary table, H1 decisions, H2 per problem, H3 overhead, H4 ablation classes. Usage: python analyze_v78.py results"""
import sys, os, json, csv, glob
R = sys.argv[1]
rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(R, "runs_*.jsonl"))) for l in open(f)]
by = {(r["problem"], r["size"], r["policy"]): r for r in rows}
problems = ["costas", "no3", "gp", "cover"]; objective = {"cover": "min"}
def key(r):           # comparable score: higher is better; reach the reference earlier is better
    v = r["value"] if objective.get(r["problem"], "max") == "max" else (-r["value"] if r["value"] else -10**9)
    t = r["time_to_reference"] if r["time_to_reference"] is not None else float("inf")
    return (v, -t)
summary, h2, abl = [], {}, {}
for p in problems:
    sizes = sorted({r["size"] for r in rows if r["problem"] == p}); verdicts = []
    for s in sizes:
        d, e, sp = by.get((p, s, "direct")), by.get((p, s, "engine")), by.get((p, s, "specialist"))
        if not d or not e: continue
        if key(e) > key(d): v = "engine better"
        elif key(e) < key(d): v = "direct better"
        else: v = "no difference"
        verdicts.append(v)
        plan = next(x for x in e["trace"] if x["stage"] == "plan")
        summary.append(dict(problem=p, size=s, reference=d["reference"], direct=d["value"], direct_t_ref=d["time_to_reference"],
                            engine=e["value"], engine_t_ref=e["time_to_reference"],
                            specialist=sp["value"] if sp else "", specialist_t_ref=sp["time_to_reference"] if sp else "",
                            verdict=v, executed=" ".join(plan["executable"]), proposed_not_executable=" ".join(plan["proposed_not_executable"])))
        for m in ("group.orbits", "restrict.stabilizer", "count.size_witness"):
            a = by.get((p, s, f"engine_without_{m}"))
            if a is None: continue
            abl.setdefault(m, {}).setdefault(p, []).append("hurts" if key(a) < key(e) else ("helps" if key(a) > key(e) else "same"))
    h2[p] = "pass" if "engine better" in verdicts else ("fail" if verdicts and all(v == "direct better" for v in verdicts) else "no difference")
with open(os.path.join(R, "V78_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(summary[0].keys())); w.writeheader(); w.writerows(summary)
classes = {}
for m in ("group.orbits", "restrict.stabilizer", "count.size_witness"):
    hurt = [p for p, v in abl.get(m, {}).items() if "hurts" in v]
    classes[m] = ("untested" if m not in abl else "core" if len(hurt) >= 2 else "family-specific" if len(hurt) == 1 else "dead weight", hurt, abl.get(m, {}))
for s in summary: print(s)
print("H2:", h2)
for m, c in classes.items(): print("H4:", m, c)
json.dump(dict(H2=h2, H4={m: dict(cls=c[0], hurts_on=c[1], detail=c[2]) for m, c in classes.items()}), open(os.path.join(R, "V78_verdicts.json"), "w"), indent=1)
