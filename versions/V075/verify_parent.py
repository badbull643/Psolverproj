import hashlib,zipfile,pathlib
digest=lambda d:hashlib.sha256(d).hexdigest()
parent='cb3194c8ebf13c1694534f6f06d3f05ff2f9e203465da08b1205a45226f9e462'
def verify(p):
    assert digest(p.read_bytes())==parent
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        for line in z.read('SHA256SUMS.txt').decode().splitlines():
            h,f=line.split('  ',1);assert digest(z.read(f))==h
        for f in ['RESEARCH_STRATEGY_GUIDE.md','RESEARCH_DIRECTION.md','DIRECTION_AT_V65.md']:
            b=z.read('V74/'+f)
            q=pathlib.Path(f)
            if q.exists():assert q.read_bytes()==b
            else:q.write_bytes(b)
        print('Verified V74',parent)
if __name__=='__main__':
    import sys
    verify(pathlib.Path(sys.argv[1]))
