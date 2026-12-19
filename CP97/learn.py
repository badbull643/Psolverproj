"""Search for class edits by replaying past and subsequent jobs separately."""
import argparse
from functools import lru_cache
from refine import (Arena, Bench, FIELDS, HERE, LIMIT, Random, changes, context,
                    evaluate, execute, expressions, json, np, observe, order,
                    overhead, raw, size, training, use)
from views import apply_op


class Game:
    def __init__(self,a):
        pool,labels,self.p,self.q,episodes=training(a)
        self.a,self.n=a,len(pool)
        self.start=[labels]*len(episodes)
        self.orders=[]
        self.history=[]
        self.outcomes=[]
        for i,(past,future) in enumerate(episodes):
            plan,_=use(pool,labels,self.p,self.q,order(self.n,97100+i))
            self.history.append(observe(Bench(a,past,pool),plan))
            self.orders.append(order(self.n,97200+i))
            b=Bench(a,future,pool)
            # All future outcomes stay inside the scoring function.
            grid=np.array([[b.trial(t,j)[:2] for j in range(self.n)]
                           for t in future],dtype=np.int64)
            self.outcomes.append(tuple(grid.transpose(2,0,1)))
        self.history_checks=sum(int(h['trials'].sum()) for h in self.history)
        self.baseline=self.score(self.start,a.call('revision'))[0]

    @lru_cache(None)
    def policy(self,k,count):
        env=dict(key=k,count=count)
        return evaluate(self.p,env),max(1,evaluate(self.q,env))

    @lru_cache(24000)
    def trial(self,j,labels):
        # Equivalent CP96 scheduler, stopping expansion at the scored prefix.
        groups={}
        for i in self.orders[j]:
            groups.setdefault(labels[i],[]).append(i)
        plan=[]
        rounds=0
        for k,ms in groups.items():
            price,take=self.policy(k,len(ms))
            plan.append((price,take,ms))
            rounds=max(rounds,(len(ms)-1)//take+1)
        plan.sort(key=lambda x:x[0])
        prefix=[]
        for r in range(rounds):
            for _,take,ms in plan:
                prefix.extend(ms[r*take:(r+1)*take])
                if len(prefix)>=LIMIT:break
            if len(prefix)>=LIMIT:break
        ids=prefix[:LIMIT]
        ok,cost=self.outcomes[j]
        hits=ok[:,ids]
        solved=hits.any(axis=1)
        count=np.where(solved,hits.argmax(axis=1)+1,LIMIT)
        work=int(((cost[:,ids]+1)*(np.arange(LIMIT)<count[:,None])).sum())
        k=len(groups)
        bill=self.n+k+k*(size(self.p)+size(self.q))+k*k.bit_length()+self.n+k*rounds
        return int(solved.sum()),work+bill

    def score(self,states,program):
        hits=work=0
        for j,state in enumerate(states):
            n,c=self.trial(j,state)
            hits+=n
            work+=c
        extra=overhead(program,self.n*len(states),self.history_checks)
        return hits,work+extra,extra

    def check(self,program,states):
        for i,(labels,hist) in enumerate(zip(states,self.history,strict=True)):
            assert labels==execute(self.start[i],hist,program)
            ids,over=use(range(self.n),labels,self.p,self.q,self.orders[i])
            ok,cost=self.outcomes[i]
            work=over
            solved=0
            for row in range(len(ok)):
                for k in ids[:LIMIT]:
                    work+=int(cost[row,k])+1
                    if ok[row,k]:
                        solved+=1
                        break
            assert (solved,work)==self.trial(i,labels)


def fit(a,game):
    rng=Random(97300)
    bank=expressions(a,FIELDS,97301,1)
    states=game.start
    program=a.call('revision')
    log=[]
    def quality(s):
        hits,total,_=s
        return max(0,game.baseline-hits),total/max(1,hits)
    for stage in range(5):
        envs=[context(s,h) for s,h in zip(states,game.history)]
        env={k:np.stack([e[k] for e in envs]) for k in FIELDS}
        @lru_cache(None)
        def value(t):
            if t.kind=='atom':
                return env[t.atom] if type(t.atom) is str else np.int64(t.atom)
            return apply_op(t.op,*map(value,t.args))
        guards={}
        writers={}
        for p in bank:
            v=np.broadcast_to(value(p),env['key'].shape)
            if (v>0).any():
                guards.setdefault((v>0).tobytes(),p)
            writers.setdefault(v.tobytes(),p)
        gs,ws=list(guards.values()),list(writers.values())
        before=game.score(states,program)
        seen={}
        def propose(g,w):
            labels=np.where(value(g)>0,value(w),env['key'])
            key=labels.tobytes()
            prop=a.call('revision',*program.args,a.call('assign',g,w))
            if key in seen and size(seen[key][1])<=size(prop):return
            new=list(map(tuple,labels.tolist()))
            if new==states:return
            result=game.score(new,prop)
            seen[key]=(quality(result),prop,result)
        for _ in range(650):
            propose(rng.choice(gs),rng.choice(ws))
        # Recombine parts of the best proposals. No split, merge or save
        # condition other than the measured score of the complete program.
        for _,prop,_ in sorted(seen.values(),key=lambda v:v[0])[:8]:
            g,w=prop.args[-1].args
            for _ in range(24):
                propose(g,rng.choice(ws))
                propose(rng.choice(gs),w)
        winner=min(seen.values(),key=lambda v:v[0],default=None)
        accept=winner is not None and winner[0]<quality(before)
        record=dict(stage=stage,considered=len(seen),before=before,accepted=accept)
        if accept:
            _,program,score=winner
            new=[execute(s,h,a.call('revision',program.args[-1])) for s,h in zip(states,game.history)]
            record.update(rule=raw(program.args[-1]),score=score,
                          transitions=[changes(x,y) for x,y in zip(states,new)])
            states=new
            game.check(program,states)
            assert game.score(states,program)==score
        log.append(record)
        print(stage,len(seen),before,record.get('rule'),record.get('score'),flush=True)
        value.cache_clear()
        seen.clear()
        if not accept:break
    return dict(state=a.pack(program),program=raw(program),log=log)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    a=Arena()
    data=fit(a,Game(a))
    file=HERE/'model.json'
    content=json.dumps(data,separators=(',',':'))+'\n'
    if args.verify:
        if file.read_text()!=content:raise ValueError('discovery mismatch')
    else:file.write_text(content)


if __name__=='__main__':
    main()
