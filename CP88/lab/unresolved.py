"""After observing the primary miss, expand only the unresolved comparison."""
from editor_test import *
from functools import lru_cache
from itertools import combinations_with_replacement
def main():
    a=Arena()
    panel=read('editor_holdout.json')['C1']
    tables=list(conservative(4))
    trace=[]
    for req,result in zip(panel['requests'],panel['compose']['rows']):
        if result['solved']:continue
        seed,b,c=a.unpack(req).args
        pair=[tables[k.atom] for k in (b,c)]
        generators=[seed]
        for k in range(3):
            for g in generators.copy():
                for _,child in edits(a,g):
                    if child not in generators:generators.append(child)
        g=max(generators,key=lambda x:len(expand(a,x,2)))
        @lru_cache(None)
        def run(t,f):
            if not t.args:
                return tuple(v[names.index(t.atom)] for v in product(range(len(f)),repeat=len(names)))
            l,r=map(lambda u:run(u,f),t.args)
            return tuple(f[x][y] for x,y in zip(l,r))
        names=[u.atom for u in g.args[0].args[1:]]
        for cost in range(2,6):
            bank=expand(a,g,cost)
            seen=[{},{}]
            found=None
            for idx,t in enumerate(bank):
                values=[run(t,f) for f in pair]
                for i in range(2):
                    prior=seen[i].get(values[i])
                    if prior is not None and run(prior,pair[1-i])!=values[1-i]:
                        eq=canonical(a,t,prior)
                        truth=[interpret(eq,f) for f in pair]
                        insist(truth[0]!=truth[1])
                        found=dict(law=raw(eq),truth=truth)
                        break
                    seen[i][values[i]]=t
                if found:break
            row=dict(cap=cost,terms=len(bank),tested=idx+1,answer=found)
            trace.append(row)
            print(row,flush=True)
            if found:break
        save('residual.json',dict(pair=pair,grammar=a.pack(g),tests=trace))
if __name__=='__main__':main()
