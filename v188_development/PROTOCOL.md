# V188 experimental protocol

G1 only, no Qwen. Freeze source, tests and protocol before new authored
cases. Development used inherited exposed examples and some previously
published results/cases, plus synthetic unit cases; inherited evaluation
is regression, not blinded. Fresh cases are authored after freeze by
the same researcher, so are held-out-by-design, not independently blind.

Use all 132 V187 general tasks and 16 newly authored general tasks.
Rerun all three arms: V187 with its frozen templates, V188 empty new
catalogue, V188 learned new catalogue. Same nominal caps from old jobs,
300000 on fresh, 6 seconds, isolated cold processes, hard watchdog,
same V187 catalogue in all arms. V188 total includes proposal,
verification and explicit retained fallback; new paid units are not
identical to old. Keep 12 historical design compatibility tasks separately.
Train new relative cover patterns on all 48 inherited exposed general
cases only, no references. Admit patterns recorded from exact local
cover construction even when global search did not finish; require at
least two distinct origins; rank by number of origins, then observations,
then lexical order. Freeze catalogue before primary runs. Expose
both solved and unsolved outcomes. Do not promote by selective fresh
cases. Reference scoring and certificate replay after primary; reference
truth not copied into solver directory. Report per-cohort, per-route,
ablation and failure accounting. Correct/refreeze/repeat if source bug
found, preserve superseded evidence. No default promotion without
broad evidence; no independent blind/general intelligence claim.
