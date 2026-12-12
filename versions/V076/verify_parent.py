from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
def verify(p):
    digest=lambda x:sha256(x).hexdigest()
    assert digest(p.read_bytes())=='be845b2bdd4cb9d310843d2669dd6de30ae156ea1bf68b5e7b63221e8e4c884c'
    with ZipFile(p) as z:
        assert z.testzip() is None
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            h,k=line.split('  ',1);assert digest(z.read(k))==h
        for f in ('RESEARCH_STRATEGY_GUIDE.md','RESEARCH_DIRECTION.md','DIRECTION_AT_V65.md'):
            assert (Path(__file__).resolve().parent/f).read_bytes()==z.read('V75/'+f)
    print('Parent verified')
if __name__=='__main__':
    import sys
    verify(Path(sys.argv[1]))
