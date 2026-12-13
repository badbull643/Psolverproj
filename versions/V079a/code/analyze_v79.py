"""V79a analysis with the frozen 0.1 s tolerance. Usage: python analyze_v79.py results"""
import sys, os, json, glob, csv
R = sys.argv[1]; TOL = 0.1
rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(R, "runs_*.jsonl"))) for l in open(f)]
by = {(r["problem"], r["size"], r["policy"]): r for r in rows}
problems = ["sidon2d", "corner", "msidon", "code4"]
def cmp(a, b):
    if a["value"] != b["value"]: return 1 if a["value"] > b["value"] else -1
    ta, tb = a["time_to_reference"], b["time_to_reference"]
    if ta is None and tb is None: return 0
    if ta is None: return -1
    if tb is None: return 1
    return 0 if abs(ta - tb) < TOL else (1 if ta < tb else -1)
summary, H1, H2, abl = [], {}, {}, {}
for p in problems:
    sizes = sorted({r["size"] for r in rows if r["problem"] == p}); res = []
    for s in sizes:
        d, e = by.get((p, s, "direct")), by.get((p, s, "engine"))
        if not d or not e: continue
        c = cmp(e, d); res.append(c)
        ref = by.get((p, s, "reference"))
        tr0 = e["trace"][0]; plan = next(t for t in e["trace"] if t["stage"] == "plan")
        H1[p] = dict(gap=tr0["gap"], available=tr0["available"], executable=plan["executable"])
        summary.append(dict(problem=p, size=s, reference=e["reference"], reference_status=(ref or {}).get("reference_status", "literature"),
                            direct=d["value"], direct_t=d["time_to_reference"], engine=e["value"], engine_t=e["time_to_reference"],
                            engine_best_from=e["best_source"], verdict={1: "engine better", -1: "direct better", 0: "tie"}[c],
                            executable=" ".join(plan["executable"])))
        for m in ("quotient", "change.multiplicative", "group.orbits", "repair.local"):
            a = by.get((p, s, f"engine_without_{m}"))
            if a: abl.setdefault(m, {}).setdefault(p, []).append(-cmp(a, e))   # +1: removing it hurts
    H2[p] = "pass" if 1 in res and -1 not in res else ("fail" if -1 in res and 1 not in res else ("mixed" if res and 1 in res else "no difference"))
H4 = {}
for m in ("quotient", "change.multiplicative", "group.orbits", "repair.local"):
    d = abl.get(m, {}); hurt = [p for p, v in d.items() if 1 in v]
    H4[m] = dict(cls="untested" if not d else "core" if len(hurt) >= 2 else "family-specific" if len(hurt) == 1 else "dead weight",
                 hurts_on=hurt, detail=d)
H3 = {m: ("pass" if H4[m]["hurts_on"] else ("untested" if H4[m]["cls"] == "untested" else "fail")) for m in ("quotient", "change.multiplicative")}
with open(os.path.join(R, "V79_summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(summary[0].keys())); w.writeheader(); w.writerows(summary)
json.dump(dict(tolerance=TOL, H1=H1, H2=H2, H3=H3, H4=H4), open(os.path.join(R, "V79_verdicts.json"), "w"), indent=1)
for s in summary: print(s)
print("H2", H2); print("H3", H3)
for m, v in H4.items(): print("H4", m, v["cls"], v["hurts_on"], v["detail"])
