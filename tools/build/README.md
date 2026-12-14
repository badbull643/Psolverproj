# How this repository was rebuilt from the zip chain

Run from an empty working folder, with `Shape_of_a_Problem_NewChat_Master.zip` at hand (Python 3.10+, git, standard library only):

    python scan_tree.py  Shape_of_a_Problem_NewChat_Master.zip tree.json   # index all 221 nested zips and 7,821 members
    python extract_blobs.py Shape_of_a_Problem_NewChat_Master.zip blobs     # content-addressed store of the 4,578 distinct files
    python plan.py                                                          # roles and labels -> plan.json (133 save points)
    python build.py ../shape-of-a-problem                                   # one dated, tagged commit per save point; writes the manifest
    python make_versions.py ../shape-of-a-problem/docs/VERSIONS.md

`plan.py` documents the roles (checkpoint, wrapper, master, package) and the label of every save point. The README, `docs/VERSIONS.md`, `tools/verify.py`, the manifest and these scripts were added in one final commit on top of that history.
