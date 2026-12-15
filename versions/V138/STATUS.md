# V138 · Rolling experiment opportunities and learned reservation

15 December 2026. Standalone checkpoint derived from V137.
Previous status: runs/v138_development/V137_STATUS.md. No new logical
rule, no alteration to original numeric encodings, no default solver switch.

## Implementation

- At actual scheduler pops 2..24, examine up to six eligible distinct
  pending-goal decision sites. Compare all distinct resolved alternatives
  using shared-meta transmission incidences and rigid fact/output support
  upper bounds; retain V137's alternative and one best distinct structural
  alternative. Record all feature checks and number of alternatives
  considered. These are bounded structural heuristics, not actual
  unification, entropy, or admissible proof-work bounds.
- Offline diagnostic observes the incumbent's actual trajectory without
  intervention. At each sampled site independently fork fixed and
  adaptive pilots for each retained alternative. Verify prefix isolation,
  branch resource counts and original-context proof; compare completed
  equal work/information proof outcomes to incumbent total probes,
  prefix charged once. Diagnostic has independent branch budgets; all
  pilot continuation costs are charged as offline acquisition.
- A learned gate admits only strictly positive worst observed gains across
  at least two distinct winning original training contexts, no losses,
  ties (worst gain positive), incomparable outcomes or negative-control
  proofs. The ordinary finite minimum and existential witness rank
  admitted alternatives by worst measured gain, then maximum observed
  total cost and structural rank. Unadmitted sites defer, rather than
  globally closing the opportunity. Maximum two purchases; caps allocated
  from and charged against one original search envelope. Adopt an
  independently checked completed bundle immediately, otherwise charge
  the pilot and resume incumbent. No future frontier access or global
  best-site guarantee.
- Adaptive horizon checks every six completed expansions for lower
  minimum pending count among new accepted states or additional checked
  archive nodes. Hard original V137 pilot quota remains; no restart or
  second prefix replay. Stop on flat proxy, not proof impossibility.
  This can prematurely stop useful branches.
- Optional reuse imports only a strictly verified original-context
  primitive DAG suffix, at exact original register identities, after
  charging the pilot. Each imported step is checked again by original
  append. No speculative bindings, cache, call record, unavailable
  assumption or queue transfer. Copied nodes conservatively charged
  twice (pilot derivation and incumbent import); imported primitives do
  not create a new inference rule. Branch report and original prefix
  equality checked, exact replay verifies observational metadata.
- Separate reservation extension: for each static structural problem
  context and candidate observed site ordinal, apply the learned fixed
  gate and require positive equal-cost gain on all training examples of
  that context with >=2 distinct sources. Ordinary minimum/witness
  selects maximum worst observed gain, then lower maximum total cost,
  then earliest ordinal. At runtime defer until the learned ordinal
  (zero-based); after that use ordinary rolling gate. Unknown classes
  retain learned_fixed. This is a trained ordinal prior, not access to
  future events, globally optimal experiment scheduling or learned
  feature invention.

## Primary frozen study

Fixture frozen before primary implementation; 24 train (18 positive,
6 negative), 12 validation (9/3), 29 transfer (23/6), exposed structural
families with disjoint context symbols. Four new joint/guard families
in training and two new additional transfer families. 124 observed
sites, 84 with two alternatives; 208 fixed and 208 adaptive pilots.
Offline acquisition 39,994 probes including 32,616 continuation probes.
Fixed: 16 wins / 78 losses / 28 ties / 86 incomparable; 10 wins at later
sites. Adaptive: 8 / 54 / 26 / 120; 6 later wins, 112 stalled early stops.
Adaptive diagnostic continuation probes 13,196 vs fixed 19,420, but
34 fewer comparable completed outcomes. Eight fixed, four adaptive
routes admitted. No incomplete pilot contributed new primitive nodes
in the primary study.

| Mode | Validation positive probes | Transfer positive probes | Transfer objective probes | Experiments / later |
|---|---:|---:|---:|---:|
| skip | 804 | 2759 | 15815 | 0/0 |
| v137 | 799 | 2749 | 15805 | 2/0 |
| screen_fixed | 827 | 2813 | 15869 | 15/9 |
| screen_adaptive | 1122 | 3403 | 16459 | 19/13 |
| screen_reuse | 1122 | 3403 | 16459 | 19/13 |
| learned_fixed (selected) | 780 | 2711 | 15767 | 6/0 |
| learned_adaptive | 789 | 2729 | 15785 | 4/2 |
| learned_reuse | 789 | 2729 | 15785 | 4/2 |

All modes cover 9/9 validation and 23/23 transfer positives, 3 and 6
negative controls unresolved respectively, no unexpected proofs. Checked
work/information totals 114/29 validation, 290/74 transfer. Selected
learned_fixed saves 48 vs skip and 38 vs V137, but greedily buys at first
site on all six positive adoptions. Adaptive learned policy waits until
pop 4 for delayed_guard (133 -> 123 vs greedy 130) but misses other wins.
Unaided structural screening and adaptive stopping can be costly.

## Post-primary reservation extension (separate frozen amendment)

After observing primary greedy behavior, fixed new validation RV and
transfer RT/RU plus eight extra variants (three newly constructed).
Only primary training diagnostics/fixed routes used for reservation fit;
no primary validation or transfer outcomes used to fit ordinal table.
Two structural contexts learned plans (ordinal 0, worst gain 16;
ordinal 2, worst gain 10). This is exposed follow-up evidence, not
independent preregistration. Validation 12 tasks (9/3), transfer 32
(25/7), all modes cover 24/25 transfer positive; distributed_guard remains
budget-open, not a refutation. All seven negative controls budget-open,
no unexpected proof. Transfer proof work/information 306/78.

| Mode | Validation positive probes | Transfer positive probes | Transfer objective probes | Experiments / later |
|---|---:|---:|---:|---:|
| skip | 804 | 3953 | 20301 | 0/0 |
| v137 | 799 | 3943 | 20291 | 2/0 |
| learned_fixed | 780 | 3902 | 20250 | 9/1 |
| reserved_fixed (selected) | 773 | 3881 | 20229 | 9/5 |

Reserved fixed saves 72 vs skip, 62 vs V137 and 21 vs greedy fixed,
with identical checked costs/coverage. 7 adopters, 2 charged fallbacks,
5 later purchases (including negative controls). Two delayed_guard
and novel waiting_guard contexts improve 7 probes each vs greedy gate.
The negative-control actual-probe reduction cannot earn objective credit
when budget-open. Primary selection remains frozen; distinct extension
policy exported. Explicit runner, not the default Agenda/Grammar.

## Partial progress engineering controls

Separately labelled forced routes (not learned or selection data).
Positive joint direct-chain problem with pilot expansion quota 1:
skip 58 probes; charged failed pilot then discard 79; charged pilot
and verified import 65 (three primitive steps), same proof costs
(2 steps, work 8, information 5). Reuse avoids 14 probes compared with
discard; still 7 more than not buying a pilot. Negative forced control
imports one checked primitive step and cannot prove the joint targets
(skip 4, discard 14, reuse 14). Primary/extension evidence does not
demonstrate learned profitable partial reuse.

## Exploratory computation timing

Six fixed engineering tasks, three rotated-order repeats per mode; sum
of median per-task process CPU and elapsed time (including runner,
screen, copy, checker and optimizer but not independent external
replay). Not used for fit or selection. Concurrent load may differ.
Results:
- skip 449.5 ms CPU, 1608 probes
- V137 484.5 ms CPU, 1603 probes
- learned_fixed 491.5 ms CPU, 1584 probes
- reserved_fixed 533.8 ms CPU, 1577 probes

Reserved acquisition reduces measured probes but costs approximately
19% more CPU than skip and 10% more than V137 on this small timing
control. Therefore no claim of total computational speedup. Training
cost also not amortized. Major remaining priority is efficient cheap
observation and acquisition using total cost, rather than probe count
alone.

## Verification

259 unit tests (247 inherited, 12 new) passed. All archived V125–V137
studies independently replayed, including V137's 481 report occurrences.
V138 deterministic replay verified 24 training tasks, 416 diagnostic
pilots, 96 validation and 232 transfer policy executions, two forced
partial controls, plus 48 reservation validation and 128 reservation
transfer runs. 1,022 checked report occurrences (including duplicate
selected/original report references) and 118 negative study runs
without an unexpected proof.
Numerical 2s composed-V136-grammar regression: 48 done / 10 timeout /
2 errors; all 48 commonly completed values agree with V137. C11 cap4
changes from done to timeout with identical partial 4; O07 cap4 timed-out
partial differs. No claim of numerical timing improvement.
Replay logs in runs/v138_development.

From extracted versions/V138:

```sh
PYTHONPATH=.:tests python -m unittest discover -s tests
PYTHONPATH=.:tests python tests/opportunity_experiment.py
PYTHONPATH=.:tests python tests/opportunity_controls.py
PYTHONPATH=.:tests python tests/reservation_experiment.py
PYTHONPATH=.:tests python tests/replay_opportunity_experiment.py
PYTHONPATH=.:tests python tests/time_opportunities.py
PSOLVE_GUIDED_GRAMMAR="$PWD/runs/v136_development/composed_grammar.json" PYTHONPATH=. python tests/small_regression.py
sha256sum -c runs/v138_development/FROZEN_SHA256.txt
```

## Next

Make acquisition account for actual total computation. Profile repeated
screening, exact snapshot serialization, copied mutable frontier and
proof replay; develop persistent/incremental state and cached structural
features with strict invalidation, then compare end-to-end CPU and
memory. Learn more discriminative progress estimates and a budgeted
sequence of experiment decisions (not just a context ordinal). Expand
to action-order and multi-goal plan interventions, learn when checked
partial knowledge is valuable, and exercise more independent
structurally diverse problems. Integrate only after cost is shown
beneficial. Existing proof kernel remains unchanged.
