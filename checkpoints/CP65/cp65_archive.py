import hashlib,json,tarfile,sys
from pathlib import Path
def sha(p):
    with p.open('rb') as f:return streamhash(f)
def streamhash(f):
    h=hashlib.sha256()
    for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
for tag in sys.argv[1:]:
    p=Path('cp65-'+tag);out=Path(f'PSolver_CP65_{tag}_raw_evidence.tar.gz')
    assert all((p/(name+'.exit')).read_text().strip()=='0' for name in ('worker','replay','trace_replay','audit'))
    expected=json.loads((p/'ARTIFACT_HASHES.json').read_text())
    files=[f for f in p.rglob('*') if f.is_file() and '__pycache__' not in f.parts]
    inventory={str(f):sha(f) for f in files}
    for f,v in expected.items():assert inventory[str(p/f)]==v['sha256'] and (p/f).stat().st_size==v['bytes']
    with tarfile.open(out,'w:gz',compresslevel=4) as t:
        for f in files:t.add(f,arcname=str(f),recursive=False)
    with tarfile.open(out,'r|gz') as t:
        seen=set()
        for m in t:
            assert m.isfile() and m.name in inventory and streamhash(t.extractfile(m))==inventory[m.name],m.name
            seen.add(m.name)
        assert seen==set(inventory)
    print(out,out.stat().st_size,len(files),'byte-verified files',sha(out),flush=True)
