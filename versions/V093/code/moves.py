"""
Shape of a Problem - the move registry (13 December 2026, prepared for V78)

Every move the engine may use is registered here with
  * the project's elementary move it belongs to (compare, count, restrict, group, cancel, reify, compose, ...),
  * whether it is CORE or DERIVED (a declared composition of core moves),
  * its REQUIREMENTS, each a named test on computed problem features (never on the problem's name),
  * what it PRODUCES, a rough COST, the code that implements it, and its V77 evidence.
`propose(features, disabled)` returns the moves whose requirements hold, in a fixed order, with reasons, and
the moves that were blocked and why. Disabling a core move also blocks every derived move built from it,
which is what the V78 ablation needs. Direct search is always proposed as the competitor (cost rule).

Usage: python moves.py [output_folder]     (standard library only; uses invariance_gap.analyse)
"""
import sys, os, csv, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invariance_gap as ig

# ------------------------------------------------------------------ features (computed, not declared)
def features(name, dom, cons, incumbent=None):
    rep, rows = ig.analyse(name, dom, cons)
    kinds = set()
    for c in cons:
        if isinstance(c, ig.LinearPattern): kinds.add("linear_integer" if c.mod is None else "linear_modular")
        elif isinstance(c, ig.CayleyRelation): kinds.add("difference_relation")
        else: kinds.add("other")
    sym = [r["map"] for r in rows if r["constraint"] and r["domain"]]
    gap = [r["map"] for r in rows if r["constraint"] and not r["domain"]]
    return dict(problem=name, domain_kind=dom.kind, problem_symmetries=sym, gap=gap, constraint_kinds=sorted(kinds),
                pairwise=all(isinstance(c, ig.CayleyRelation) for c in cons),
                coefficient_sums=[sum(c.c) for c in cons if isinstance(c, ig.LinearPattern)],
                has_incumbent=incumbent is not None)

# ------------------------------------------------------------------ requirements
REQ = {
    "always": ("no requirement", lambda f: True),
    "group_acts": ("the problem itself has a non-trivial symmetry", lambda f: len(f["problem_symmetries"]) > 0),
    "incumbent": ("a current best answer exists", lambda f: f["has_incumbent"]),
    "pairwise": ("constraints are pairwise (a graph)", lambda f: f["pairwise"]),
    "blocks": ("constraints are forbidden configurations (any arity)", lambda f: True),
    "gap": ("some symmetry of the constraints is not a symmetry of the problem", lambda f: len(f["gap"]) > 0),
    "boundary": ("the domain is a bounded interval (its boundary is what breaks the gap)", lambda f: f["domain_kind"] == "interval"),
    "integer_linear": ("every constraint is an integer linear equation (lifting lemma)",
                       lambda f: f["constraint_kinds"] == ["linear_integer"]),
}

class Move:
    def __init__(self, name, family, kind, requires, produces, cost, code, evidence, derived_from=()):
        self.name, self.family, self.kind = name, family, kind
        self.requires, self.produces, self.cost, self.code = requires, produces, cost, code
        self.evidence, self.derived_from = evidence, tuple(derived_from)

REGISTRY = [
    Move("compare.symmetry_gap", "compare", "core", ["always"],
         "the problem's symmetries, the constraint-only symmetries, the rule (R1/R2/R3)",
         "maps x samples; seconds", "invariance_gap.analyse",
         "Right rule on 6 of 6 problems (V77); written after the Golomb case"),
    Move("search.direct", "baseline", "core", ["always"],
         "a best set found by search in the original space", "exponential; capped by budget",
         "hyper_escalation.search (singleton orbits); golomb_dfs.c; r3_exact.c; mis_ils.c",
         "Won on 3-term progressions (0.26 s for N <= 60); lost on Golomb 15-16 marks"),
    Move("group.orbits", "group", "core", ["group_acts", "blocks"],
         "a language: unions of orbits of a sampled subgroup", "orbits per subgroup; clique/B&B with budget",
         "general_escalation.language; hyper_escalation.evaluate",
         "Known optima for codes, odd-cycle powers, caps (9 problems); stalls on symmetry-poor optima"),
    Move("count.size_witness", "count", "core", ["group_acts"],
         "closure of a language when no orbit-size sum fits in (incumbent, ceiling]", "subset-sum bit-set",
         "language() in both engines", "Closed 41,287 of 82,225 k-wise languages; the C7 multiple-of-7 witness"),
    Move("reify.certificate", "reify", "core", ["group_acts", "blocks"],
         "an exact, storable proof that a language (and every supergroup's) cannot beat k",
         "LP (any arity) or SDP (pairwise) per language", "hyper_escalation.exact_lp_bound; exact_certificates.certify",
         "284 of 284 closures re-proved exactly; standalone checker"),
    Move("restrict.stabilizer", "restrict", "core", ["group_acts", "incumbent"],
         "languages of subgroups of the incumbent's stabilizer (each contains the incumbent)",
         "stabilizer backtracking + per-subgroup search", "general_escalation.stabilizer / descent_groups",
         "Diagnosed symmetry-poor incumbents (orders 7, 8); found no improvement"),
    Move("cancel.boundary", "cancel", "core", ["gap", "boundary"],
         "the unbounded domain on which the gap symmetries act", "free", "invariance_gap (rule R2, first half)",
         "Golomb, sum-free, 3-term progressions"),
    Move("group.residues", "group", "core", ["integer_linear"],
         "the quotient Z -> Z_M, safe by the lifting lemma", "free", "invariance_gap (rule R2, second half)",
         "As above"),
    Move("quotient", "compose(cancel, group)", "derived", ["gap", "boundary", "integer_linear"],
         "a symmetric modular problem; orbit languages of affine maps of Z_M; cut back by window or preimage",
         "moduli x subgroups x B&B", "invariance_gap.execute_R2; golomb_escalation.escalate",
         "Optimal Golomb rulers for 10, 11, 12, 14 marks; sum-free optimum; LOST to direct search on 3-term progressions",
         derived_from=("cancel.boundary", "group.residues", "group.orbits")),
    Move("repair.local", "compose(construct, search)", "derived", ["incumbent"],
         "a locally improved answer seeded by the incumbent", "local search moves; capped",
         "mis_ils.c (odd-cycle powers only)", "Kept 35 and 32 but did not improve them; generic version not built",
         derived_from=("search.direct",)),
]
BY_NAME = {m.name: m for m in REGISTRY}

def blocked_by(move, disabled):
    if move.name in disabled: return move.name
    for d in move.derived_from:
        b = blocked_by(BY_NAME[d], disabled)
        if b: return b
    return None

def propose(f, disabled=frozenset()):
    available, blocked = [], []
    for m in REGISTRY:
        failed = [REQ[r][0] for r in m.requires if not REQ[r][1](f)]
        b = blocked_by(m, disabled)
        if b: blocked.append((m.name, f"disabled ({b})"))
        elif failed: blocked.append((m.name, "requirement fails: " + "; ".join(failed)))
        else: available.append(m.name)
    return available, blocked

# ------------------------------------------------------------------ demonstration
def demo_specs():
    out = list(ig.specs())
    def gp_sample(rng):
        a, r = rng.randint(1, 20), rng.randint(2, 5); return [a, a * r, a * r * r]
    out.append(("No 3-term geometric progression, [1, 50]", ig.Interval(1, 50),
                [ig.SampledConstraint("x*z = y^2 with x < y < z", gp_sample,
                                      lambda ys: ys[0] * ys[2] == ys[1] * ys[1] and len(set(ys)) == 3)]))
    return out

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "outputs"; os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "P_move_registry.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["move", "family", "kind", "requires", "produces", "cost", "code", "derived_from", "v77_evidence"])
        for m in REGISTRY:
            w.writerow([m.name, m.family, m.kind, "; ".join(REQ[r][0] for r in m.requires), m.produces, m.cost,
                        m.code, ", ".join(m.derived_from), m.evidence])
    rows = []
    for name, dom, cons in demo_specs():
        f = features(name, dom, cons, incumbent=None)
        for label, dis in (("full registry", frozenset()), ("without group.residues", frozenset({"group.residues"}))):
            av, bl = propose(f, dis)
            rows.append(dict(problem=name, registry=label, gap=", ".join(f["gap"]) or "none",
                             constraint_kinds=", ".join(f["constraint_kinds"]), available=", ".join(av),
                             blocked=" | ".join(f"{n}: {why}" for n, why in bl)))
            print(f"{name} [{label}]\n   available: {', '.join(av)}")
    with open(os.path.join(OUT, "P_move_proposals.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
