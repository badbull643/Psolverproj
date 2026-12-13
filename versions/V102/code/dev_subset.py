import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import laws_v102 as Z
keep = set(sys.argv[2].split(",")); orig = Z.items_for
Z.items_for = lambda which: [it for it in orig("dev") if it[0] in keep]
Z.run("v102", "dev", sys.argv[1], 1)
