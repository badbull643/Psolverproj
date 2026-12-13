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
print('Verified V78 manifest:', check((root / 'SHA256SUMS.txt').read_bytes(), lambda f: (root / f).read_bytes()), 'files', flush=True)
data = (root / 'Archive/Shape_of_a_Problem_V77_Master.zip').read_bytes()
assert digest(data) == '0b70b31797fd278f0cb6ed85147a20791043a08ceeb112073abe659068141279'
with ZipFile(BytesIO(data)) as z:
    assert z.testzip() is None
    m = check(z.read('SHA256SUMS.txt'), z.read)
    assert z.read('RESEARCH_STRATEGY_GUIDE.md') == (root / 'RESEARCH_STRATEGY_GUIDE.md').read_bytes(), 'strategy guide changed'
    assert (root / 'RESEARCH_DIRECTION.md').read_bytes().startswith(z.read('RESEARCH_DIRECTION.md')), 'earlier direction text changed'
print('Verified archived V77 master:', m, 'files; strategy guide unchanged; direction extended only', flush=True)
print('Older checkpoints: extract the archived V77 master and run its verify_save.py.')
if '--replay' in sys.argv:
    subprocess.run([sys.executable, '-B', 'replay.py'], cwd=root / 'V78', check=True)
