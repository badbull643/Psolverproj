"""Host-only admission and hash custody; never mathematical evaluation."""
import hashlib,json,sys,subprocess
from pathlib import Path
r=Path(sys.argv[1]); case=sys.argv[2]
assert case in ('P01','P02','P03','P04','P05')
c=r/'v211_discovery/primary/cohort'
m=json.loads((c/'manifest.json').read_text())
assert m['schema']=='v211-p1-cohort-1' and len(m['sealed_reference_sha256'])==64
assert set(m['cases'])=={'P01','P02','P03','P04','P05'}
files={'manifest.json'}
def ck(rel,sha):
    assert '/' not in rel and '\\' not in rel and not rel.startswith('.'),rel
    f=c/rel
    assert f.is_file() and not f.is_symlink()
    assert hashlib.sha256(f.read_bytes()).hexdigest()==sha,rel
    files.add(rel)
for i,entry in m['cases'].items():
    assert entry['statement_file']==i+'-statement.txt'
    assert entry['original_encoding_file']==i+'-original.json'
    assert entry['input_file']==i+'-input.json'
    ck(entry['statement_file'],entry['statement_sha256'])
    ck(entry['original_encoding_file'],entry['original_encoding_sha256'])
    ck(entry['input_file'],entry['input_sha256'])
    if entry['admitted']:
        assert (c/entry['original_encoding_file']).read_bytes()==(c/entry['input_file']).read_bytes()
    else:
        assert json.loads((c/entry['input_file']).read_bytes())['kind']=='outside'
assert {p.name for p in c.iterdir()}==files
freeze=m['protocol_freeze']
assert len(freeze)==40 and all(x in '0123456789abcdef' for x in freeze)
def g(*a):
    return subprocess.check_output(['git','-C',str(r),*a],text=True).strip()
assert g('rev-parse',freeze)==freeze
changes=g('diff','--name-status',freeze,'HEAD').splitlines()
prefix='v211_discovery/primary/cohort/'
assert set(changes)=={'A\t'+prefix+f for f in files},changes
print(str(c/m['cases'][case]['input_file']))
