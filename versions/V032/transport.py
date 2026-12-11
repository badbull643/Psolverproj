from run import *
from functools import reduce
def transport(v,F):
    for f in F:
        assert sum((f.diff(x)*q for x,q in zip(X,v)),poly(0)) .is_zero
    h=list(X)
    term=v
    for step in range(1,8):
        if all(p.is_zero for p in term):
            return list(map(str,h))
        if step==7:
            break
        h=[a+t**step*b.as_expr()/factorial(step) for a,b in zip(h,term)]
        term=[sum((p.diff(x)*q for x,q in zip(X,v)),poly(0)) for p in term]
    return None

if __name__=='__main__':
    out={}
    for k,values,_ in json.load(open('inputs.json')):
        start=time.perf_counter()
        P=[poly(f) for f in values]
        J=[[f.diff(x) for x in X] for f in P]
        fields=[]
        for row in minors(J):
            g=reduce(lambda a,b:a.gcd(b),row)
            v=[p.exquo(g) for p in row]
            answer=transport(v,P)
            fields.append([list(map(lambda f:str(f.as_expr()),v)),answer])
        out[k]=[fields,time.perf_counter()-start]
        print(k,len(fields),sum(bool(r[1]) for r in fields),flush=True)
    json.dump(out,open('transport.json','w'))
