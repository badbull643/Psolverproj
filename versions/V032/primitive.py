from run import *
from functools import reduce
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
            answer=flow(v,[p.as_expr() for p in P])
            fields.append([list(map(lambda f:str(f.as_expr()),v)),answer])
        out[k]=[fields,time.perf_counter()-start]
        print(k,len(fields),sum(bool(r[1]) for r in fields),flush=True)
    json.dump(out,open('primitive.json','w'))
