# V70 · What can a proof obligation force?

Internal mathematical note · 12 December 2026 · No priority claim

## 1 · What to ask before enumerating expressions

Let Ω be the legal assignments to the premises. Each assignment s supplies observable values u₁(s), …, uₙ(s). The goal defines a set W(s) of acceptable witnesses. A uniform expression must choose a member of W(s) at every s, using a sequence of deterministic elementary operations.

**Necessary information.** Pick any finite set B of legal assignments whose permitted witness sets have empty common intersection. Define D(B) to contain every observation which is nonconstant on B. Every successful expression must use an observation from D(B).

**Proof.** If the expression omits that set, its inputs and hence its output are constant on B. The output would belong to every W(s) there, a contradiction. This holds regardless of the cost or choice of elementary operations. If D(B) is empty, the given observations cannot solve the task. If one legal assignment already has no witness, it refutes the statement itself.

Thus search may keep a list of requirements, each of the form “use at least one input from this list”. Every new failure of an entire proposed set of inputs can prune other proposals as well. With positive input prices the minimum price of a set meeting all requirements is a lower bound on the input cost. For a nonempty binary expression tree requiring at least h distinct inputs, at least h−1 binary operations are needed.

For unique answers it suffices to consider pairs. If no two assignments agreeing on the selected observations require different values, a function on the observed tuples exists. Implementing the function with the available operations is a further obligation. For multiple acceptable answers pair tests alone can fail. Three assignments with sets {1,2}, {2,3} and {1,3} have pairwise intersections but no common witness. On finite Ω, testing all blocks with a common observed tuple is sufficient for unrestricted lookup.

**Recursive use.** If a proposed parent step combines two children, any contrast missed by the first child must be handled by the second. More precisely, fix a left child F and operation g. Replace W(s) by the set of all t with g(F(s),t) in W(s). Now apply the same argument to the right child. An empty set rules out that choice. For a unique required number k, addition forces k−F. Multiplication by nonzero F forces an exact integer quotient, while F=0 permits everything if k=0 and nothing otherwise. In V70 the inverse index implements this last step on a single anchor, followed by screening and exact proof. The experiment does not recurse through an unbounded language.

## 2 · Divisibility as witness construction

Use integer divisibility in its existential sense. Choose x,y with b=ax and c=by. The target asks for k with c=ak. For the assignments a=1, y=1 and x=1,2, the forced k changes from 1 to 2 with x alone. Interchanging x and y gives the other requirement. If only the two premise witnesses are offered, both must occur. With just two leaves the possibilities up to commutativity are x+y, x−y, y−x and xy. The last works because (ax)y=a(xy), with xy integral. This covers a=0 without cancelling a. The program used a different anchor and reached the same result.

The observation list matters. If a derived observation contains both factors, the certificate may permit using it instead. If division is added, other proof paths become possible. The universal statement concerns dependence on information, not compulsory notation.

**A sharp family.** For q successive links bᵢ=bᵢ₋₁ xᵢ, expose only the free xᵢ as leaves. Set b₀=1 and all other multipliers to one while varying xᵢ. Each xᵢ is forced, yielding q−1 binary operations as a lower bound. A product attains the bound. More strongly, with +, −, × and only those leaves, every size-optimal expression uses multiplication at every internal node. Each variable occurs once at the minimum. A sum or difference at an internal node of a tree on disjoint variables reduces the maximum total degree strictly below the leaf count there. Multiplying elsewhere can never restore the loss. The required product has degree q. The same reasoning holds for any nonzero target of total degree q over degree-one leaves with precisely q occurrences.

**Endpoints alone do not imply transitivity.** From x dividing both b and c one cannot infer b divides c. For x=2, b=4 and c=6 the witness set is empty. A shared intermediate suggests a question. Only the defining equations and a checked composition license the conclusion.

## 3 · Asking how many uses are necessary

Work with integer polynomial observations. Along a legal affine line of assignments, suppose r+1 consecutive points force unique witnesses and their order-r forward difference is nonzero. Any polynomial expression meeting the goal has degree at least r on that line. Indeed, differencing reduces positive degree by at least one and kills constants.

Let uᵢⱼ be an upper bound on the degree of observation j along line i, using zero as an upper bound for zero polynomials. If a tree uses each observation mⱼ times, a necessary condition for each tested line is

    Σⱼ uᵢⱼ mⱼ ≥ rᵢ.

Proof is by induction on the tree. Addition and subtraction preserve the larger upper bound, multiplication adds the bounds. The sum over all leaves therefore bounds the final degree. Using syntactic upper bounds for inputs is safe. Inferring their upper degrees from a small sample alone is unsafe.

For a proposed partition of the leaves between two children, let their corresponding bounds be p and q on one line. If r exceeds p+q, reject that split. If r exceeds max(p,q), only multiplication can work among the three allowed operations. After that choice, the respective children have lower bounds max(0,r−q) and max(0,r−p). For an additive root at least one child must supply degree r. These obligations can in principle propagate down a tree. V70 tests the whole multiset and final operation. It does not implement the entire recursion.

**Example.** Let b=ax and e=ay and ask for k with ak=(b−e)(x−y). On lines with a nonzero, each of x and y separately gives second difference 2. With the raw variables and b,e, each leaf has degree at most one in one of x,y and zero in the other. Thus at least four leaves are necessary. The expression (x−y)(x−y) works, attaining three binary operations. A shared intermediate would allow one subtraction and a squaring by multiplication, so this tree result cannot be transferred unchanged to circuits.

For the diagnostic square (x+y−z)² on raw inputs the same argument requires six occurrences. A slope at the anchor x+y=z could vanish. A second difference still detects a required quadratic dependency. Conversely a function such as (x−2)(y−3) vanishes on both coordinate lines through (2,3). A missed dependence merely weakens this filter. It never licenses deleting an input as irrelevant.

When L,R are nonzero polynomials and LK=R is an identity, the degree of K in each variable equals that of R minus that of L, by multiplication over an integral domain. The exact algebraic comparator can read all these requirements without constructing K. This explains why sampled tests can tie conventional reasoning here.

## 4 · Why the next question sometimes cannot improve the cost

Suppose the current proposed answer H has finitely many competitors G. For each such G, form the set of available questions where it disagrees with H. On a truthful H transcript, certification requires meeting every one of these sets. Conversely any such selection certifies H against this list. This is the same logical requirement as in section 1, applied to distinguishing hypotheses. Verification of a fixed claim differs from identification of an arbitrary unknown target. One need not know in advance which branch will occur.

Consider n=2^d points over the binary field, d≥3. The claim is that all points are separate. Each allowed nonzero displacement δ partitions the points into n/2 parallel pairs. The quotient by δ is an affine space of dimension d−1. Alternatives merge precisely those δ-pairs whose locations lie on an affine hyperplane of this quotient. Allow s distinct directions.

**Clean-target theorem.** Every procedure asking only still-informative comparisons certifies the clean target in exactly sd questions. When every isolated merger in the allowed directions is also admitted, this becomes sn/2. Both counts are sharp for exact certification.

**Proof.** Locations previously found separate for one direction must be avoided by a surviving hyperplane. Over the binary field the complement of a hyperplane is a hyperplane. Thus a new location can still lie in a surviving merger precisely when outside the affine span of previous tests. For the nontrivial implication, choose an affine linear form vanishing on the old span but equal to one at the new point. With no old point every location is eligible. Informative tests increase affine rank by one, until d affinely independent locations have been tested. A pair belongs to a unique direction, so the counts add. If isolated exceptions are allowed every untested eligible pair remains a possible exception. Testing all eligible pairs suffices, even with further alternatives composed of such pairs. This proves both assertions.

At d=5, clean certification takes 5 tests with one known direction or 155 with all 31 directions possible. Admitting isolated exceptions raises these to 16 and 496. Achieving these costs in the narrow model does not cover violations of the promise. In particular the affine-basis result requires the binary field. The complement argument fails in larger fields.

**An already observed exception.** If a binary linear grouping has merged one pair, its kernel forces every translate of that merge. Under the alternative that exactly that pair was merged, any one further translated comparison distinguishes the two explanations. If the language permits several other patterns, the question can reject linearity while leaving the correct alternative open. The V69 replay uses a declared small expanded class.
