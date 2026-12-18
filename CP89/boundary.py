"""External existence check on the remaining pair, never supplied to search."""
from run import *
from itertools import product
from psolver import finite

def check():
    row=next(tasks())[0]
    fs=row['table'],row['other']
    for arity in [2,3,4]:
        names=['p'+str(i) for i in range(arity)]
        vectors=list(zip(*product(range(4),repeat=arity)))
        layers=[[],[(x,v,v) for x,v in zip(names,vectors)]]
        seen=[{v:item for item,v,_ in layers[1]} for _ in fs]
        for k in range(2,8):
            new=[]
            for i in range(1,k):
                for (l,*xs),(r,*ys) in product(layers[i],layers[k-i]):
                    vs=[tuple(f[x][y] for x,y in zip(u,v)) for f,u,v in zip(fs,xs,ys)]
                    match=[d.get(v) for d,v in zip(seen,vs)]
                    op=['F',l,r]
                    if bool(match[0])!=bool(match[1]):
                        law=['=',op,match[0] or match[1]]
                        for name in reversed(names):law=['A',name,law]
                        a=lab.Arena()
                        b=lab.make(a,law)
                        values=[finite.interpret(b,f) for f in fs]
                        assert values[0]!=values[1]
                        return dict(arity=arity,leaves=k,law=law,values=values)
                    if not match[0]:
                        new.append((op,*vs))
                        for d,v in zip(seen,vs):d[v]=op
            layers.append(new)
            if not new or len(seen[0])>2000:break

if __name__=='__main__':print(json.dumps(check()))
