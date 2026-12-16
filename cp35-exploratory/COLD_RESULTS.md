# CP35-E cold mathematical results

Disclosed developer-selected questions; ordinary process execution; not formal
custody or an independently assessed discovery experiment. Exact CP35 engine and
budget, no changes to strict source. All eight cold runs show verified empty
startup and a separate frozen-kernel replay (or replayed unresolved disposition).
The table retains all original claims. Truth labels below are direct external
mathematical assessment after execution, not passed to workers.

| Case | Literal claim (see plan.json for exact syntax) | Truth | Outcome | Paid | Process seconds |
|---|---|---|---|---:|---:|
| cold-01 | 37*19+23=726 | true | certified | 27,215 | 0.365 |
| cold-02 | exists integer x in [0,50], 5*x+4=49 | true | certified | 1,018,336 | 17.406 |
| cold-03 | exists integer x in [0,30], x*x=81 | true | B task state cap | 2,110,796 | 46.546 |
| cold-04 | exists integer x,y in [0,25], x+y=19 and x*y=88 | true | B task state cap | 2,765,760 | 65.690 |
| cold-05 | exists integer x in [0,30], x*x+x=56 | true | B task state cap | 1,930,659 | 43.234 |
| cold-06 | exists integer x in [0,50], x*x=2 | false | B task state cap (not refuted) | 1,975,843 | 40.173 |
| cold-07 | forall integer x in [0,4], x*x>=x | true | agenda exhausted | 475 | 0.266 |
| cold-08 | 23*17-11=380 and 49/7+13=21 | false | agenda exhausted (not refuted) | 143,339 | 0.866 |

Total paid units: 9,972,423. Total process seconds: 214.546 (excludes external
replay and staging). True-claim proof coverage 2/6; no false certification,
no checked false refutation. These numbers are neither a formal score nor a
claim about general mathematical ability.

External truth justifications: cold-01 arithmetic evaluates to 726; cold-02
x=9; cold-03 x=9; cold-04 x=8,y=11; cold-05 x=7; for cold-06 the square of
any nonnegative integer is either 0,1 or at least 4; for cold-07 x=0 or 1
gives equality and for 2 through 4 x*x>=x; cold-08 second equality is false
(20, not 21).

## Generated proof and grammar

Cold-02 constructs the explicit certificate witness `(5*1)+4` (9), verifies
integer membership and the original body. This was not provided as a
witness; the root literal question's 5 and 4 and primitive seed 1 were
available. The engine also acquires a three-input expression definition
`object_e0fe86823c2c8476676a97b9(a,b,c) = a*b+c`, event index 14502,
and records three named witness offers. Those offers alone do not identify
the successful route: they offered other expressions. The certificate
establishes solving, not a general inverse-equation solver.

Across the eight independent runs, 32 grammar origin events and 185 named
witness offers were recorded (including repeated definitions between
independent cases). Cold-05 acquires a single-input expression
`object_00d05943a1fb200d81280efc(a) = a*a+a` and offers it 22 times, but
does not solve the root. This is syntax generalization compatible with the
input's own mathematical expression, not a demonstrated new method.

The main observed failure for integer witness search is the B-task-state
cap: four cases stopped with substantial retained state well before the
paid cap. The quantified universal claim has no successful introduction
path at all. The code's existential primitive producer advances the
global syntax pool and tries explicit witness obligations; goal-directed
repair is currently limited. Relevant general archive features: G03
goal-directed open-hole construction and failure guidance, I03 collective
avoidance, I05/06 representation/equivalence and B03 recursive tasks.
Do not respond by restoring mathematical algorithms or adding an inverse
equation/square-root or finite-domain evaluator. Next examine whether
unmet proof obligations actually drive general structural synthesis of
reusable input-to-witness/lemma programs, and whether acquired methods
can be consumed by fresh proof tasks. No budget adjustment within these
reported runs.

See cold-evidence.json for replay log digests, grammar event summaries,
certificate wires, worker costs and artifact hashes. Raw large logs and
checkpoints are retained in the execution workspace, not committed.
The paired exploratory curriculum is a separate outstanding result.
