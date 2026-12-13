"""V79b analysis of the frozen run. Usage: python analyze_v79b.py results"""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import implications as I
R = sys.argv[1]
rows = [json.loads(l) for l in open(os.path.join(R, "implications.jsonl"))]
summary = {}
for fam in ("line", "box", "convex", "null"):
    rs = [r for r in rows if r["family"] == fam]; B = I.BOUND[fam]
    certs = []                                      # (data points used, question labels, within bound?)
    for r in rs:
        for v in r["forced"].values(): certs.append((len(v["certificate"]) if v["certificate"] is not None else None, 1))
        for v in r["implications"]: certs.append((len(v["certificate"]) if v["certificate"] is not None else None, 2))
        for v in r["higher"]: certs.append((len(v["certificate"]) if v["certificate"] is not None else None, len(v["questions"])))
    over = [c for c in certs if c[0] is None or (B is not None and c[0] > B - c[1])]
    gap_pair, gap_all, checked = 0, 0, 0
    for r in rs:
        free = r["free"]; idx = {q: i for i, q in enumerate(free)}
        pair = [(idx[v["if_q"]], v["equals"], idx[v["then_q"]], 1 - v["must_be"]) for v in r["implications"]]
        high = [([idx[q] for q in v["questions"]], v["pattern"]) for v in r["higher"]]
        allowed = 0
        for pat in itertools.product((0, 1), repeat=len(free)):
            if any(pat[a] == x and pat[b] == y for a, x, b, y in pair): continue
            if any(all(pat[i] == p for i, p in zip(qs, ps)) for qs, ps in high): continue
            allowed += 1
        gap_pair += r["pairwise_patterns"] > r["true_patterns"]; gap_all += allowed > r["true_patterns"]; checked += 1
    nq = sum(len(r["truth"]) for r in rs); nforced = sum(len(r["forced"]) for r in rs)
    unforced = nq - nforced
    summary[fam] = dict(instances=len(rs), questions=nq, forced=nforced,
                        forced_correct=sum(r["truth"][q] == v["value"] for r in rs for q, v in r["forced"].items()),
                        implications=sum(len(r["implications"]) for r in rs), higher_order=sum(len(r["higher"]) for r in rs),
                        certificates=len(certs), certificate_sizes=sorted({c[0] for c in certs if c[0] is not None}),
                        max_certificate=max((c[0] for c in certs if c[0] is not None), default=None),
                        certificates_over_bound=len(over),
                        instances_pairwise_gap=gap_pair, instances_gap_after_higher_order=gap_all,
                        fit_errors_unforced=sum(r["fit_errors_on_unforced"] for r in rs), unforced_questions=unforced,
                        fit_errors_forced=sum(r["fit_errors_on_forced"] for r in rs),
                        engine_seconds_total=round(sum(r["seconds"] for r in rs), 2))
json.dump(summary, open(os.path.join(R, "V79b_summary.json"), "w"), indent=1)
for k, v in summary.items(): print(k, v)
