# V177 protocol
A frozen, bounded mathematical-English grammar plus composition-program search.
No LLM, manual encoding or problem hints provided during end-to-end tests.
Controlled mathematical statements deliberately use supported grammar, so not a
general natural-language benchmark. Fresh free-form prose is tested unchanged.
All original V176 human statements (80) also tested as-is; formal regression uses
their old .py counterparts separately. New statement cohorts both full and
restricted search at 10s, original statement and formal at 6s. No reference
file in child working directory; each child sees raw input and copied engine.
Three concurrent workers; wall times affected by load/CPU sharing. Child paths
contain only problem.txt/.py, no case ID. Frozen source before authoring fresh
statement cohort, no engine changes after freeze for measured run.
Restricted search mode disables V176 residual/additive composition EXECUTION
and legacy fallback; imports their factor/aggregate compilers only. New generic
scan/group/reduce interpreter, register theory, order generators and proof
schemas are supplied. Selection of register interfaces and scan order is
searched, not arbitrary control-flow/recursion invention. Direct exhaustive,
proved modular quotient, greedy clique/packing, recursive ordered witness
orchestration are supplied mechanisms; report separately, not counted as
invented state programs. V176 legacy retained in full mode. Replay deterministic
implementation plus independent reference checks, not independent verifier
implementation. All failures counted, including parser rejection.
