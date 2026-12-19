from blind import search_panel,domains,checker,stream
from probe import problem
from primitive import require,verify
from lab import Arena
from itertools import product
from pathlib import Path
import json

def trial():
    rows=[]
    def test(label,p,expected=True,**args):
        result=search_panel(p,**args)
        require(bool(result['program'])==expected)
        if expected:
            verify(p,result['proof'])
        print(label,result['cached'],result['conversion'],result['whole'],expected)
        rows.append(dict(label=label,problem=p,options=args,result=result))
        return result['program']
    p=problem()
    base=test('blind',p)
    require(base==test('staged',p,staged=True))
    test('same budget',p,False,cap=13969)
    test('short',p,False,depth=2)
    q=problem()
    q['goal']=['D','c','a']
    test('false',q,False)
    q=problem()
    q['laws'][0][0]='implies'
    test('one way',q,False)
    q=problem()
    q['eq']=[]
    test('no law',q,False)
    q=problem()
    # Preserve the same witness vocabulary and number of actions.
    t=['*','?x','?y']
    q['eq']=[[t,t]]
    test('identity instead of associativity',q,False)
    q=problem()
    q['facts'].append(['D','c','d'])
    q['goal']=['D','a','d']
    test('longer',q,False)
    q=problem('H')
    q['goal'][1]=q['facts'][0][1]=['g','m']
    test('nested',q,saved=[base])
    a=Arena()
    saved=[base]
    for rev,swap in [(True,False),(False,True)]:
        q=problem(reverse=rev)
        if swap:
            q['facts'].reverse()
        new=test('train',q,saved=saved.copy())
        saved.append(new)
    memory=[a.datum(t) for t in saved]
    saved=[a.value(b) for b in memory]
    q=problem('Z',reverse=True)
    q['facts'].reverse()
    test('unseen combination replay only',q,False,saved=saved,cap=0)
    pieces=[]
    for fields in zip(*saved):
        choices=[]
        for v in fields:
            if v not in choices:
                choices.append(v)
        pieces.append(choices)
    mixed=[list(t) for t in product(*pieces)]
    require(len(mixed)==8)
    combined=test('unseen recombination',q,saved=mixed,cap=0)
    require(combined not in saved)
    require(combined==test('unseen cold',q))
    # Check independent edits in all three parts against the original.
    ds=domains(p)
    accept,_,_=checker(p,ds)
    c,path,w=base
    i=ds[0].index(c)
    j=ds[2].index(w)
    for bad in [(i-1,path,j),(i,path[:-1],j),(i,path,j-1)]:
        require(accept(bad) is False)
    require(accept((i,path,j)) is True)
    file=Path(__file__).with_name('blind.json')
    data=json.dumps(rows,sort_keys=True,indent=2)+'\n'
    if file.exists():
        require(file.read_text()==data)
    else:
        file.write_text(data)
if __name__=='__main__':
    trial()
