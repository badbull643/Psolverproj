"""Exploratory (labelled, after the frozen run): the 4 exposed laws where Thomsen passed but no bridge was found at 30 s,
re-run with a 120 s budget and an empty library, to separate a cost failure from a vocabulary failure."""
import os, sys, json
os.environ["V100_BUDGET"] = "120"; os.environ["V100_TAG"] = "_explore120"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import laws_v100 as X
keep = {"PMLB:feynman_I_16_6", "PMLB:feynman_test_10", "PMLB:feynman_test_8", "PMLB:feynman_II_11_27"}
orig = X.items_for; X.items_for = lambda which: [it for it in orig(which) if it[0] in keep]
redundant = set(json.load(open("/home/claude/v98/results/operation_laws.json"))["redundant"])
X.run("v100nolib", "exposed", sys.argv[1], redundant)
