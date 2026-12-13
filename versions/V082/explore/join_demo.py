"""
Exploratory join of the two halves: implication certificates between construction languages.
Questions: "does orbit language L_H reach the target value?" for the subgroup languages of V81.
Certified implications, free of search: if every H-orbit is a union of K-orbits then L_H is contained in L_K, so
"L_H reaches the target" forces "L_K reaches it", and "a COMPLETED search of L_K stays below" forces "L_H stays below".
Policy compared: search languages in V81's fixed order vs search using these implications to skip settled
languages (coarse-to-fine, and skip every language whose answer is already forced). Cost = language searches.
Values come from V81's saved results; nothing is searched again.
"""
import sys, json, itertools
sys.path.insert(0, "/home/claude/v81/code")
import why_orbits as W, v78_engine as V8, moves_v79 as mv, v79_engine as E9
rows = [json.loads(l) for l in open("/home/claude/v81/results/why_orbits.jsonl")]
out = []
for r in rows:
    P = W.make(r["problem"], r["n"]); f = mv.features(P.name, *P.spec)
    G = V8.close_group(E9.pmaps(P, f["problem_symmetries"]), P.N); nontriv = [g for g in G if list(g) != list(range(P.N))]
    seen, parts = set(), []
    for gens in [[g] for g in nontriv] + [[g, h] for g, h in itertools.combinations(nontriv, 2)]:
        orb = V8.orbits_of(gens, P.N); key = tuple(map(tuple, orb))
        if key in seen: continue
        seen.add(key); parts.append([frozenset(o) for o in orb])
    L = r["languages"]; assert len(L) == len(parts) and all(len(p) == l["orbits"] for p, l in zip(parts, L))
    n = len(L); reach = [l["reaches_target"] for l in L]; exact = [l["exact_in_language"] for l in L]
    blockof = []
    for p in parts:
        m = {}
        for i, o in enumerate(p):
            for x in o: m[x] = i
        blockof.append(m)
    def contained(h, k):   # L_h subset of L_k: every h-orbit is a union of k-orbits
        return all(all(blockof[h][y] == blockof[h][next(iter(ko))] for y in ko) for ko in parts[k])
    sub = [[contained(h, k) for k in range(n)] for h in range(n)]
    goal_found = any(reach)
    # fixed order: search until a language reaches the target, or all searched
    fixed = next((i + 1 for i in range(n) if reach[i]), n)
    # implication-aware: search the largest (finest) unsettled language first; propagate both directions
    known = {}; cost = 0
    while True:
        if any(v is True for v in known.values()): break
        open_ = [i for i in range(n) if i not in known]
        if not open_: break
        i = max(open_, key=lambda j: (L[j]["orbits"], -j)); cost += 1
        known[i] = reach[i]
        if reach[i]:
            for k in range(n):
                if sub[i][k]: known.setdefault(k, True)
        elif exact[i]:
            for h in range(n):
                if sub[h][i]: known.setdefault(h, False)
    out.append(dict(problem=r["problem"], n=r["n"], languages=n, symmetric_optimum=goal_found,
                    searches_fixed_order=fixed, searches_with_implications=cost,
                    containments=sum(sub[h][k] for h in range(n) for k in range(n) if h != k)))
    print(out[-1])
json.dump(out, open("join_demo.json", "w"), indent=1)
