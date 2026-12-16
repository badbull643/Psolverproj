# V190 frozen experiment

Goal G1 (general proof-producing engine), not Qwen. Development used all
164 V189 general cases and their outcomes. Freeze code, tests and this
protocol before authoring 10 additional literal tasks. The inherited
suite is regression; the fresh suite is same-author, not independent.

Primary arms: V189 empty materialization library (the recommended
untrained V189 configuration), V190 agenda with verified subproof
reuse. All 174 general tasks, same inherited nominal caps, new cap
300000, 6-second internal wall limits, 10-second hard subprocess
watchdog. Four concurrent cold subprocesses; solver receives only
literal task, code and inherited V187 template catalogue. No answer
files or benchmarking histories. Separate 12 legacy construction
compatibility tasks (not a new V190 construction comparison).

Ablation: V190 without search-obligation deduplication on all 10 fresh
cases and the nine V189-unresolved inherited cases. Checker memoization
remains enabled; only search exact obligation lookup is disabled.
This is not an ablation of every new rule or of cooperative scheduling.

Scoring: check exact reference values and replay every accepted proof
from a clean checker without a search memo. V189 inherited reference
answers copied from its published data. New references use separate
mathematical reasoning, brute force or separate dynamic programs.
Failures remain visible; do not tune after freeze without documenting
and repeating. Report actual CPU/wall, paid counts, wrong answers,
replay errors, subprocess failures, gains/losses, continuation/resumption
and exact subproof reuse. Work units remain coarse and not precisely
comparable across versions. No automatic default promotion.
