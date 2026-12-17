# CP35 — prospectively frozen discovery campaign

## Status and scope

This is the first **formal test candidate**, not a discovery result. The
starting engine is the exact CP34 source commit
5e3a9d50647023183d38e70734297ea2565565a6. Its 60 strict-source files and
source digest (SHA-256)
`2e048fcf8330a2f7be61f324676ef5a603e90b17a16bebd0cc82a31a81857262`
are pinned in `protocol/CP35_CANDIDATE.json`. Its complete file digest is
`13292fa1790e833f614cc60c18af51aa19e97978b88fe62398ed85412c724e9a`.
All tooling in this checkpoint is external to strict_source. No changes to
the starting mathematical library, operations, proof kernel, host registry
or search implementation. Endogenous checked learning, grammar growth,
policies and self-application remain permitted after startup.

The current literal interface certifies closed Boolean claims (including
existential claims with proof evidence), not arbitrary numerical answer
synthesis, general finite-domain evaluation, or a general false-claim
decision procedure. A true claim certificate must be independently replayed;
an unresolved false control is not a correct refutation. Do not supply
solutions as assertions, hints, proof sketches, candidate methods, answer
parameters, prebuilt algorithms, domain evaluators or reference files.
No external mathematical feedback during search or curriculum.

## Locked experiment

| Condition | Original literal claims | Executions |
|---|---:|---:|
| Independently cold | 8 | 8 fresh processes |
| Curriculum training | 3 | 3 |
| Curriculum validation | 2 | 4 paired cold/candidate |
| Curriculum transfer | 3 | 6 paired cold/candidate |

16 distinct original closed claims; 21 scheduled executions; at most one
additional internally generated practice task under the existing session
rules. Cold and curriculum claims must not overlap after literal parameter
binding; the custodian must additionally prevent semantic duplicates,
exposed control reuse, and leakage. The private suite may include real true
claims, false controls and multiple task families. Training and transfer
should allow genuine transferable structure, without prescribing a method.
Choose and seal all problems and independent mathematical references before
the first execution. Do not exclude failures or change counts after seeing
results. An independent assessor should justify each truth label outside
the worker, checking mathematical validity independently of the engine.

The frozen primary configuration explicitly enables structural handoffs,
construction search, structural reasoning, policy self-optimization,
representation and strategy-composition machinery. Whole-path construction
strategy episode width is zero: the expensive CP32/33 full-path experiment
is not a necessary precondition of ordinary structural self-application.
This is a declared choice, not a post-result optimization. The CP33 control
remains reproducible on the original config; no ablation result is required
for initial discovery.

- Each independent cold process: 8,000,000 paid units, 120 s wall,
  512 MiB address-space limit.
- Each curriculum branch: 8,000,000 paid units and 10,000 transitions;
  overall session: 128,000,000 shared paid units, 1,800 s wall, 1 GiB
  address-space limit including acquisition, policy proposals, validation
  and failed attempts. No branch may reset the outer meter. This is not a
  claim of equal elapsed wall per branch.
- External replay: separate bounded budget 160,000,000 paid, 600 s,
  1 GiB; not search assistance or a reset of the candidate allocation.
- CP34 strict source remains unchanged. No tuning after unseen outcomes.

## Custodian instructions (Linux namespace-capable host)

Use a separate controlled Linux machine/VM, not an exposed development
session. Checkout the exact **published CP35 commit**, verify source and
tooling, and record your runtime image digest, OS/interpreter information
and the campaign commit in an independent immutable record. The custodian
is responsible for reviewing the runtime image (including source, binary
dependencies, symlinks, namespaces, permissions, no archive/reference
mounts), keeping all staged artifacts immutable, and ensuring the candidate
cannot see withheld material. The helper is a builder, not an attestation
or a fully reviewed supply chain. The campaign's sealed hash is a commitment
provided before execution; running a hash command after execution is not
independent custody.

Run commands from `v212_self_application`. Use directories outside the
checkout for privately held inputs, references, stage, outputs and audit.
Never upload or commit private problems/references to the development
repository before the campaign is completed and committed. Do not give
them to the assistant developing the engine.

1. Verify the freeze; build an image using trusted Debian-style standard
   system Python and bubblewrap or supply an independently reviewed minimal
   image. The builder excludes site/dist packages/tests and copies linked
   system libraries; independently inspect the entire inventory. Other
   Linux layouts may require a manually prepared image with the mount
   placeholders specified in CP30_NEXT.md.

   ```sh
   python engineering/discovery_campaign.py freeze
   python engineering/build_runtime_image.py IMAGE RUNTIME-INVENTORY.json
   # Or, for a separately prepared runtime image:
   python engineering/candidate_readiness.py runtime-inventory IMAGE RUNTIME-INVENTORY.json
   ```

2. Independently create private `INPUT.json` using
   `protocol/CP35_INPUT_TEMPLATE.json` (replace every empty term; do not
   alter roles or budgets). Every mission is the existing literal
   `psolver-v185` evaluate schema. Independently complete the private
   salted reference template, including truth labels and justifications.
   Reference contents are not passed into staging or execution. Commit
   the raw reference SHA externally before search.

   ```sh
   python engineering/campaign_score.py template INPUT.json REFERENCES.json
   # Fill truth (true/false) and independent justification for each claim.
   sha256sum REFERENCES.json
   ```

3. Prepare and externally record the returned campaign SHA-256, runtime
   SHA-256 and reference SHA-256 before execution. The stage contains only
   the frozen strict package and literal tasks/config per case; the
   campaign metadata binds the source, protocol tooling, runtime and
   reference commitment. The worker receives no reference commitment either.

   ```sh
   python engineering/discovery_campaign.py prepare STAGE INPUT.json IMAGE RUNTIME_SHA256 REFERENCE_SHA256
   python engineering/discovery_campaign.py check STAGE CAMPAIGN_SHA256
   ```

4. Run once. The controller records each case in order and does not retry
   failures. Every launch has a real namespace/read-only/privilege/environment
   denial probe on the exact staged image before the worker starts. The
   first isolation/custody blocker stops all later launches; do not bypass
   it with ordinary execution. Keep the original outputs.

   ```sh
   python engineering/discovery_campaign.py launch STAGE CAMPAIGN_SHA256 OUTPUT IMAGE --ack-independent-custody
   ```

5. Independently replay the retained results without opening the reference
   file. The external verifier rechecks raw commitments, paid ledgers,
   append-only log and checkpoint custody, cold startup, certificates,
   and (for completed curriculum) exact assignment, acquired catalogue
   lineage, and source proof/branch report replay using the frozen proof
   kernel. Retain incomplete/blocked/error results separately. The
   verifier does not independently prove the kernel's mathematical
   soundness; that requires separate mathematical assessment.
   Record the SHA of AUDIT before unsealing independent references.

   ```sh
   python engineering/discovery_campaign.py verify STAGE CAMPAIGN_SHA256 OUTPUT AUDIT.json
   sha256sum AUDIT.json
   python engineering/campaign_score.py score STAGE CAMPAIGN_SHA256 AUDIT.json AUDIT_SHA256 REFERENCES.json SCORE.json
   ```

6. Keep the immutable outputs and independently assess mathematics and
   acquired-method evidence; publish results and all dispositions (including
   failed/rejected/interrupted runs). A finite budget is a research design,
   not evidence of impossibility. Error/replay failure or incomplete
   curriculum is not a verified acquisition success. Paired validation
   selection is an **internal** outcome; it may prefer cold, and candidate
   transfer is still measured. Do not auto-promote a method based on
   validation preference, paid gain, or a library size.

## Discovery acceptance (predeclared)

Report these separately rather than one success percentage:

1. **Cold mathematical certification**: valid independently assessed
   literal claim, generated checked proof from an empty starting library.
   A proof using only supplied local inference/elementary operations is
   evidence of solving, not on its own evidence of method discovery.
2. **Autonomous mathematical method acquisition**: identify an actual
   engine-generated executable mathematical procedure, definition or
   general lemma/program with explicit input contract and mathematical
   interpretation. Trace exact source episodes, construction operations,
   proof/result receipts, actual execution, and valid independent
   mathematical result. Exclude a one-off proof, structural projection,
   scheduler policy, counting a stored label, simple caching, or merely
   recording a syntactic alias. Distinguish supplied primitive reasoning
   from the generated mathematical content; document limitations.
3. **Fresh reuse/transfer**: trace the acquired definition to an actual
   checked invocation on a distinct unseen mathematical claim in a
   candidate branch, without importing original solved proof memo as an
   answer. Establish its contribution to the independently verified
   successful result; a hit counter, aborted route or unconsumed proposal
   alone is insufficient. Show cold comparison and complete costs, even
   if no net speedup. Require at least one verified acquired method and
   successful fresh transfer before considering mathematical library
   restoration. If no method passes, report the actual failure.
4. **Self-improvement**: optional separate assessment of autonomous
   proposal/validation/activation on actual work, retained/failed trials,
   and mathematical consequences. Not required to claim cold solving.
   Structural-only self-application is not mathematical discovery.

The external automatic scorer compares sealed truth labels with replayed
certificates and bounded outcomes. It **never** sets autonomous discovery
established to true. The custodian/independent assessor must additionally
review source/result traces for points 2–3 and sign an immutable assessment
before any claim of mathematical discovery or library restoration.

## Current blocker

The local CP35 diagnostic image was built and hashed, but the actual
bubblewrap network namespace probe failed (NETLINK_ROUTE permission).
No independent custodian or namespace-capable test host was commissioned,
no unseen literal suite or sealed references were supplied, and **no
primary campaign was launched**. Engineering smoke cases are disclosed,
not a substitute.
