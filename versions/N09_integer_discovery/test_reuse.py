from lattice import *
from test_lattice import ref_member
from random import Random
from collections import Counter
import json
R=Random(20261212); stats=Counter(); reductions=[]
for k in range(100):
    n=R.randint(1,5); m=R.randint(1,15); p=R.randint(1,4)
    A=Matrix(n,m,[R.randint(-4,4) for _ in range(n*m)]); B=Matrix(n,p,[R.randint(-4,4) for _ in range(n*p)]); AB=A.row_join(B)
    old=Lattice(A); new=ExtendedLattice(old,B); full=Lattice(AB)
    stats['systems']+=1; stats['raw_columns']+=m+p; stats['reused_columns']+=new.r+p
    for j in range(8):
        s=[R.randint(-10,10) for _ in range(n)]; d=AB*Matrix([R.randint(-5,5) for _ in range(m+p)]) if j%2==0 else Matrix([R.randint(-10,10) for _ in range(n)])
        t=ints(Matrix(s)+d); c=new.query(s,t); f=full.query(s,t)
        assert verify(AB,s,t,c); assert verify(AB,s,t,f); assert (c['kind']=='path')==(f['kind']=='path')==ref_member(AB,d)
        if c['kind']=='modular' and f['kind']=='modular': assert c['modulus']==f['modulus']
        stats['queries']+=1;stats[c['kind']]+=1
assert not verify([[2]],[0],[1],dict(kind='path',counts=[0.5]))
assert not verify([[2]],[0],[1],dict(kind='modular',row=[0.5],modulus=2))
with open('reuse_results.json','w') as f:json.dump(dict(stats),f,indent=2)
print(dict(stats))
