"""Use the same B search-template inducer on scoped proof traces."""
from cp81_experiment import L, O, C, U, Invalid, write, digest
from psolve import terms as T
from collections import deque

STEPS=('select/left','select/right')


def make(a,domain,word,salt):
    x,y,s=(T.var(c+str(salt)) for c in 'xys')
    g={'order':x<y,'membership':T.member(x,s),'equality':x+y==s}[domain]
    premise=g
    for i,side in enumerate(reversed(word)):
        other=T.member(T.var('d'+str(i)),s)
        premise=(premise & other) if side=='L' else (other & premise)
    return C.task(a,a.term(g),C.context(a,(a.term(premise),)))


def derive(a,m,p,scope):
    m.pay('sym_step')
    if p.op=='lab/read':
        i,=O.need(p,'lab/read',1)
        ps,_=C.parts(a,scope)
        if type(i.atom) is not int or not 0<=i.atom<len(ps):
            raise Invalid('missing premise')
        t=C.task(a,ps[i.atom],scope)
        return t,C.proof(a,t,'context-assumption',(i,),())
    if p.op not in STEPS:
        raise Invalid('invalid projection')
    source,proof=derive(a,m,p.args[0],scope)
    s=source.args[0]
    i=STEPS.index(p.op)
    g=O.need(s,'term/and',2)[i]
    t=C.task(a,g,scope)
    return t,C.proof(a,t,'context-conjunct',(s,a.atom(i)),(proof,))


def find(lab,t):
    a,m=lab.a,lab.m
    root=lab.read(0)
    queue=deque([root])
    tried=set()
    def candidates():
        for p in lab.programs:
            yield p,None,None
        for job in sorted(lab.generators,key=lab.score,reverse=True):
            for step in STEPS:
                coord=a.call(step,root)
                yield lab.instantiate(job,coord),job,coord
        while queue:
            p=queue.popleft()
            yield p,None,None
            for step in STEPS:
                queue.append(a.call(step,p))
    for p,j,coord in candidates():
        m.pay('sym_choice')
        if p in tried:
            continue
        tried.add(p)
        before=m.paid
        try:
            n,proof=derive(a,m,p,t.args[1])
            if n is not t:
                continue
            C.replay(a,m,t,proof)
            source='reuse' if p in lab.programs else ('search' if j else 'primitive')
            if j:
                lab.outcomes[j]+=1
            lab.record(p,source,j)
            return dict(proof=a.pack(proof),source=source,program=a.pack(p),
                        job=a.pack(j) if j else None,coordinate=a.pack(coord) if coord else None)
        except Invalid:
            continue
        finally:
            if j:
                lab.expense[j]+=m.paid-before


def run():
    data={}
    for mode in ('cold','passive','once','full'):
        m=U.Meter(10000000)
        a=O.Arena(m)
        lab=L.Lab(a,m,mode)
        rows=[]
        for i,word in enumerate(['R','RL','RRL','LRRL','RLRRL','RRLRRL','LRRLRRL']):
            # Prefix extension corresponds to replacing a premise read.
            for domain in ('membership','order','equality'):
                before=m.paid
                m.cap=before+120000
                counts=m.count.copy()
                try:
                    ans=find(lab,make(a,domain,word,i))
                except U.Exhausted:
                    ans=None
                rows.append(dict(word=word,domain=domain,salt=i,result=ans,
                                 paid=m.paid-before,ledger=dict(m.count-counts)))
        data[mode]=rows
    return data


if __name__=='__main__':
    data=run()
    for k,rows in data.items():
        print(k,sum(bool(z['result']) for z in rows),sum(z['paid'] for z in rows),
              [z['result']['source'] if z['result'] else '-' for z in rows[::3]])
    write('cp81_symbolic_results.json',dict(hashes={p:digest(p) for p in
          ('cp81_symbolic.py','full_engine/psolve/b_laboratory.py')},data=data))
