# Held-out S4: results

## Score: 0 out of 1. No answer was found.

- **Problem:** M1 = HMMT Nov 2026 Guts 23 (the divisorful set of size 25).
- **Official answer:** 720. It was looked up after the run.
- **Engine:** V114, frozen and run unchanged.
- **Budget:** 600 seconds.

## What happened

| Stage | Time spent | Outcome |
|---|---|---|
| Direct evaluation | 392 s | ran 6 times; every run timed out |
| Full-size stage | 111 s | stopped at the end of its time windows |
| Small cases | 3.1 s | produced no data |
| Obligations, witnesses and constructions | 0 s | never fired |

No small case gave usable data. The engine's own report says so: "no small case with enough objects and more than one answer".

## Why it failed

The failure is structural, not a matter of time:

1. The problem asks for a **minimum over unbounded integers**.
2. Inside that minimum there is an **exists over subsets of unbounded integers**.
3. Shrinking the set size k does not make the inner search finite. Even at k = 2, the engine cannot decide whether some
   divisorful set contains n.
4. As a result, the small-case sequence (the value for k = 1, 2, 3, …) never existed.

Pattern-finding, witnesses, obligations and constructions all start from that sequence or from valid instances, so
none of them had anything to work with.

## What the engine would need (from the official solution, paraphrased)

- **The characterization:** a set is divisorful exactly when, for every prime p, the largest exponent of p in the set
  is at most twice the smallest.
- **The construction:** the divisors of a number n can be scaled into such a set. That gives at most τ(n) elements,
  and every count up to τ(n) is reachable.
- **The reduction:** the problem becomes finding the least n with at least 25 divisors, which is 720.

These steps are:

- **a per-prime (valuation) decomposition**, which is an abstraction step, in the same family as the Separate and
  Abstract verbs; and
- **a bound for an unbounded existential**: if a witness set exists, one exists whose elements are at most some
  function of n.

V114 has neither as a general mechanism.

## Lessons (for the §2d step)

- **A1. Bounding an unbounded existential.** The engine should look for a bound on witnesses: search small cases with
  an increasing cap, and record the cap at which the answer stops changing. It should be honest that this is evidence,
  not proof, unless a certificate is found. This is a general obligation: "make the inner search finite". It belongs
  in the obligations table, and it is a natural first target for the self-application machinery.
- **A2. Valuation or coordinate decomposition** for divisibility constraints. This is the multiplicative counterpart
  of counting by parts.
- **A3. Allocation.** When every task predicts zero gain, the scheduler still spent 392 s on direct evaluation. That
  time should have gone to making the small cases computable.

## Limits / not implemented

- Only one problem was run, so this says nothing about a success rate.
- The lessons above are inferred after seeing the official solution. Any fix built from them must be judged on
  problems other than M1, because M1 is now a development problem.
