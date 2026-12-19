"""Executable B editor programs and a bounded, external composition search."""
from self_edit import *
from request_edit import split,cost
from distinguish_growth import interpret
from collections import Counter
from itertools import islice
from verdicts import table

def primitives(a,g):
    bank={}
    for act,child in edits(a,g):
        if child in bank:continue
        if act[0]=='fresh':
            bank[child]=a.call('clone',a.atom(act[1]),a.atom('input'))
        else:
            bank[child]=a.call('write',a.datum(act[1]),a.atom(act[2]),a.atom('input'))
    return list(bank.values())

def depth(prog):
    return 0 if prog.kind=='atom' else 1+depth(prog.args[-1])

def compose_editor(a,outer,inner):
    # Graft into the input of a first-order editor program.
    for pos,x in sites(outer):
        if x is a.atom('input'):
            return put(a,outer,pos,inner)
    raise ValueError('no input')

def execute(a,prog,g,counter):
    if prog is a.atom('input'):return g
    if prog.op not in ('clone','write'):raise ValueError('unknown instruction')
    parent=execute(a,prog.args[-1],g,counter)
    counter['instructions']+=1
    for action,child in edits(a,parent):
        if prog.op=='clone' and action[0]=='fresh' and action[1]==prog.args[0].atom:
            return child
        if prog.op=='write' and action[0]=='copy' and action[1]==a.value(prog.args[0]) and action[2]==prog.args[1].atom:
            return child
    raise ValueError('unavailable primitive')

class World:
    def __init__(self,a,tables):
        self.a=a
        self.tables=tables
        self.full=(1<<len(tables))-1
        self.score=packed(tables)
        self.mask={}
        self.grammars={}
    def laws(self,g):
        if g not in self.grammars:
            bank=expand(self.a,g,2)
            eqs={canonical(self.a,x,y) for x,y in combinations(bank,2)}
            laws=sorted(eqs,key=lambda t:repr(raw(t)))
            for law in laws:
                if law not in self.mask:self.mask[law]=self.score(law)
            self.grammars[g]=laws
        return self.grammars[g]
    def resolve(self,g,i,j,stats):
        for law in self.laws(g):
            stats['law_comparisons']+=1
            bits=self.mask[law]
            if (bits>>i^bits>>j)&1:
                return law
        return None
    def ask(self,g,bad):
        sets=split([self.full],sorted(set(self.mask[t] for t in self.laws(g))))
        mixed=[s for s in sets if s&bad and s&~bad]
        mixed.sort(key=lambda s:-min((s&bad).bit_count(),(s&~bad).bit_count()))
        def sample(mask):
            ids=[i for i in range(len(self.tables)) if mask>>i&1]
            return [ids[i*(len(ids)-1)//3] for i in range(4)] if len(ids)>4 else ids
        queries=[]
        for s in mixed:
            for i,j in product(sample(s&~bad),sample(s&bad)):
                queries.append(self.a.call('distinguish',g,self.a.atom(i),self.a.atom(j)))
        return queries,len(mixed),cost(sets,bad)

def solve(w,request,mode,stored=(),budget=11,maxdepth=3):
    a=w.a
    g,b,c=request.args
    i,j=b.atom,c.atom
    counter=Counter()
    seen={g}
    result=dict(stats=counter,solved=False)
    def attempt(h,p,phase):
        if h in seen:
            counter['duplicates']+=1
            return False
        seen.add(h)
        counter['grammars']+=1
        law=w.resolve(h,i,j,counter)
        if law is None:return False
        v=[interpret(law,w.tables[k]) for k in (i,j)]
        insist(v[0]!=v[1])
        result.update(solved=True,law=raw(law),truth=v,phase=phase,program=p,grammar=h)
        return True
    if mode=='direct':
        queue=deque([(g,0)])
        while queue:
            curr,n=queue.popleft()
            if n>=maxdepth:continue
            for _,h in edits(a,curr):
                counter['instructions']+=1
                if h in seen:continue
                if attempt(h,None,'direct') or counter['grammars']>=budget:return result
                queue.append((h,n+1))
        return result
    prim=primitives(a,g)
    def try_program(p,phase):
        counter['programs']+=1
        try:h=execute(a,p,g,counter)
        except ValueError:
            counter['invalid']+=1
            return None
        if h in seen:
            counter['duplicates']+=1
            return None
        attempt(h,p,phase)
        return h
    for p in stored:
        if depth(p)>maxdepth:continue
        try_program(p,'memory')
        if result['solved'] or counter['grammars']>=budget:return result
    if mode=='only':return result
    # Cached but neutral results may need to be expanded in the fallback pass.
    expanded={g}
    queue=deque(prim)
    while queue:
        p=queue.popleft()
        if depth(p)>maxdepth:continue
        h=try_program(p,'cold')
        if result['solved'] or counter['grammars']>=budget:return result
        if h is None and stored:
            try:h=execute(a,p,g,counter)
            except ValueError:continue
        if h is None or h in expanded:continue
        expanded.add(h)
        if mode=='compose' and depth(p)<maxdepth:
            counter['neutral_expanded']+=1
            for outer in prim:
                queue.append(compose_editor(a,outer,p))
                counter['grafts']+=1
    return result

def serial(a,r):
    d=dict(r)
    for k in ('program','grammar'):
        if d.get(k) is not None:d[k]=a.pack(d[k])
    return d

def sweep(w,queries,mode,memory=(),budget=11,learn=False):
    a=w.a
    cache=list(memory)
    counts=Counter()
    rows=[]
    for q in queries:
        r=solve(w,q,mode,cache,budget)
        counts.update(r['stats'])
        if r['solved']:
            counts['solved']+=1
            counts[r['phase']]+=1
            if learn and depth(r['program'])>1 and r['program'] not in cache:
                cache.append(r['program'])
                if len(cache)>4:cache.pop(0)
        rows.append(serial(a,r))
    return dict(totals=dict(counts),rows=rows),cache

def online(w,g,bad):
    a=w.a
    memory=[]
    history=[]
    remaining=3
    while True:
        qs,mixed,err=w.ask(g,bad)
        row=dict(grammar=a.pack(g),mixed=mixed,minimum_errors=err,requests=len(qs),attempts=[])
        history.append(row)
        if not qs or not remaining:break
        for q in qs:
            r=solve(w,q,'compose',memory,maxdepth=remaining)
            row['attempts'].append([a.pack(q),serial(a,r)])
            if r['solved']:
                h=r['grammar']
                insist(set(w.laws(g))<=set(w.laws(h)))
                g=h
                remaining-=depth(r['program'])
                if depth(r['program'])>1:memory.append(r['program'])
                break
        else:break
    return history

def train():
    a=Arena()
    c1=load_c1(a)
    seed=start(a,c1)
    tables=list(small())
    bad=requests(c1,tables)[0]
    w=World(a,tables)
    qs,mixed,err=w.ask(seed,bad)
    insist(not w.ask(seed,0)[0])
    print('training',len(qs),mixed,err,flush=True)
    data=dict(requests=[a.pack(q) for q in qs],mixed=mixed,minimum_errors=err)
    for label,mode in [('primitive','single'),('direct','direct'),('composed','compose'),('learning','compose')]:
        data[label],cache=sweep(w,qs,mode,learn=label=='learning')
        print(label,data[label]['totals'],flush=True)
    save('editor_bank.json',a.pack(a.call('editor',*cache)))
    print('saved depths',list(map(depth,cache)))
    data['online']=online(w,seed,bad)
    print('online',[(r['mixed'],r['minimum_errors'],len(r['attempts'])) for r in data['online']])
    save('editor_fit.json',data)
if __name__=='__main__':train()
