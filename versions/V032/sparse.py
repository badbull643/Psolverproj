from run import *
from functools import reduce
def compose(f,images):
    output=Poly(0,*X,t,domain=QQ)
    powers={}
    for indices,c in f.terms():
        term=Poly(c,*X,t,domain=QQ)
        for j,d in enumerate(indices):
            if d:
                if (j,d) not in powers:
                    powers[j,d]=images[j]**d
                term*=powers[j,d]
        output+=term
    return output
def flow_sparse(v,F):
    h=[Poly(x,*X,t,domain=QQ) for x in X]
    term=v
    for step in range(1,8):
        if all(p.is_zero for p in term):
            back=[Poly(p.as_expr().subs(t,-t),*X,t,domain=QQ) for p in h]
            for f in F:
                assert compose(f,h).as_expr()==f.as_expr()
            for x,p in zip(X,h):
                assert compose(p,back+[Poly(t,*X,t,domain=QQ)]).as_expr()==x
            return [str(p.as_expr()) for p in h]
        if step==7:
            break
        h=[a+Poly(t**step*b.as_expr()/factorial(step),*X,t,domain=QQ) for a,b in zip(h,term)]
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
            answer=flow_sparse(v,P)
            fields.append([list(map(lambda f:str(f.as_expr()),v)),answer])
        out[k]=[fields,time.perf_counter()-start]
        print(k,len(fields),sum(bool(r[1]) for r in fields),flush=True)
    json.dump(out,open('sparse.json','w'))
