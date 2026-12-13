from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
import sys, subprocess
if not __debug__: raise RuntimeError('Run without -O')
root = Path(__file__).resolve().parent
digest = lambda b: sha256(b).hexdigest()
def check(manifest, read):
    n = 0
    for line in manifest.decode().splitlines():
        h, name = line.split('  ', 1); assert digest(read(name)) == h, name; n += 1
    return n
print('Verified V83 manifest:', check((root / 'SHA256SUMS.txt').read_bytes(), lambda f: (root / f).read_bytes()), 'files', flush=True)
data = (root / 'Archive/Shape_of_a_Problem_V82_Master.zip').read_bytes()
assert digest(data) == 'c893c1014657482530302b93d8681e4a5f7b4455da72c9cad984affca29e32fe'
with ZipFile(BytesIO(data)) as z:
    assert z.testzip() is None
    m = check(z.read('SHA256SUMS.txt'), z.read)
    assert z.read('RESEARCH_STRATEGY_GUIDE.md') == (root / 'RESEARCH_STRATEGY_GUIDE.md').read_bytes(), 'strategy guide changed'
    assert (root / 'RESEARCH_DIRECTION.md').read_bytes().startswith(z.read('RESEARCH_DIRECTION.md')), 'earlier direction text changed'
print('Verified archived V82 master:', m, 'files; guide unchanged; direction extended only', flush=True)
if '--replay' in sys.argv: subprocess.run([sys.executable, '-B', 'replay.py'], cwd=root / 'V83', check=True)
