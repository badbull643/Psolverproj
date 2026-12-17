from pathlib import Path
import zipfile
P=Path
files=[P(x) for x in ('CP65_PRECOMMIT.json','CP65_DRAW.json','CP65_INPUT.json','CP65_SOURCES.json','CP65_ORACLE.json','CP65_COMPARISON.json','HARDCODED.md','cp65_precommit.py','cp65_freeze.py','cp65_integrate.py','cp65_probe.py','cp65_probe2.log','cp65_controls.log','cp65_regression.log','cp57_regression_names.txt','cp65_trace_diagnostic.py','cp65_trace_replay.py','cp65_report.py','cp65_comparison.log','cp65_patch.py','cp65_archive.py','cp65_package.py','cp62_run.sh','cp39-exploratory/replay.py','cp65_delivery/README.md','cp65_delivery/RAW_SHA256SUMS','v212_self_application/docs/CP66_PROPOSED.md','v212_self_application/engineering/tranche61_trace_replay.py','v212_self_application/engineering/tranche62_generator.py','v212_self_application/engineering/tranche64_oracle.py','v212_self_application/engineering/tranche65_controls.py','v212_self_application/engineering/tranche65_postrun_audit.py')]
files+=list(P('v212_self_application/docs').glob('CP65_*.md'))+list(P('cp65_delivery').glob('*.patch'))
for p in ('cp65-cp63','cp65-coldview','cp65-learned'):
    for name in ('input.json','config.json','FROZEN_MANIFEST.json','PUBLIC_SUMMARY.json','PROOF_ARCHIVE.json','ARTIFACT_HASHES.json','freeze_commit.txt','replay.json','trace_replay.json','out/result.json','out/checkpoint.json'):
        files.append(P(p)/name)
files.extend(P('cp65-cp63')/x for x in ('trace_first_attempt.stderr','trace_first_attempt.exit','trace_diagnostic.stderr','audit_first_attempt.stderr'))
out=P('PSolver_CP65_patch_and_results.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,str(p))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for p in files:assert z.read(str(p))==p.read_bytes()
print(out,out.stat().st_size,len(files),'byte-verified files')
