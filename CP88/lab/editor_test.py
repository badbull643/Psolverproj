from editor_lab import *
from pathlib import Path
import json

def read(name):
    return json.loads(Path(__file__).with_name(name).read_text())

def conservative(n):
    # Every result is one of the operands. All n*(n-1) decisions independent.
    for mask in range(1<<(n*(n-1))):
        def f(i,j):
            if i==j:return i
            k=i*(n-1)+j-int(j>i)
            return i if mask>>k&1 else j
        yield table(n,f)

def commutes(f):
    return all(f[x][f[y][z]]==f[y][f[x][z]] for x,y,z in product(range(len(f)),repeat=3))

def replay(a,w,requests,rows,bad):
    for req,r in zip(requests,rows,strict=True):
        g,b,c=req.args
        i,j=b.atom,c.atom
        insist(not ((bad>>i)&1) and ((bad>>j)&1))
        insist(not w.resolve(g,i,j,Counter()))
        if not r['solved']:continue
        h=a.unpack(r['grammar'])
        if r['program'] is not None:
            program=a.unpack(r['program'])
            insist(execute(a,program,g,Counter()) is h)
        law=make(a,r['law'])
        insist(law in w.laws(h))
        lhs,rhs=[interpret(law,w.tables[k]) for k in (i,j)]
        insist(lhs!=rhs and [lhs,rhs]==r['truth'])

def run():
    a=Arena()
    c1=load_c1(a)
    seed=start(a,c1)
    bank=a.unpack(read('editor_bank.json'))
    memory=bank.args
    insist(len(memory)>0)
    try:execute(a,a.call('unknown',a.atom('input')),seed,Counter())
    except ValueError:pass
    else:raise AssertionError
    f=execute(a,memory[0],seed,Counter())
    try:execute(a,memory[0],f,Counter())
    except ValueError:pass
    else:raise AssertionError
    insist(execute(a,memory[0],seed,Counter()) is f)
    tables=list(conservative(4))
    insist(len(tables)==len(set(tables))==4096)
    w=World(a,tables)
    labels=[requests(c1,tables)[0],sum(1<<k for k,t in enumerate(tables) if not commutes(t))]
    panels={}
    for name,bad in zip(('C1','commuting'),labels):
        qs,mixed,err=w.ask(seed,bad)
        print(name,'qs',len(qs),'mixed',mixed,'err',err,'bad',bad.bit_count(),flush=True)
        panel=dict(requests=[a.pack(q) for q in qs],mixed=mixed,minimum_errors=err,negative=bad.bit_count())
        for label,mode,mem,cap in [('single','single',(),11),('direct','direct',(),11),('compose','compose',(),11),
                               ('only','only',memory,11),('warm','compose',memory,11),
                               ('cold3','compose',(),3),('warm3','compose',memory,3)]:
            d,_=sweep(w,qs,mode,mem,cap)
            replay(a,w,qs,d['rows'],bad)
            panel[label]=d
            print(label,d['totals'],flush=True)
        panels[name]=panel
    save('editor_holdout.json',panels)
if __name__=='__main__':run()
