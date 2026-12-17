import zipfile,pathlib
P=pathlib.Path
files=[P(x) for x in ('CP63_PRECOMMIT.json','CP63_DRAW.json','HARDCODED.md','cp63_freeze.py','cp62_run.sh','cp63_probe.py','cp63_probe.log','cp63_compound_probe.py','cp63_compound_probe.log','cp63_controls.log','cp63_regression.log','cp57_regression_names.txt','cp39-exploratory/replay.py')]
files+=list(P('v212_self_application/docs').glob('CP63_*.md'))
files+=list(P('v212_self_application/engineering').glob('tranche63_*.py'))
files += [P('v212_self_application/engineering/tranche62_generator.py'),P('v212_self_application/engineering/tranche61_trace_replay.py')]
files+=list(P('cp63_delivery').glob('*.patch'))+[P('cp63_delivery/README.md'),P('cp63_delivery/RAW_SHA256SUMS')]
for p in ('cp63-cp62','cp63-proof'):
    for name in ('input.json','config.json','FROZEN_MANIFEST.json','PUBLIC_SUMMARY.json','PROOF_ARCHIVE.json','ARTIFACT_HASHES.json','freeze_commit.txt','replay.json','trace_replay.json','out/result.json','out/checkpoint.json'):
        files.append(P(p)/name)
out=P('PSolver_CP63_patch_and_results.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,str(p))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for p in files:assert z.read(str(p))==p.read_bytes()
print(out,out.stat().st_size,len(files),'files verified')
