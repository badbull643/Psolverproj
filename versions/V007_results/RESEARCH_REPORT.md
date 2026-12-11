# Shape of a Problem — V7 actual Qwen diagnostic

## Frozen outcome
26/26 presentations, 13/13 decisions. Qwen aggregate 6/13, individual presentations 13/26, both presentations correct 5/13, same feature selected 7/13. Uniform expected 4.7167/13, index 6/13, parity gain 9/13, symbolic lookahead 11/13, 12/13, 13/13. All scores refer to viable branches, not full problem solutions. Model conditional probability mass on viable options averaged 46.996%; uniform mean 36.282%.

## Paired results and order sensitivity
Qwen uniquely succeeds relative to gain on H09; gain uniquely succeeds on H05, H06, C06, C07. Both succeed on five decisions, both fail on three. An oracle choosing between their answers would solve 10/13; this is not a deployable policy. Option reversal changes the chosen feature on six decisions, and correctness on three. On G05 both distinct selected features are valid. Five decisions correct in both orders, three in exactly one, five in neither. C07 mean viable mass 0.82697%; C05 1.89462%. Probabilities normalized over displayed option tokens only. This does not establish calibration or intrinsic neural reasoning failure.

## Cost
27.6927111 s measured model query time, 19,356 evaluated prompt tokens. Offline symbolic lookahead measured 0.044331788, 0.132452861, 0.230181994 s in the prior environment for the three caps. Hardware differs; comparison is descriptive and not a matched end-to-end speed benchmark. No actual hybrid search speedup measured.

## Verification
Matching protocol, engine and runner SHA256; manifest matches expected model fingerprint (model file not independently inspected). All recorded schedule and prompt hashes replayed. Summary reproduced exactly. Independently enumerated 1,302,528 affine candidates across 13 restricted states and reproduced all viability labels. No neural model rerun. Run `python analyse.py` to regenerate analysis.json; no GPU or third-party dependencies.

## Interpretation and next step
Evidence does not support using Qwen as the default ranking policy on this suite. A single complementary success is hypothesis-generating, not a general improvement. The diagnostic selected first ambiguous states from exactly labelled test instances, so hardest unresolved problems are not represented. Prioritize prospective fresh held-out representation recovery, with identical work/time caps and preprocessing charged, then identify cases that remain ambiguous after inexpensive symbolic lookahead. Compare learned ranking against strong symbolic controls and measure verified end-to-end performance. Do not tune on these 13 cases and report them as held-out results.
