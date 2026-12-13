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
        h, name = line.split('  ', 1)
        assert digest(read(name)) == h, name
        n += 1
    return n
n = check((root / 'SHA256SUMS.txt').read_bytes(), lambda f: (root / f).read_bytes())
print('Verified V77 manifest:', n, 'files', flush=True)
data = (root / 'Archive/Shape_of_a_Problem_V76_Tensor_Geometry_Master.zip').read_bytes()
assert digest(data) == '7edd13fd959e58295fccec8df64811bca55405cd35fbca36bbcef7cc9daa6664'
with ZipFile(BytesIO(data)) as z:
    assert z.testzip() is None
    names = z.namelist()
    top = next(x for x in names if x.endswith('SHA256SUMS.txt') and x.count('/') <= 1)
    prefix = top[:-len('SHA256SUMS.txt')]
    m = check(z.read(top), lambda f: z.read(prefix + f))
    guide = z.read(prefix + 'RESEARCH_STRATEGY_GUIDE.md')
    assert guide == (root / 'RESEARCH_STRATEGY_GUIDE.md').read_bytes(), 'strategy guide changed'
    assert (root / 'RESEARCH_DIRECTION.md').read_bytes().startswith(z.read(prefix + 'RESEARCH_DIRECTION.md')), 'direction text before the V77 addendum changed'
print('Verified archived V76 master:', m, 'files; strategy guide unchanged; direction extended only', flush=True)
print('To verify the older chain, extract the archived V76 master and run its own verify_save.py.')
if '--replay' in sys.argv:
    subprocess.run([sys.executable, '-B', 'replay.py'], cwd=root / 'V77', check=True)
