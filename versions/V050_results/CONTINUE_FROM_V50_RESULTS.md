# Continue from V50 token results

Read the unchanged [research guide](RESEARCH_STRATEGY_GUIDE.md), V50_TOKEN_RESULTS.md, DESIGN.md and decisions.csv. V50's short local token run is complete and verified. No new Qwen prose generation yet. Do not ask to rerun the short pilot. V50's original continuation is nested unchanged.

D 9/12, C 6/12. All three D gains were on retests, both methods 5/6 on the new set. Symbolic D 12/12. All three hybrid D failures had a tight proof and a witness one bit too expensive. A post-hoc target-constrained repair used 38 visited prefixes and no new model calls. Keep the original grades. The original optional reporter had a bracket typo. Use the corrected copy.

For V51 prioritise the Qwen tool, retain a symbolic-draft control for prose, preserve objective scores and independent blind grading. If BLIND_V50.zip arrives, grade prose without paired labels. Keep earlier negative results, open questions and N155 requirements. The user runs the human experiment separately. Mixed olympiad transfer due around V51, last V46.

From the extracted results checkpoint run python audit_results.py with assertions enabled under Python 3.12. It extracts the original kit into a temporary folder, overlays the corrected reporter, checks the plan and traces and regenerates decisions.csv. The post-hoc repair nanoseconds vary. The final lines of analysis.log give task, repaired assignment, visited prefixes, cuts and elapsed nanoseconds. The original history is preserved in the continuation.
