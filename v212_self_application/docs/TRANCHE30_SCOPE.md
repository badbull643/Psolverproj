# CP30 — exact structural representation retention

Base: published CP29 8ba89225240090aa6b6e018f15fe519ca26af162.
Read SELF_APPLICATION_BOUNDARY.md; no additional mathematical semantics.

## Changed behavior

CP29 repeated large canonical B DAG exports dominated the exposed
36-request return fixture: 1,941,638 of 2,452,713 paid units (79.16%).
Its existing exact small-root transport cache admitted at most 256 nodes.
CP30 retains an additional event-only representation after two actual
canonical exports of the identical immutable B root. Both first exports
remain paid; later uses cost two explicitly metered operations per hit.
The existing small cache and canonical B wire format are unchanged.
Observation, admission, eviction and forgetting are paid. The supplied
policy is independent of B kind, op names, task family, mathematical
contents, or expected answer. No speculative exports are introduced.

Eligible roots contain 257–8192 distinct DAG nodes; bounded to 96 observed
roots, 48 resident roots and 32,768 resident DAG nodes, with deterministic
eviction. This is a node-count bound, not exact byte/RSS accounting;
the worker's separate address-space limit remains authoritative. Newly
retained Python wire objects are used only by trusted append-only event
producers, never ordinary operand/result transport or proof replay. Event
callers must treat them read-only; this is not a public mutable-wire API.
The worker writes the same canonical event payload, without reference-only
or truncated evidence. Checkpoints save exact source B roots, node-count
observations, LRU order and counters, not foreign wire contents. Restore
recomputes canonical wire and rejects wrong sizes, duplicate roots, cap and
counter inconsistencies. Unmetered snapshots and frozen planner pricing
do not train, consume or mutate the representation policy.
The config switch structural_representation_optimization=False is an
independent ablation and restores previous structural export behavior.
The existing construction gate remains separately switchable.

## Whole-population actual paid work

36 requests each, exposed engineering controls, same checked construction
outputs and expansions for retention versus its direct ablation.

| Family | CP29 / retention disabled | CP30 | Reduction |
|---|---:|---:|---:|
| Tagged construction | 123154 | 112375 | 8.75% |
| Structural observation | 234132 | 196267 | 16.17% |
| Dependent return | 2452713 | 1128933 | 53.97% |

Raw arms (including both disabled and construction disabled) and output
digests: engineering/TRANCHE30_POPULATION_CONTROL.json. The return family
still has a negative construction policy contrast after controlling for
retention: 1,128,933 versus 1,063,858 paid (6.12% higher). Both disabled
paid 2,253,988. Return policy rollback and unfunded revision remain.
No universal gain or additive savings claim: actual representation
overhead differs by family, graph, acquisition path and event volume.
The return-arm output digest differs with construction policy disabled
due to different actual synthesis results/provenance; matched retention
arms are exact. Short literal standalone worker: 66,700 -> 66,189 paid,
same 255 expansions, same open requests, unresolved, no certificate.
Exact pause/resume checkpoint and event log bytes match. The original
empty mathematical library is not populated with archived knowledge.
Existing elementary proof acquisitions in exposed tests are endogenous and
not supplied at future startup.

## Custody

The launcher now requires a separately precommitted, inspected minimum
runtime image digest for any primary launch. Image inventory records
relative paths, file hashes, mode and symlink target, rejects special and
privileged entries, unexpected top-level mounts and nonempty placeholders.
Source/input/config staging is still separate, read-only, with no answer
data. Recheck both identities before/after probe and launch. Host-mount
probe retained only as an exposed diagnostic; no fallback launch.
On this host an actual committed-image probe failed at bwrap loopback
NETLINK_ROUTE permission. No isolated worker or primary run occurred.
The inventory is not a proof of independent custody; an independent
custodian must inspect the image, choose unseen tasks, commit original
references outside the worker, and check outputs independently.

## Not completed

Full endogenous strategy invention, general recursive composition across
regions, independent held-out discovery and autonomous mathematical
acquisition/transfer remain open. This is a narrowly scoped, demanded
structural representation strategy with supplied bounded selection logic.
No general finite-domain evaluation or other mathematical helper,
new logical head, elementary math signature, or operation registry added.
