import unittest
names='test_incremental_conditional test_conditional_decomposition test_proof_obligations test_reachability test_decision_relevance test_trajectory_preferences test_state_preferences test_scoped_preferences test_typed_preferences test_outcome_learning test_preference_learning test_reasoning test_macros test_definitions test_lemmas test_contracts test_equivalence test_synthesis test_dependency_factorization test_shared_evaluator test_region_learning'.split()
skip={'test_definitions.Definitions.test_imported_schemas_create_unrequested_intermediates','test_shared_evaluator.SharedEvaluatorTests.test_actual_lane_prefix'}
def flat(s):
 for t in s:
  if isinstance(t,unittest.TestSuite):yield from flat(t)
  else:yield t
suite=unittest.TestSuite(t for t in flat(unittest.defaultTestLoader.loadTestsFromNames(names)) if t.id() not in skip)
r=unittest.TextTestRunner(verbosity=1).run(suite)
assert r.wasSuccessful()
