# V187 typed-cache correction before reference scoring
During manual proof-kernel review, after the frozen primary started
but before any reference answers were computed/read/scored, a possible
type-identity flaw was found in the new literal cache: Python equality
can conflate a Boolean and integer within a nested tuple/frozenset even
when their portable encodings differ. Top-level primitive types were
already distinguished. This was not discovered from benchmark answers.
The initial source, training catalogue, and all initial 440 unscored
runs are retained locally under superseded/; they are not final primary
evidence for V187. Only the cache key was corrected to recursively
preserve all portable literal types; added nested identity regression.
Previously frozen literal inputs and control data are unchanged.
Refreeze new source and rerun training + every V187 arm and compatibility
before computing reference answers. The original V185 and V186
control processes used unchanged code unrelated to this cache and
unchanged literal inputs; retain their initial 32 new-case control
records as matched nominal controls (not simultaneous with corrected
runs). This correction was made after fresh inputs were authored;
the fresh set remains frozen and not independently blind. No
answer-derived tuning. See source correction commit and manifests.
