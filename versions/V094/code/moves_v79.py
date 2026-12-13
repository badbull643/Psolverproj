"""
Shape of a Problem - move registry, V79a revision (13 December 2026)

Changes from V78's registry (moves.py), each motivated by a V78 finding:
  * reify.certificate now requires EXPLICIT forbidden configurations (V78: proposed where it could not run).
  * quotient is generalised: bounded interval OR grid domain, and integer LINEAR OR POLYNOMIAL rules
    (the lifting lemma holds for any integer polynomial system). Cut-back is a window of an affine image.
  * change.multiplicative is new: positive-integer interval, monomial rules (prod x_i^c_i = 1), a scaling gap.
    It renames each integer by its exponent vector, which turns the rule into a linear pattern, then takes
    exponents mod m and cuts back by the smallest representative of each class (an injective section).
  * repair.local is now generic (oracle-based greedy completion plus one-out-two-in swaps).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import invariance_gap as ig

def features(name, dom, cons, incumbent=None, explicit_blocks=False):
    rep, rows = ig.analyse(name, dom, cons)
    kinds = set()
    for c in cons:
        if isinstance(c, ig.LinearPattern): kinds.add("linear_integer" if c.mod is None else "linear_modular")
        elif isinstance(c, ig.PolynomialRule): kinds.add("polynomial_integer")
        elif isinstance(c, ig.MonomialRule): kinds.add("monomial")
        elif isinstance(c, ig.CayleyRelation): kinds.add("difference_relation")
        else: kinds.add("other")
    sym = [r["map"] for r in rows if r["constraint"] and r["domain"]]
    gap = [r["map"] for r in rows if r["constraint"] and not r["domain"]]
    pos = dom.kind == "interval" and dom.lo >= 1
    return dict(problem=name, domain_kind=dom.kind, positive=pos, problem_symmetries=sym, gap=gap,
                constraint_kinds=sorted(kinds), pairwise=all(isinstance(c, ig.CayleyRelation) for c in cons),
                explicit_blocks=explicit_blocks, has_incumbent=incumbent is not None)

REQ = {
    "always": ("no requirement", lambda f: True),
    "group_acts": ("the problem itself has a non-trivial symmetry", lambda f: len(f["problem_symmetries"]) > 0),
    "incumbent": ("a current best answer exists", lambda f: f["has_incumbent"]),
    "explicit": ("forbidden configurations are given explicitly (enumerated)", lambda f: f["explicit_blocks"]),
    "gap": ("some symmetry of the constraints is not a symmetry of the problem", lambda f: len(f["gap"]) > 0),
    "bounded": ("the domain is a bounded interval or grid", lambda f: f["domain_kind"] in ("interval", "box")),
    "integer_algebraic": ("every rule is an integer linear or polynomial system (lifting lemma)",
                          lambda f: bool(f["constraint_kinds"]) and set(f["constraint_kinds"]) <= {"linear_integer", "polynomial_integer"}),
    "monomial": ("every rule is monomial: prod x_i^c_i = 1", lambda f: f["constraint_kinds"] == ["monomial"]),
    "positive_interval": ("the domain is an interval of positive integers", lambda f: f["positive"]),
    "scaling_gap": ("scaling preserves the rules but not the domain", lambda f: any(m.startswith("scaling") for m in f["gap"])),
}

class Move:
    def __init__(self, name, family, kind, requires, produces, derived_from=()):
        self.name, self.family, self.kind, self.requires, self.produces = name, family, kind, requires, produces
        self.derived_from = tuple(derived_from)

REGISTRY = [
    Move("compare.symmetry_gap", "compare", "core", ["always"], "symmetries, gap, rule"),
    Move("search.direct", "baseline", "core", ["always"], "best set by search in the original space"),
    Move("group.orbits", "group", "core", ["group_acts"], "unions of orbits of subgroups"),
    Move("count.size_witness", "count", "core", ["group_acts"], "closure when orbit sizes cannot fit"),
    Move("reify.certificate", "reify", "core", ["group_acts", "explicit"], "exact language ceilings"),
    Move("restrict.stabilizer", "restrict", "core", ["group_acts", "incumbent"], "languages of the incumbent's stabilizer"),
    Move("cancel.boundary", "cancel", "core", ["gap", "bounded"], "the unbounded domain on which the gap acts"),
    Move("group.residues", "group", "core", ["integer_algebraic"], "the quotient Z^d -> Z_M^d (lifting lemma)"),
    Move("name.exponents", "name", "core", ["monomial", "positive_interval"], "integers renamed by exponent vectors"),
    Move("quotient", "compose(cancel, group)", "derived", ["gap", "bounded", "integer_algebraic"],
         "symmetric modular problem; orbit languages of affine maps; window cut-back",
         derived_from=("cancel.boundary", "group.residues", "group.orbits")),
    Move("change.multiplicative", "compose(name, cancel, group)", "derived", ["scaling_gap", "monomial", "positive_interval"],
         "exponent-vector problem; classes mod m; smallest-representative section",
         derived_from=("name.exponents", "cancel.boundary")),
    Move("repair.local", "compose(construct, search)", "derived", ["incumbent"], "greedy completion and swaps",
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
