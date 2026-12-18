"""Generate fresh requests after each verified observation. No fixed request stream."""
from continuation import *
from self_edit import canonical,edits
from functools import lru_cache

class ActiveWorld(World):
    def __init__(self,a,tables):
        super().__init__(a,tables)
        self.extra={}
        self.m=Counter()
    def laws(self,g):
        return list(dict.fromkeys(super().laws(g)+list(self.extra)))
    def observe(self,t):
        if t not in self.mask:
            self.mask[t]=sum(int(truth(t,f,self.m))<<i for i,f in enumerate(self.tables))
            self.extra[t]=True

def live(retry=False):
    a=Arena()
    s=Session(a,'shared',[])
    logs=[]
    for n,family in [(4,list(conservative(4))),(5,sample5()),(6,samples(6,421)['minimum'])]:
        targets=requests(s.c1,family)[0]
        world=ActiveWorld(a,family)
        log=dict(n=n,size=len(family),steps=[])
        _,_,log['initial']=world.ask(s.seed,targets)
        for e in s.events:
            ans=e.args[3]
            if ans.op=='A':world.observe(ans)
        _,_,log['after_replay']=world.ask(s.seed,targets)
        attempted=set()
        pending=None
        for _ in range(8):
            queries,groups,err=world.ask(s.seed,targets)
            q=pending if pending is not None else next((q for q in queries if q not in attempted),None)
            if q is None:break
            attempted.add(q)
            i,j=[x.atom for x in q.args[1:]]
            task=a.call('separate',a.datum(family[i]),a.datum(family[j]))
            s.todo.append(task)
            ev=s.step(resume=pending is not None)
            pending=q if retry and len(ev.args[1].args)==LIMIT and ev.args[3] is a.atom(None) else None
            ans=ev.args[3]
            if ans.op=='A':
                insist(audit(a,task,ans))
                world.observe(ans)
            log['steps'].append(dict(pair=[i,j],answer=raw(ans),before=err,groups=groups,
                                     work=a.value(ev.args[4])))
        _,_,log['final']=world.ask(s.seed,targets)
        log['observation_work']=dict(world.m)
        print(n,log['initial'],log['after_replay'],log['final'],len(log['steps']))
        logs.append(log)
    save('live_resumed.json' if retry else 'live.json',logs)

def inspect_miss():
    a=Arena()
    c=readfile('continuation.json')['original']
    ids=set()
    for entry in c.values():
        done={row['task'] for row in entry['logs'] if row['answer'] is not None}
        ids.update({row['task'] for row in entry['logs']}-done)
    records=[]
    for idx in sorted(ids):
        task=order_tasks(a,'original')[idx]
        pair=tuple(map(a.value,task.args))
        seed=start(a,load_c1(a))
        bank=[seed]
        for _ in range(3):
            for g in bank.copy():
                for _,h in edits(a,g):
                    if h not in bank:bank.append(h)
        record=dict(task=idx,attempts=0)
        for g in sorted(bank,key=lambda g:-len(expand(a,g,2))):
            names=[t.atom for t in g.args[0].args[1:]]
            @lru_cache(None)
            def vector(t,f):
                if not t.args:
                    return tuple(v[names.index(t.atom)] for v in product(range(len(f)),repeat=len(names)))
                l,r=[vector(x,f) for x in t.args]
                return tuple(f[x][y] for x,y in zip(l,r))
            seen=[{},{}]
            for t in expand(a,g,3):
                record['attempts']+=1
                for i,f in enumerate(pair):
                    prev=seen[i].get(vector(t,f))
                    if prev is not None and vector(t,pair[1-i])!=vector(prev,pair[1-i]):
                        expr=canonical(a,t,prev)
                        insist(audit(a,task,expr))
                        record.update(law=raw(expr),truth=[interpret(expr,f) for f in pair])
                        break
                    seen[i][vector(t,f)]=t
                if 'law' in record:break
            if 'law' in record:break
        print(record)
        records.append(record)
    save('continuation_miss.json',records)
if __name__=='__main__':
    inspect_miss()
    live()
    live(True)
