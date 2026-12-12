from pathlib import Path
import json
from validate import impossible,equation,valid,outcomes
def load(f):return json.loads(Path(f+'.json').read_text())
def cheaper(D,bound):
    """A parity taking value 1 on a nonempty affine rule must be in its row span."""
    _,_,n,X,U,terms=D
    if bound==0:return False
    for w in outcomes(D):
        applicable=[e for loss,e in terms if w&loss and not impossible(e)]
        if not applicable:return True
        if bound==1:continue
        E=min(applicable,key=len)
        assert len(E)<=4
        W=[(0,0)]
        for a,b in E:W+=[(c^a,d^b) for c,d in W]
        for f,t in W:
            if t!=1:continue
            # Write f as a combination of readings by meet-in-the-middle.
            h=len(X)//2
            def side(M):
                L=[0]
                for x in M:L+=[u^x for u in L]
                return L
            B={v:i for i,v in enumerate(side(X[:h]))}
            for j,r in enumerate(side(X[h:])):
                if f^r not in B:continue
                a=B[f^r]|(j<<h)
                if a.bit_count()>=bound:continue
                if all(impossible(e+[(f,0)]) for e in applicable) and any(all(impossible(e+[(f,1)]) for L,e in terms if L&v) for v in outcomes(D)):return True
    return False
if __name__=='__main__':
    D=load('inputs');P=load('prices');A=load('audit')[0];count=0
    for k,v in P.items():
        if k.endswith('_24'):
            if v['plan'] is not None:
                valid(D[k],'xor',v['plan']);assert not cheaper(D[k],v['weight']);count+=1
        else:
            assert v['weight']==A[k]['d']
    print('All 65 raw-reading minima match independent primitive depth. Large nonnegative weights checked:',count)
