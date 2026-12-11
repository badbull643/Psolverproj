# Shape of a Problem — V4 local argument-planning results

## Executive conclusion
20/20 scheduled Qwen runs completed. B (intermediate receipts alone) solved 2/5; C (receipts plus redundancy mask) solved 4/5; D (mask plus heuristic) also solved 4/5. A (blind plan, then symbolic execution) solved 4/5. Greedy S and stochastic H each solved 4/5; uniform eligible U solved 85/100 trials over the same five tasks. Direct symbolic reference solved 5/5. No complementary LLM advantage established. The sample contains five authored synthetic tasks, one seed per model arm per task. No inference rerun performed.

## Verification
Manifest hashes of runner, proof engine and protocol match archived originals; model digest matches protocol (not independently hashing local weights). All 20 model traces replayed with logged logits and recorded seed; all 110 planner traces replayed with their recorded seeds. Both summaries reproduced. All 130 proof records checked, and all 107 decisive outcomes matched independently recomputed concrete DP/BFS + chain join reference. 148 executed model operations, including 89 local certificates. Replay uses the archived checkers, not formal proof assistant verification. Raw logits are trusted as reported by the local runtime. Stable-cache, llama-cpp-python 0.3.4, Python 3.12.10, requested GPU layers -1, eight digit token IDs 15–22. All timing excludes initialization/preflight.

## Primary comparison
| Task | A | B | C | D | S | H | U successes /20 |
|---|---|---|---|---|---|---|---|
| J1 | I | I | I | I | I | I | 19 |
| J2 | P | ? | P | P | P | P | 16 |
| J3 | I | ? | I | I | I | I | 16 |
| J4 | ? | ? | ? | ? | ? | ? | 14 |
| J5 | I | I | I | I | I | I | 20 |
I=impossible, P=possible, ?=unknown. C gains J2 and J3 over B, no losses; two paired discordances only. No statistical generalization warranted. D changes no outcomes relative to C. A is not unaided math: it plans with model logits then executes in the same engine. B and C both see receipts; forced-choice skipping is an additional difference. Model arms use equal action ceiling, not equal wall clock or evaluated tokens. No-op means engine already knows fact or link is consistent, not simply zero domain reduction. A generates eight actions even if execution stops earlier.

| Arm | Plan choices | Executed | Model queries | No-ops | Zero domain gain | Time seconds |
|---|---:|---:|---:|---:|---:|---:|
| A | 40 | 37 | 40 | 2 | 9 | 4.7777345 |
| B | 37 | 37 | 37 | 6 | 12 | 8.8397317 |
| C | 38 | 38 | 35 | 0 | 6 | 8.6196151 |
| D | 36 | 36 | 34 | 0 | 4 | 7.9282288 |
| S | 34 | 34 | 0 | 0 | 2 | 0.0010862 |
| H | 32 | 32 | 0 | 0 | 1 | 0.0011416 |
All model runs total 30.1653101 s, reported engine time 8.6297 ms. Direct reference total 0.0927 ms. These are single local timing observations, not robust speed benchmarks. Receipt/context processing adds model work. D fewer actions than C, but both model-free planners use fewer than D.

## Retrospective logits diagnostic
Before masking, over eight action tokens only, C assigned on average 14.277% raw softmax mass to excluded actions (35 queried steps, raw argmax excluded 4 times); D 17.345% (34 steps, argmax excluded 5 times). This is state-dependent redundancy, not proof a full text continuation is impossible. It does not establish an internal neural attractor. B executed six redundant actions; C/D executed zero by design. Zero domain gain sometimes establishes new knowledge and is not necessarily wasted work.

## Retrospective stopping-rule defect (R26)
Positive termination currently requires all three exact facts AND both domain links fully consistent. For existential reachability it suffices to find a single linked triple in the exact restricted domains and construct/check its three local paths. Given exact local membership and independent station rules, the linked triple and witnesses prove feasibility regardless of other candidates. For J4, C/D end with A={9,20}, B={10,21}, C={22,24}; A/B have a larger A domain but still retain (20,21,24). Constructive proof: 1 XOR 21 =20; 3+7+11=21; 4 XOR 12 XOR 16=24. Both links hold. Every model condition already has all three exact facts by action 6 (A) or 7 (B,C,D). S by action 7, H lacks B exact. The original unknown results were conservative, not incorrect impossibility verdicts.

Replay recorded event prefixes using a separate checked witness-stop diagnostic. No new model calls, no changed primary results. A 4->5; B 2->3; C 4->5; D 4->5; S 4->5; H 4->4; U 85->92/100. This is post hoc, not a prospectively tested new policy; future engine should test this termination rule. It also shows the bottleneck was partly proof completion recognition, not reasoning selection alone. For these simple chains, full exact join can be done directly. It is not a meaningful hard benchmark for general reasoning.

## Next stage
Do not simply extend the eight-digit menu or run more small instances. First implement goal-directed closure/witness recognition, and use automatic cheap propagation to saturation as a strong model-free reference. Then design independently held-out tasks with nontrivial representation selection or lemma synthesis, genuinely different costs (not just action count), and cases where symbolic search faces real combinatorial cost. Compare model-free informed search, model-only planner, hybrid guided planner and direct solver with total computation charged. Separate learned probability guidance from deterministic consequences and symbolic operation generation; require new evidence of complementarity before claiming amplification. V4 has no open-ended lemma invention or natural-language proof interpretation. No claim of novelty or external formal verification.
