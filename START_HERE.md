# PSolver • full integrated engine

This is the CP103 handoff on GitHub branch `psolver-cp86-information`. The complete checkout contains the earlier checkpoints and experiments. The standalone ZIP in CP103 contains the source and saved models required to run the integrated engine, matched benchmark, tests and checkpoints. Run commands from the checkout root or the unzipped PSolver directory.

## Start or continue a run

Use CPython 3.12. The CP91 return monitor uses `sys.monitoring`. The tested environment used Python 3.12.16 and NumPy 2.3.5.

```sh
python3 -m pip install -r CP103/requirements.txt
python3 -m unittest -v CP103.test_full
python3 full_engine.py CP88/demo.json --save demo-state.json
```

The small demo exercises all eight request types including a generated question. It can finish before the first intervention. To continue the original 294-request run and append the demo, use the following command.

```sh
python3 full_engine.py --state CP103/checkpoint.json CP88/demo.json --save continued.json
```

Replace the demo path with a JSON array of your own PSolver requests. Use a new save name to preserve the starting point. The CLI prints live events and a final run summary. Keep `--batch-size 12` for the tested setting. Use [full_engine.py](full_engine.py) for integrated runs. The historical `psolver.py` keeps its previous defaults and checkpoint formats.

| Independent starting point | Resumable file | Evidence |
|---|---|---|
| Original order | [checkpoint.json](CP103/checkpoint.json) | [full_original.json](CP103/full_original.json) |
| Shuffled pairs | [checkpoint_shuffle.json](CP103/checkpoint_shuffle.json) | [full_shuffle.json](CP103/full_shuffle.json) |
| Remixed blocks | [checkpoint_remix.json](CP103/checkpoint_remix.json) | [full_remix.json](CP103/full_remix.json) |

Each file reconstructs a separate workspace. Restore replays the original submissions and internal experiments, checks the learned model digest and verifies the run receipt. Allow roughly the duration of a fresh run. Checkpoints preserve typed inputs and batch boundaries without embedding hidden grades. They must be restored against the same code and models. Save between batches. Checkpoints contain submitted inputs, so keep private runs out of public repositories.

## How the pieces interact

* The native workspace retains finite memory, numeric synthesis and reflection, sequence discovery, proof search, comparison, panel classification and generated questions. CP90–98 contribute bounded program editing, probes, learned formulas, abstraction and refinement. Saved components are loaded from their original directories. The engine does not rerun their offline training pipelines.
* CP99 runs paired policy trials and CP100 evaluates proposals using delayed feedback. In an exploration batch the first completed choice with work still queued also starts a CP101 copy taking the other option. The other copy independently drains the same remaining requests.
* CP101 forecasts consequences from observed differences using its saved model. A nonzero forecast allows up to three component tests in the following batch. A zero forecast allows one. Least recently tested components go first, with alphabetical tie-breaking. These forecasts allocate computation. They do not specify which policy is better.
* In the following batch CP102 exchanges each selected component in both directions at the starting boundary. All copies process the same new requests. The live workspace supplies the published answers. Hidden grades never enter the adoption gate.
* A swap must preserve all internal successes in both comparisons. Each direction must gain a success or reduce work without raising work in another kind. Both directions must agree on a gained request or a cheaper problem kind. CP102 compares internal verification outcomes, including sequence conjectures, which can still fail hidden tests. The gate and budget are engineered.
* When a change passes, the tested forward continuation supplies the next batch's complete learned state. This keeps policy clocks aligned. The public answer journal stays intact. No later result changes an earlier answer. Experimental copies run CP100 internally to bound recursion. An unfinished exploration carries into the next batch, even across checkpoint replay.

## Reproduce and interpret

```sh
python3 CP103/run.py full_original
python3 CP103/run.py
python3 CP103/bundle.py PSolver.zip
```

The second command checks all nine reports and three checkpoints. The third builds the portable distribution from [runtime.txt](CP103/runtime.txt) and the included results.

Each order uses a fresh workspace and the same 294 requests. Blocks contain a panel followed by 48 requests submitted in batches of 12. Native and CP100 controls use identical batching. Earlier CP100 tables used larger batches, so compare the reports here. The CP101 model was trained on related tasks in this corpus. These are repeated orders, not independent unseen problem sets.

| Order | Native correct integers | CP100 | Integrated | Integrated wrong | Component tests | Adoptions |
|---|---:|---:|---:|---:|---:|---:|
| Original | 34 | 28 | 28 | 3 | 29 | 1 |
| Shuffled | 37 | 34 | 41 | 7 | 31 | 5 |
| Remix | 42 | 40 | 40 | 7 | 35 | 3 |

Each denominator is 120 integer tasks with external checks. Each arm also solved 112/120 external finite requests, proved 24/24 proof requests, correctly forecast 3/12 sequences, and covered 122/245 hidden panel labels correctly. The 12 comparisons are deterministic. All nine adoptions qualified on work savings. In shuffled order the integrated run gained 11 correct integers and lost four versus CP100. The other two orders had no change in correct integer membership.

Integration is costly. The three integrated runs took roughly 89–111 seconds each in this environment, versus 24–28 seconds for CP100 and 10–11 seconds for native runs. Timings include grading and vary with machine load. The reports distinguish live scheduler steps and extra branch, validation and intervention steps. The latter also perform nested policy tests. A lower live work count alone is not a speedup. The experiment demonstrates working feedback across checkpoints, with order-dependent gains and no sustained improvement established.

## Handoff for the next chat

Read this file first, then inspect `full_engine.py`, `CP103/run.py` and the checkpoint report for the intended order. Use `FullEngine.restore` or the CLI above to continue an existing run. The portable source needs no previous chat state. For the full historical experiments, use the complete branch.
