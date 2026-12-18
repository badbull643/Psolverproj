"""Swap any single subtree at equal addresses, ignoring field meanings."""
from itertools import permutations
from pathlib import Path
from lab import Arena
from primitive import require,verify
from blind import search_panel
from probe import problem
import json

def swaps(a,x,y):
    if x is y:
        return
    yield y
    if x.kind==y.kind and x.kind in ('tuple','list') and len(x.children)==len(y.children):
        for k,(left,right) in enumerate(zip(x.children,y.children)):
            for child in swaps(a,left,right):
                yield a.make(x.kind,x.children[:k]+(child,)+x.children[k+1:])

def main():
    a=Arena()
    problems=[]
    bank=[]
    for rev,swap in [(False,False),(True,False),(False,True),(True,True)]:
        p=problem(reverse=rev)
        if swap:
            p['facts'].reverse()
        problems.append(p)
        program=search_panel(p)['program']
        require(program is not None)
        bank.append(a.datum(program))
    rows=[]
    for i,p in enumerate(problems):
        others=[b for j,b in enumerate(bank) if i!=j]
        originals=[a.value(b) for b in others]
        require(search_panel(p,cap=0,saved=originals)['program'] is None)
        candidates=[]
        seen=set(others)
        for x,y in permutations(others,2):
            for b in swaps(a,x,y):
                if b not in seen:
                    seen.add(b)
                    candidates.append(a.value(b))
        result=search_panel(p,cap=0,saved=candidates)
        require(result['program']==a.value(bank[i]))
        verify(p,result['proof'])
        print(i,len(candidates),result['cached'])
        rows.append(dict(input=p,training=originals,candidates=candidates,result=result))
    path=Path(__file__).with_name('crossover.json')
    data=json.dumps(rows,sort_keys=True,indent=2)+'\n'
    if path.exists():
        require(path.read_text()==data)
    else:
        path.write_text(data)
if __name__=='__main__':
    main()
