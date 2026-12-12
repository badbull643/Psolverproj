# V72 · Compact inputs, counterexamples and new questions
12 December 2026. Internal experiment. No claim of priority or holdout.

## Inputs

An unobserved vector of n binary independent parameters is legal. The original p readings are independent parities of the parameters. Forbidden resources are described by conjunctions of binary linear equations on the parameters. All such rules fire simultaneously. A correct plan must work on every parameter vector, including different vectors giving the same observations. Choose one resource, a perfect matching, or a directed path. Every arm receives the same raw specification. Only the generator knows the names, permutations and intended types of cases. No truth table, working parity or witness is passed. The elementary combining operation XOR is supplied. This is a deliberately tractable input language.

## A · Question trees over original readings

Use the fresh small bank from cases72.py. Minimise worst-case depth. Compare the following arms and check all certificates. A counterexample is one hidden assignment on which the proposed output is invalid. Search for it by solving a triggered rule together with the path. Return the entire resource mask at a witnessed assignment. Keep every failed attempt and charge final successful verification. All example-based arms use the same sample optimiser and first available failing rule. Start with no examples. Each iteration fits a minimum-depth plan to the accumulated examples.

- First counterexample only.
- First counterexample on each failed leaf per round.
- Continue inside a failed leaf until either one common answer is certified or the accumulated rows admit none. Learn from the entire conflict, shrink it by deletion for the certificate. No free conflict oracle. Reuse the same optimiser. Compare this arm primarily with first-counterexample synthesis. 
- Direct exact recursion over symbolic subproblems. Intersect resources safe on every completion of a partial observation, then recurse on informative splits. 
- Materialise all hidden situations and use V71 dynamic programming or its specialist cascade. Also group by readings first as a stronger table comparison. As a diagnostic, force the first acceptable object on each hidden row, a stricter problem.

For acquired conflicts test the V71 packing at a hypothetical all-zero transcript using only discovered witnesses. Do not use the true row population to select the reference. Count how often a lower bound certifies depth. Distinguish full arithmetic work, number of examples, rounds, feasible policy checks and construction time. Use three rotations. Check all small outcomes independently using complete finite enumeration. Example methods are capped at the number of complete hidden assignments with one additional verification round. No timeouts for the finite tables.

## B · Can a single new question replace a tree?

On the same bank and separately on large hidden instances, allow one parity of the readings. Minimise worst-case number of questions in {0,1,more needed or impossible}. Do not claim minimum weight. Compare literal parity enumeration on small cases, incremental synthesis from individual failed assignments, and direct symbolic linear algebra over failing subspaces. Try each pair of leaf answers in a common order. Check outputs on the original specification. A failure of the one-parity class alone says nothing about an unrestricted plan. Check negative certificates by independent linear inconsistencies. Include a conventional exact bit-parallel scan over the small collapsed table. Evaluate the price in raw readings as well as parity questions. Count all cases, never only successes.

The larger bank uses 64 parameters and 24 readings. No full truth table or brute scan there. Cap incremental synthesis at 512 rejected plans per task, preserving any abstention. Direct elimination has a finite limit given by the number of resources, rules and answer pairs. Positive outputs are checked by separate algebra. Report large bank results separately from small. No human experiment, neural work or V65 restart. Olympiad transfer was completed at V71.
