import zipfile,json, pathlib,hashlib
P=pathlib.Path
files=[P(x) for x in ('CP62_PRECOMMIT.json','CP62_DRAW.json','HARDCODED.md','cp62_freeze.py','cp62_run.sh','cp62_probe.py','cp62_probe.log','cp62_regression.log','cp62_repair_controls.log','cp62_final_regression.log','cp57_regression_names.txt','cp39-exploratory/replay.py')]
files+=list(P('v212_self_application/docs').glob('CP62_*.md'))
files+=list(P('v212_self_application/engineering').glob('tranche62_*.py'))
files += [P('v212_self_application/engineering/tranche61_trace_replay.py')]
files+=list(P('cp62_delivery').glob('*.patch'))+list(P('cp62_delivery').glob('*.json'))+[P('cp62_delivery/README.md'),P('cp62_delivery/RAW_SHA256SUMS')]
for p in ('cp62-cp61','cp62-bind'):
    for name in ('input.json','config.json','FROZEN_MANIFEST.json','PUBLIC_SUMMARY.json','PROOF_ARCHIVE.json','ARTIFACT_HASHES.json','freeze_commit.txt','replay.json','trace_replay.json','repaired_trace.json','out/result.json','out/checkpoint.json'):
        files.append(P(p)/name)
out=P('PSolver_CP62_patch_and_results.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,str(p))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for p in files:assert z.read(str(p))==p.read_bytes()
print(out,out.stat().st_size,len(files),'files verified')
