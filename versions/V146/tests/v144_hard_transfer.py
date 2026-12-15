"""Post-first-batch frozen stress transfer, no model modification."""
from acquisition_experiment import *
from replay_v144_experiment import strip,same
def hard():
    for line in (ROOT/'hard_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v144_hard_transfer.json'))['groups']
def main():
    f=frozen();model=read(ROOT/'model.json');lib=library()
    g=next(g for g in hard() if g['id']==sys.argv[1])
    for mode in f['modes']:
        p=ROOT/(g['id']+'_'+mode+'.json')
        z=run(g,mode,f,lib,model);save(p,z)
        new=run(g,mode,f,lib,model,replay=z)
        assert same(strip(z),strip(new));print('exact hard transfer replay',g['id'],mode,flush=True)
if __name__=='__main__':main()
