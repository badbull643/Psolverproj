# V191 experiment — frozen discovery calculus

G1 only. Development uses all 174 V190 general cases, which are now
regression. Freeze source/tests, typed rule registry, training procedure
and training inputs before the training run. Train on 48 exposed
regression jobs and eight small curriculum tasks, authored to exercise
the grammar; never read reference answers for admission. For each
eligible typed starting obligation, synthesize a compositional program,
validate via policy-free replay under the shared nominal cap, generalize
by erasing all concrete arguments and keep only typed rule sequence
and relative layout-expression family. Admit one or more checked
origins; no claim of statistical validity from a single origin.
Recheck every new instantiation. Freeze the library and records before
authoring 10 fresh evaluation literals.

Primary arms: V190 baseline with its normal empty V191 library (the
previous agenda), V191 empty method library (inference grammar
search), V191 frozen learned method library. 184 general tasks ×
three arms, 12 legacy construction compatibility separately.
Same inherited nominal work caps; new 300000; six-second internal wall
budget, 10-second hard watchdog, four concurrent cold subprocesses.
The isolated solver receives literal input, code, V187 template
catalogue and only the learned arm receives the frozen library.
No reference answers, training tasks or prior proof outputs copied
into solver cwd. Report actual CPU and wall along with coarse work
meter (not identical units across versions).

Primary scoring independently compares reference answers and replays
certificates from clean checker. Inherited references copied from
V190; new references independently computed, no solver imports. Check
learned invocations against frozen library. Report all unresolved,
regressions, incorrect claims, replay errors, process failures,
composition steps, exact method invocations and training overlap.
V191 empty vs learned isolates the effect of learned method proposals,
not the whole inference grammar. Fresh tasks same-author after freeze,
not an independently blind test. No tuning after freeze unless
explicitly recorded and repeated; no default promotion.
