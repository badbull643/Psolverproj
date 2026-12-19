# PSolver integrated engine • CP103

**[Start here for the full engine](START_HERE.md)** on branch `psolver-cp86-information`. Run [full_engine.py](full_engine.py) for CP90–102 working together. The [portable ZIP](CP103/PSolver.zip) includes the runnable source, learned models, experiment reports and three resumable checkpoints. The older research notes follow.

---

# The Shape of a Problem

A research programme on **the shape of a problem**: how a task's structure, interactions, representation, available information and cost model govern the work needed to solve it. The current thesis (V63–V76) is that when a solver's operations provably cannot settle a problem, the certified reason for the failure says what to build next, cheaply enough to be worth it.

This repository holds the whole record, from the N-series interface work (10 December 2026) to V103 and the BMO1 2026/27 olympiad test (13 December 2026). It used to be a chain of zip files, each containing the previous one. Here **each save point is one commit**, tagged and dated with its own file times.

## Start here

0. [`CHARTER.md`](CHARTER.md): **what the project is trying to do from V104 on.** Set by Daniel; read it first, and check every new step against it.
1. [`RESEARCH_STRATEGY_GUIDE.md`](RESEARCH_STRATEGY_GUIDE.md): the durable guide, unchanged since N147 (SHA-256 `b868ce2f…`, checked by `tools/verify.py`).
2. [`docs/NEW_CHAT_HANDOVER.md`](docs/NEW_CHAT_HANDOVER.md): where the project stands, what is supported and what is negative, and the proposed V104.
3. [`docs/VERSIONS.md`](docs/VERSIONS.md): every save point with its date, title and folder.

`docs/START_HERE.md` and `docs/MASTER_HANDOVER.md` are the last zip-era copies. Where they mention `Archive/*.zip`, read "the git history".

## Layout

| Path | Contents |
|---|---|
| `RESEARCH_STRATEGY_GUIDE.md` | The strategy guide, at the root as the guide itself asks |
| `docs/` | The current hand-over, research direction, master handover, and the save point index |
| `versions/<label>/` | One folder per save point (`N01`–`N12`, `V002` … `V103`, plus `_results`, `_proof`, `_master` and similar). Checkpoint contents are unchanged. |
| `versions/<label>/handover/` | Files the continuation or master wrapper of that save point added (handover notes, manifests) that are not already elsewhere |
| `engines/` | Current code of the three engines: `unified_engine_V94_V95` (needs numpy, OR-Tools), `law_engine_V103` (numpy, scipy ≥ 1.8, sympy), `olympiad_engine` (standard library, frozen) |
| `olympiad/BMO1_2026_27/` | The BMO1 2026/27 test: frozen P1 attempt, result, engine run on P2–P6, replay |
| `tools/verify.py` | Checks the repository against the archive it came from |
| `tools/original_manifest.tsv.gz` | All 7,821 members of the 221 nested zips: SHA-256, size, time, and where it went |
| `tools/build/` | The scripts that rebuilt this repository from `Shape_of_a_Problem_NewChat_Master.zip` |

## Working with the history

    git log --oneline                 # 133 save points, oldest at the bottom
    git show V076 --stat              # what V76 added
    git checkout V076                 # the project as it stood at V76 (git switch main to return)
    git diff V102 V103 --stat         # what changed between two save points

Tags are the folder labels, for example `V030`, `V049_results`, `V096b`, `V103_handover`.

## What changed from the zip chain

- **Nested archives are gone.** Each save point's `Archive/…zip` of the previous save point is replaced by the previous commit. Other nested zips (Qwen run kits, blind-grading packs, result packs) are unpacked in place, at the save point where they first appeared.
- **Duplicates are stored once.** A checkpoint is always kept complete, including inherited copies. A wrapper's file is skipped when its exact content is already in the tree.
- **Ten files over 5 MB are gzipped** (raw JSON logs and inputs), with `.gz` added to the name.
- **Nothing else is altered.** `tools/verify.py` confirms that all 7,537 archived files (4,578 distinct) are in `HEAD` byte for byte. The other 284 archive members were nested zips. `.gitattributes` turns off line-ending conversion, so checkouts on Windows stay identical too.
- **Old integrity files refer to the zip layout.** Each version's `SHA256SUMS.txt` and `verify_save.py` list `Archive/*.zip` entries that are now history, so they will report those as missing. Use `tools/verify.py` instead. Replay scripts inside version folders are as archived and were not re-run in this layout.

## Verify

    python tools/verify.py              # every archived file present, byte for byte; guide unchanged
    python tools/verify.py --history    # also: every save point tag exists and holds its folder
    python tools/verify.py --replay     # also: re-run the BMO1 olympiad replay (standard library, under a minute)

## Conventions for new work

These carry over from the hand-over (§6):

- **A new save point is a folder, a commit and a tag:** `versions/V104/`, one commit titled `V104: <question>`, tag `V104`.
- **Freeze before evaluating.** Commit the protocol and code first, and record the commit hash in the report. Preserve negative results. Keep exposed cases separate from blind ones.
- **Every report ends with a complete NOT IMPLEMENTED list**, and says plainly what the engine did by itself and what a human or model supplied.
- **Keep tests to about 10 minutes.**
- **Keep `RESEARCH_STRATEGY_GUIDE.md` unchanged.** Only append to `docs/RESEARCH_DIRECTION.md` and `docs/MASTER_HANDOVER.md`.
- **Run `python tools/verify.py` before pushing.**

## Credits

The research is Daniel's, developed in conversations with AI assistants. Where archived records mention "the collaborator" or "Daniel's collaborator", that is Daniel too. His ideas, to credit in every report, are:
- the necessary-information idea;
- elementary operations;
- divisibility as the motivating example;
- certified failures ruling out whole operation families;
- applying the framework to itself;
- abstractions at higher levels, treated as objects;
- every operation always available;
- naming discovered objects as typed definitions.

**Not included:** the complete N176 save point and earlier N-series archives were already unavailable. The surviving N-series sources (N100, N129, N179–N223) are in `versions/N01_quantitative_interface_research/`. Two files that the strategy guide cites, `continuation/N154_certificates/OLYMPIAD_TRANSFER.md` and the `N154E2` folder, are not in any archive.

## Current checkpoint — V162 (15 December 2026)

The [V116–V162 retrospective source import](docs/V116_V162_IMPORT.md)
adds 48 ordered checkpoints while preserving the pre-existing repository.
The current engine is [V162](engines/psolve_V162/), with its full source
snapshot and [status report](versions/V162/STATUS.md) under
`versions/V162/`. The original complete archives remain separate; the
current repository includes a compressed subset sufficient for the regression
suite and challenge verification. From `versions/V162`:

    python fixtures/restore_regression_data.py
    PYTHONPATH=.:tests python -m unittest discover -s tests -p 'test_*.py'
    PYTHONPATH=.:tests python tests/v162_verify.py

V162's original development worktree passed 473 tests. See the status
report for costs, controls and autonomy limitations. The source-import commits
are retrospective, not historical pre-test freeze commits.

## Opt-in research checkpoint — V163 (15 December 2026)

[V163](versions/V163/STATUS.md) reconstructs an internal evidence-choice procedure from finite observed preferences using ordinary T. Its acquired two-component exact-rational rule matched V162's 69 encountered choices on exposed development transfers, with a recorded rounding divergence and no bound or work-proxy improvement. It is not a blind or G2 result. The V162 source and historical record remain intact. See the [frozen protocol](versions/V163/V163_PROTOCOL.md), [summary](versions/V163/runs/v163_development/summary.json), and [replay instructions](versions/V163/STATUS.md). The full V163 raw run is in `versions/V163/runs/v163_development.tar.gz`. Full inherited archive verification and regression replay remain required before merging this opt-in checkpoint.

## Opt-in research checkpoint — V164 (15 December 2026)

[V164](versions/V164/STATUS.md) learns a decision rule from actual checked counterfactual continuations rather than teacher labels. It charges 17 full training runs (14 interventions), 18 strict outcome preferences and seven ties, fits a named rule among 6400 symbolic candidates, then tests the frozen policy. Results are **negative overall**: equal or better bounds/work in several cases, but grid7 regresses and source acquisition defers. The acquired rule depends on arbitrary numeric action IDs; an exact relabeling diagnostic demonstrates the defect. See [protocol](versions/V164/V164_PROTOCOL.md), [summary](versions/V164/runs/v164_development/summary.json), [replay audit](versions/V164/runs/v164_development/replay_summary.json) and raw `versions/V164/runs/v164_development.tar.gz`. The next direction is nominal typed objects and renaming-equivariant reasoning policies. No blind/G2 or universal improvement claim. Full inherited verification remains required before merge.

## Opt-in research checkpoint — V165 (15 December 2026)

[V165](versions/V165/STATUS.md) restricts learned preferences to nominally invariant scalar expressions, using V164's checked outcome observations. 32 of 80 components are rejected, 2304 typed compositions evaluated, and a named semantic minimizer-set policy passes 58 relabeling transformations. The controller retains explicit non-invariant single dispatch among ties. Grid7 exact solution recovered, Cap3 regresses and source cap2 still defers; 135 selected tests pass. **Information-invariance repaired, overall solver improvement not established.** See [protocol](versions/V165/V165_PROTOCOL.md), [summary](versions/V165/runs/v165_development/summary.json), [audit](versions/V165/runs/v165_development/replay_summary.json), and raw `versions/V165/runs/v165_development.tar.gz`. No blind/G2 result. Full historical verification remains required before merge.

## Opt-in research checkpoint — V166 (15 December 2026)

[V166](versions/V166/STATUS.md) learns typed preferences within supplied operation contexts and marks unsupported role-pair comparisons. Reuses 18 root labels, acquires 10 new strict source/local labels through 13 new runs. Source grid4 and cap3 certificates recovered versus V165, matching V163. Other transfer results mixed; added coverage gate and ungated contextual control dispatch identically on 13 cases. 141 selected tests passed, 61 certificates and 518 decision records audited, all 13 acquisition runs reproduced. [Protocol](versions/V166/V166_PROTOCOL.md), [replay audit counts](versions/V166/runs/v166_development/replay_summary.json), [named policy](versions/V166/runs/v166_development/frozen_policy.json). Complete raw archive included at `versions/V166/runs/v166_development.tar.gz` after user approval. No blind/G2 claim, full historical verification required before merge.

## Opt-in research checkpoint — V167 (15 December 2026)

[V167](versions/V167/STATUS.md) synthesizes a named quantitative state threshold over real measured root decisions. 25 strict training labels from 36 runs, 116 predicates, 71 eligible; discovered split improves strict training fit but merely partitions observed problem cohorts and never switches within a task. Same-data uniform policy matches all eight transfer intervals at lower paid work, and extra-budget V166 matches or tightens every interval at lower aggregate acquisition+solve proxy. Fresh measured contrast scores tie. 147 selected tests, 85 certificates, 1,314 decision records, 110 recoding trials checked. [Protocol](versions/V167/V167_PROTOCOL.md), [named policy](versions/V167/runs/v167_development/frozen_policy.json), [replay audit](versions/V167/runs/v167_development/replay_summary.json). Complete V167 raw archive included with explicit user approval at `versions/V167/runs/v167_development.tar.gz`; complete V166 raw archive included. No blind/G2 result or merge; full historical verification outstanding.

## Opt-in research checkpoint — V168 (15 December 2026)

[V168](versions/V168/STATUS.md) rejects dimensionally inconsistent action scores and discovers a within-trajectory state switch supported by three training problems. Independent validation improves measured ordering but only one case crosses, so the preregistered gate rejects deployment. The diagnostic candidate slightly regresses live; deployed uniform equals V166, and extra-budget V166 tightens six of seven intervals at lower total paid proxy. 153 selected tests, 101 certificates, 1,890 decisions, 59 exact measured reruns and 99 recoding/scaling trials checked. See [frozen protocol](versions/V168/V168_PROTOCOL.md), [validation gate](versions/V168/runs/v168_development/validation_gate.json), [summary](versions/V168/runs/v168_development/summary.json), [replay audit](versions/V168/runs/v168_development/replay_summary.json). Complete raw archive included with explicit user approval at `versions/V168/runs/v168_development.tar.gz`. First pre-outcome harness failure preserved and refrozen. No blind/G2 or overall improvement claim; full historical verification outstanding before merge.

## Opt-in research checkpoint — V169 (15 December 2026)

[V169](versions/V169/STATUS.md) purchases counterfactual measurements only for differing semantic minimizer sets and actual dispatch over the two fixed V168 names. Across six fresh acquisition problems and 66 menus, no disagreements or crossing trajectories; provisional gap only 1–7, conditional branch requires >=10. Target abstains at 886,354 paid; band consumes 3,008,391 for 6 strict and 2 tied irrelevant-to-comparison labels. Both unchanged V168 gates reject. At matched allocated acquisition+solve budgets, direct V166 improves checked intervals and costs less for both controls. 159 selected tests, 60 certificates, 944 decisions, 24 exact measurement reruns audited. See [protocol](versions/V169/V169_PROTOCOL.md), [summary](versions/V169/runs/v169_development/summary.json), [audit](versions/V169/runs/v169_development/replay_summary.json). Complete V169 raw archive included with explicit user approval at `versions/V169/runs/v169_development.tar.gz`; prior V167/V168 archives included. No candidate deployment, blind/G2 or solver improvement claim. Full historical verification outstanding before merge.

## Opt-in research checkpoint — V170 (15 December 2026)

[V170](versions/V170/STATUS.md) supplies a sound descendant packing envelope for operational reachability and a bounded exact V163 prefix probe. On eight fresh acquisition synthetics: three certified exclusion, three actual disagreement witnesses, two unresolved; complete references confirm definite results. Charged 97,604 vs full reference 1,217,409, with meta work separately reported; no claim of complete coverage or improved live solving. 166 selected tests, 24 mathematical certificates, 367 decisions, 1,916 frontier mask ceilings and all 24 exact probe/reference reruns audited. See [protocol](versions/V170/V170_PROTOCOL.md), [summary](versions/V170/runs/v170_development/summary.json), [audit](versions/V170/runs/v170_development/replay_summary.json). Full raw archive included with explicit user approval at `versions/V170/runs/v170_development.tar.gz`; V169 archive also published. No promotion/G2/blind result; full historical verification outstanding before merge.

## Opt-in research checkpoint — V171 (15 December 2026)

[V171](versions/V171/STATUS.md) derives checked interval obligations and exact independent-component proof composition with reused positional table names. Frozen 36 paired comparisons over 36/60/84 vertices and 64k/192k/576k budgets (plus 18 V163 controls): 25/36 exact vs 16/36, paid 3,095,890 vs 5,335,157; all gains on decomposable family (12/12 vs 3/12), random/connected unchanged. General offered-cover plans all unresolved. V166-vs-V163 gap reversal by scale is suggestive only. 90 certificates, 18 exact trajectory reruns, 172 scoped tests pass. See [protocol](versions/V171/V171_PROTOCOL.md), [summary](versions/V171/runs/v171_development/summary.json), [audit](versions/V171/runs/v171_development/replay_summary.json). No promotion, blind/G2 or complexity claim; full historical verification outstanding before merge.

Complete V171 raw experiment archive published with user approval at `versions/V171/runs/v171_development.tar.xz` (SHA-256 `fd9ce2d12909f04cf1518680cd7d82c4038a3194d68f1e2877b15811c099e6f2`; decompressed tar byte-for-byte identical to original gzip package). 

## Opt-in research checkpoint — V172 (15 December 2026)

[V172](versions/V172/STATUS.md) adds bounded checked separator-conditioned exact composition and explicit relabeling transport to existing local table workers. 207 runs (60 V171/V172 matched pairs, older-policy controls and relabeling/component ablations) at 48/84/120 vertices across 64k/192k/576k caps. Exact 39/60 vs 8/60; charged work 7,138,546 vs 13,505,132 including new discovery/structural checks, gap 230 vs 409, CPU 20.963 vs 57.229s. 31 strict gap gains, 20 ties, 9 regressions from failed route admission/fallback. First-seed permuted width3 graphs reuse 14 exact identities across 28/49/70 raw positional patterns. 207 certificates, 30 exact reruns, 179 scoped tests pass. See [protocol](versions/V172/V172_PROTOCOL.md), [summary](versions/V172/runs/v172_development/summary.json), [audit](versions/V172/runs/v172_development/replay_summary.json). [Complete raw archive in checksum-protected parts](versions/V172/runs/v172_archive_parts/README.md) uploaded with explicit user approval; reassembled SHA-256 `387146c6005c97db084b4f88bcc7ca1e6e4decda690f383eec83637b7aa7c15a`. No general promotion, blind/G2 or complexity claim; full historical verification outstanding before merge.


## Opt-in research checkpoint — V173 (15 December 2026)

[V173](versions/V173/STATUS.md) adds independently checked conditional partial intervals, selective active-branch proof acquisition and checked interval intersections with remaining-budget fallback. Frozen 204 runs, 72 V172/V173 matched pairs, 48/84/120 vertices, 64k/192k/576k horizons, 36 independent graph instances. Gap 370→322 (22 improved, 48 ties, 2 regressions), work 11,265,877→10,502,981, CPU 31.109→28.470s, exact 34→33; both regressions on 120-vertex permuted width3 at middle cap. External replay work proxy increased. 30 exact conditional routes skip 84 uncertain table identities; 15 partial certificates tighten same-run fallback. 204 certificates, 36 trajectory reruns, 188 scoped tests pass. [Protocol](versions/V173/V173_PROTOCOL.md), [summary](versions/V173/runs/v173_development/summary.json), [audit](versions/V173/runs/v173_development/replay_summary.json). [Complete raw archive in checksum-protected parts](versions/V173/runs/v173_archive_parts/README.md) uploaded with explicit user approval; reassembled SHA-256 `cdebe3c332deabce715af9205a70e85b3de132662206a835af6558275c8e95db`. Prospective source freeze `9b78cc7b720f349262dfe28cd5fcc0785982cd1d`. Not promoted, no blind/G2 or complexity claim, full historical verification outstanding before merge.


## Opt-in research checkpoint — V174 (15 December 2026)

[V174](versions/V174/STATUS.md) audits cross-domain generality on 48 fresh authored literal problems spanning 8 domains and 3 intended difficulties. Frozen source unchanged from V173; V171/V172/V173 general CLI shared, correct 28/27/28 of 48; V173 16/16 easy, 10/16 medium, 2/16 hard, 11 wrong objective/approximate answers, 8 abstentions, 1 shared candidate-selection crash. All 48 parsed and independently referenced; 10/48 admit existing cardinal maximum projection, each native controller 6/10 exact, all 30 intervals contain reference and all original witnesses/replays pass. Four native exact closures missed by general CLI; retrospective union 32/48 is not an achieved integrated result. No G2/blind/published problem claim or equal hard CPU budget. Next: checked route admission/evidence arbitration in the general core before additional isolated conditional optimisation. [Protocol](versions/V174/V174_PROTOCOL.md), [statements and literal encodings](versions/V174/cases), [summary](versions/V174/runs/v174_development/summary.json), [references](versions/V174/runs/v174_development/references.json), [complete user-approved archive in two checksum-protected parts](versions/V174/runs/v174_archive_parts/README.md), SHA-256 `2eeec0e2163f7a5b3022f5feae80f993415054ce11d615f2fc1c0c3edd53e4af`. No promotion/merge; full historical verification outstanding.


## Opt-in research checkpoint — V175 (15 December 2026)

V175 integrates the existing certified optimisation route into the general solver, with conservative evidence labels and replayable bounds. In 160 paired runs over 80 literal problems (48 exposed V174 cases and 32 fresh authored cases), correct exact answers under the same conservative criteria rose from 33/80 to 44/80; correct numerical values including tentative candidates rose from 40/80 to 54/80. All 21 emitted certificates replayed; two hard search-quality regressions remain. This is not a blind benchmark or a default-engine promotion.

- [V175 research report](versions/V175/STATUS.md)
- [Machine-readable results](versions/V175/runs/v175_development/summary.json)
- [Complete raw experiment archive and reconstruction instructions](versions/V175/runs/v175_archive_parts/README.md)
- [Frozen engine](engines/psolve_V175)

Archive SHA-256: `9b3a80af896fdedcf1ac13f81c298e300cc58159ec4ec685dcd002a4909454f9`.


## Opt-in research checkpoint — V176 (15 December 2026)

One general solver entry now composes finite residual-state counting, additive counting/optimisation, rational real decision witnesses, the inherited V175 certified cardinality route and resumable checked projection checkpoints. No new elementary term operators; supplied composition algorithms and guarded routing are new. In 160 paired six-second requested runs on 80 now-exposed problems, correct exact results rose from 42 to 55 (replayable exact 11 to 38), with observed CPU 234.1 to 152.2s. 14 old failures remained without exact answers at both 30s and 120s V175 requests; the integrated scale run certified a 128-variable count at a 30s request. One easy exact regression, loose retained checkpoints, and real proof closure remain open. No blind or universal scalability claim, and not default promotion.

- [V176 report](versions/V176/STATUS.md)
- [Machine-readable paired and budget scores](versions/V176/runs/v176_development/summary.json)
- [Replay results](versions/V176/runs/v176_development/replay_summary.json)
- [Complete raw archive and reconstruction](versions/V176/runs/v176_archive_parts/README.md)
- [Frozen engine](engines/psolve_V176)

Archive SHA-256: `a286ae6d2eed01f71409ae1fb0efff958fa9bca76fc0ccecf12e62ee9dfd902e`. 232 CLI runs and 2,016 internal checksummed files.

## PSolver research checkpoints

- [CP88 integrated engine and reproduction commands](CP88/README.md)
- [CP89 extended campaign, evidence, and saved states](CP89/README.md)
