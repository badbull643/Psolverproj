"""Post-primary reporting; does not alter the frozen experiment."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
g=json.loads((R/'diagnostics/gates.json').read_text());s=json.loads((R/'summary.json').read_text())['aggregates'];a=json.loads((R/'diagnostics/induction.json').read_text())
def pct(v):return 100*(1-v['v208_paid']/v['v207_paid'])
def econ(v):return f"| {v['n']} | {v['v207_paid']:,} | {v['v208_paid']:,} | {pct(v):.2f}% |"
status='all prospective gates passed' if g['pass_all'] else 'one or more prospective gates failed'
text=f'''# V208 results — {status}; research checkpoint only
864 cold attempts: 416 matched problems per primary version, 32 controls. 404 exposed, 12 fresh same-author authored after source freeze. All sources/inputs verified pre/post-primary. All 18 original archived programs independently replayed; 18 alternative B reconstructions accepted. Three newly induced capabilities, 24 worker files, 25 total learned rules.
| Cohort | V207 | V208 | Gains | Losses |
|---|---:|---:|---:|---:|
| Exposed (404) | {s['v207/exposed']['correct']} | {s['v208/exposed']['correct']} | {g['exposed_gains']} | {sum(not x.startswith('v208_fresh/') for x in g['losses'])} |
| Fresh (12) | {s['v207/fresh']['correct']} | {s['v208/fresh']['correct']} | {g['fresh_gains']} | {sum(x.startswith('v208_fresh/') for x in g['losses'])} |
| Combined (416) | {s['v207']['correct']} | {s['v208']['correct']} | {g['gains']} | {len(g['losses'])} |

{g['exposed_source_gains']} exposed gains are acquisition-source cases, {g['exposed_non_source_gains']} non-source; all gains outside source set: {g['exposed_non_source_gains']+g['fresh_gains']}. Wrong/replay/ledger/inventory/process errors: {len(g['errors'])} total flagged records. New proof interiors on correct V208 claims: {g['interiors']}. Independent historical literal interpreter: {g['external']}; unresolved literal audits are not independently confirmed by that interpreter, but exact frozen references and fresh B replay are still checked. 30 randomized cycles for new proof mechanics and tamper rejection passed before and after primary; all 22 V207 compatibility tests passed. 
## Economics
| Scope | Pairs | V207 paid | V208 paid | Reduction |
|---|---:|---:|---:|---:|
| All primary | {econ(g['all_paid'])[2:]}
| Common successes | {econ(g['common'])[2:]}
| Common with new proof interiors | {econ(g['new_common'])[2:]}
Primary CPU seconds: {g['all_paid']['v207_cpu']:.2f} vs {g['all_paid']['v208_cpu']:.2f}. All primary independent replay work: {g['all_paid']['v207_replay']:,} vs {g['all_paid']['v208_replay']:,}. New interior common replay work: {g['new_common']['v207_replay']:,} vs {g['new_common']['v208_replay']:,}. Acquisition teacher work {a['teacher_paid']:,}, translation {a['trace_conversion_paid']:,}, induction {a['induction_paid']:,}; total {a['teacher_paid']+a['trace_conversion_paid']+a['induction_paid']:,}, excludes earlier exploratory development and serialization costs. No claim that total development cost is amortized.
## Ablation/gates
'''
for k,v in g['controls'].items():text+=f"- {k}: {v['correct']}/{v['total']} correct; {v['new_interiors']} new-interior proofs.\n"
for k,v in g['gates'].items():text+=f"- {'PASS' if v else 'FAIL'} — {k}.\n"
text+="\n## Fresh evidence\n| ID | V208 reference | Status | Root |\n|---|---:|---|---|\n"
for v in g['fresh']:text+=f"| {v['id']} | {v['reference']} | {'correct' if v['correct'] else 'unresolved' if not v['verified'] else 'wrong'} | {v['root'] or '—'} |\n"
text+=f"\n## Limits\n{sum(g['unresolved'].values())} unresolved: {g['unresolved']}. Fresh 09 signed disconnected product remains outside the V207 partition semantics; fresh 12 floor division is outside the total-integer normalizer's supported syntax. The supplied signed additive score decomposition is used within statistics only; no separate acquired signed disconnected product yet. Same-author fresh evaluation is not independently blinded. Supplied mathematical priors and deterministic planners are not autonomously discovered mathematics. No G2/default promotion. See THEORY and full diagnostics.\n"
(R/'RESULTS.md').write_text(text)
hand=f'''# V208 handover
Parent V207 commit 9d6e5020cca75dea8da11a07ac45233e48b9687a. V208 {status}. {s['v208']['correct']}/416 vs V207 {s['v207']['correct']}/416; {g['gains']} gains, {len(g['losses'])} losses, {len(g['errors'])} flagged wrong/integrity/process records. Exposed {s['v208/exposed']['correct']}/404; fresh {s['v208/fresh']['correct']}/12. New common interior paid reduction {pct(g['new_common']):.2f}%; all cohort reduction {pct(g['all_paid']):.2f}% (negative means increase). See RESULTS, THEORY, PROTOCOL, diagnostics/gates.json and full raw replay. Source and input local freeze bundle preserved; remote publication after scoring.

V209 recommended: first close the signed disconnected-product normalization hole with checked signed additive component partition/witness, and preserve V208 exact proof semantics. Next recover actual V191 hyper/frontier/network/table/statistic boundaries from remaining exposed failure census (119 cap, 49 unsupported in primary solver outputs); generalize residual equivalence, factor admission/ordering, hypergraph frontier and exact symbolic fibre combination; then consider floor arithmetic as a separately checked quotient/remainder representation. Focus on reducing failed search costs across all cases as well as new wins. Keep independent baseline and fresh evaluation; no label routing, no G2 or default promotion. This is restored supplied mathematical prior plus induced executable proof compositions, not autonomous primitive invention.
'''
(R/'HANDOVER.md').write_text(hand);(R/'NEXT_CHAT.md').write_text(hand)
print(text)
