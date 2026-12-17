import hashlib,json,tarfile,zipfile
from pathlib import Path
P=Path
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def shastream(f):
    h=hashlib.sha256()
    for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
sums=[]
for path,tag in [('cp64-cp62','cp62'),('cp64-cp63','cp63')]:
    p=P(path);out=P(f'PSolver_CP64_{tag}_raw_evidence.tar.gz')
    expected=json.loads((p/'ARTIFACT_HASHES.json').read_text())
    files=[f for f in p.rglob('*') if f.is_file() and '__pycache__' not in f.parts]
    inventory={str(f):sha(f) for f in files}
    for f,v in expected.items():assert inventory[str(p/f)]==v['sha256'] and (p/f).stat().st_size==v['bytes']
    with tarfile.open(out,'w:gz',compresslevel=4) as t:
        for f in files:t.add(f,arcname=str(f),recursive=False)
    with tarfile.open(out,'r|gz') as t:
        seen=set()
        for m in t:
            assert m.isfile() and m.name in inventory
            assert shastream(t.extractfile(m))==inventory[m.name],m.name
            seen.add(m.name)
        assert seen==set(inventory)
    sums.append(f'{sha(out)}  {out}')
    print(out,out.stat().st_size,len(files),'byte-verified files',flush=True)
P('cp64_delivery/RAW_SHA256SUMS').write_text('\n'.join(sums)+'\n')
files=[P(x) for x in ('CP64_PRECOMMIT.json','CP64_SOURCES.json','CP64_ORACLE.json','CP64_DRAW.json','CP64_INPUT.json','CP64_COMPARISON.json','CP64_GRAPH_DIAGNOSTIC.json','cp64_freeze.py','cp64_graph_diagnostic.py','cp64_report.py','cp64_package.py','cp62_run.sh','cp39-exploratory/replay.py','cp63_regression.log','cp64_delivery/RAW_SHA256SUMS','cp64_delivery/README.md','v212_self_application/docs/CP65_PROPOSED.md','v212_self_application/engineering/tranche61_trace_replay.py','v212_self_application/engineering/tranche62_generator.py','v212_self_application/engineering/tranche63_postrun_audit.py','v212_self_application/engineering/tranche64_oracle.py')]
files+=list(P('v212_self_application/docs').glob('CP64_*.md'))
for p in ('cp64-cp62','cp64-cp63'):
    for name in ('input.json','config.json','FROZEN_MANIFEST.json','PUBLIC_SUMMARY.json','PROOF_ARCHIVE.json','ARTIFACT_HASHES.json','freeze_commit.txt','replay.json','trace_replay.json','out/result.json','out/checkpoint.json'):
        files.append(P(p)/name)
out=P('PSolver_CP64_external_challenge_and_results.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,str(p))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for p in files:assert z.read(str(p))==p.read_bytes()
print(out,out.stat().st_size,len(files),'byte-verified files',flush=True)
