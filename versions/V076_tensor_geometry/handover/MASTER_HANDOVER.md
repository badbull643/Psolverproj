# Shape of a Problem · Continue after V76 and tensor geometry

**Daniel · 12 December 2026**  
V76 is the latest numbered checkpoint. The tensor geometry work is an exploratory supplement on previously seen problems. No V77 result has been recorded.

## Research question

When the available operations cannot settle a problem, can the reason for failure specify what to construct next? Daniel’s starting point is the necessary relation. Given a divides b and b divides c, a question about a and c suggests looking for a link through b. Try a small number of elementary operations under that obligation. Check whether the constructed object resolves the failure and charge for finding and verifying it.

Read the [guide](RESEARCH_STRATEGY_GUIDE.md), [direction](RESEARCH_DIRECTION.md), [open register](V76/DIRECTION_AT_V65.md) and [V76 handover](V76/CONTINUE_FROM_V76.md) before designing a new trial. Earlier stop rules and negative findings remain in force. Qwen is paused and the human pilot stays with Daniel.

## Where the evidence stands

- V76 showed how failed groups restrict possible thresholds and, on a finite planar grid, exclude intervals of slopes. The primary timing comparison lost to binary search. Larger tests benefited from checking conflicts early, with a reversal on the solved subset. Count the cost of compiling and reusing features.
- A tree fitting every training example made 58 errors on 780 extended inputs. Conditional on a single affine comparison, 752 answers were forced and 28 remained ambiguous. All forced answers matched the generators. Of the tree errors, 41 violated a forced answer. Geometric majority made one error and the small-integer baseline made zero.
- The [supplement](Tensor_Geometry/Tensor_Geometry_Review.md) borrows normalized mean width from the OpenAI paper to weight compatible cuts. Exact rational checks decide impossibility. The paper's tensor prices are not established computational costs for our solver. A geometric weight is not a calibrated probability of truth.
- With one simulated query per case, geometric selection settled 17 of 28 points including the four queries. Conventional optimal worst-case choices settled 14–17 depending on ties. Random choice averaged 9.5. Changing units changed one choice. No selection advantage has been established.
- The post hoc finding worth testing is that the remaining questions in each of these four cases form an implication chain. All 24 adjacent implications passed exact checks. A 1 forces the earlier answers to 1 and a 0 forces the later answers to 0. Ordinary binary search then finds the finite pattern. This does not uniquely determine an infinite law.

## Proposed next experiment · V77

Freeze a protocol before inspecting fresh outcomes. Ask whether the engine can discover and certify relations **between questions** without being given the correct order or explanation. Treat the four V76 cases as exposed regressions only.

1. Separate a question that tests a whole class of explanations from one that resolves ambiguity inside it. In the first fee case (4,8) challenges the first tree against every fitting single cut, whereas (7,12) divides the fitting cuts.
2. Include hidden generators with chains, partial orders, incomparable answers, noisy assumptions or absent representations, and examples where the simplest fit extrapolates poorly. Specify oracle access and allow abstention and multiple acceptable answers.
3. Use scores to propose an order. Try to construct a surviving explanation answering earlier 0 and later 1. A verified impossibility certifies the implication. A counterexample refutes the proposed link. Retain it and test whether revising the order or using a partial order pays.
4. Compare against cheap orderings, small descriptions, boundary probes, random and balanced queries, exact elimination, binary search when justified and appropriate specialist methods. Report coverage, common solved cases, worst-case guarantees and total cost, including failed tests, acquisition, verification, precision and reuse. Keep discovery capability separate from speed.
5. Preserve V65's stop, V69 misspecification, V70 ordering losses, V72 controls, V73–V76 limitations and the earlier open register. Revisit mixed Olympiad transfer around V78–80 under guide section 8. N155 remains pending and the full N176 remains unavailable.

## Suggested opening request for a new session

Read START_HERE.md and MASTER_HANDOVER.md, the unchanged guide, V76 report and the tensor geometry review. Continue Shape of a Problem with a frozen V77 experiment on discovering implications between questions. Preserve the conventional baselines, exposed-case boundary, negative results and full cost accounting. Leave Qwen paused and the human pilot with Daniel. Create a reproducible checkpoint.
