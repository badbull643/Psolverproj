import sys,json,time,hashlib,statistics
from collections import defaultdict
from grammar import *
from controls import raw,semantic,refine
from pathlib import Path
now=time.perf_counter_ns
budgets=[4,16,64]
def write(p,x):
    s=json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
    Path(p).write_text(s)
def evaluate(V):
    A=list(V)
    for t in order:A.append(evalone(t,A))
    ties=raw(V)
    return [cuts(diag(x))&ties for x in A]
def learn(hits,n,individual=False):
    seq=[];used=set();left=(1<<(120*n))-1
    useful=[i for i in order if hits[i]]
    picks=[]
    if individual:useful.sort(key=lambda t:-hits[t].bit_count()/len(deps(t)))
    while len(seq)<64 and useful:
        best=0;win=None
        for t in useful:
            if t in used:continue
            missing=[u for u in deps(t) if u not in used]
            if len(missing)+len(seq)>64:continue
            if individual:win=t;break
            val=0
            for u in missing:val|=hits[u]
            rate=(val&left).bit_count()/len(missing)
            if rate>best:best=rate;win=t
        if win is None:break
        picks.append(win)
        for u in deps(win):
            if u not in used:
                seq.append(u);used.add(u);left&=~hits[u]
    for u in order:
        if len(seq)==64:break
        if u not in used:seq.append(u);used.add(u)
    return seq,picks
def predictions(hits,seq,rawmask):
    left=rawmask;out=[]
    for t in seq:
        out.append([(hits[t]&left).bit_count(),left.bit_count()])
        left&=~hits[t]
    return out
def train():
    data=[];start=now();clock=defaultdict(int)
    for f,i,V,s in inputs(False):
        a=now();h=evaluate(V);clock['evaluate']+=now()-a
        data.append((V,h))
    model={}
    for kind in ['pooled','bijection','function','other','individual']:
        a=now()
        block=[(V,h) for V,h in data if kind in ('pooled','individual',classify(V))]
        hits=[sum(H[t]<<(120*i) for i,(V,H) in enumerate(block)) for t in range(len(nodes))]
        mask=sum(raw(V)<<(120*i) for i,(V,H) in enumerate(block))
        seq,picks=learn(hits,len(block),kind=='individual')
        model[kind]=dict(n=len(block),seq=seq,picks=picks,labels=list(map(name,seq)),prob=predictions(hits,seq,mask))
        clock[kind]+=now()-a
    write('orders.json',model);clock['total']=now()-start;write('training_ns.json',clock)
    print(len(nodes),clock)
    for k,d in model.items():print(k,d['n'],d['labels'][:8],len(d['picks']))
def score(V,seq):
    values=dict(enumerate(V));m=0;ties=raw(V);trace=[]
    for t in seq:
        w=values[t]=evalone(t,values)
        m|=cuts(diag(w))&ties
        trace.append(m.bit_count())
    return trace
def randomseq(r):
    out={}
    while len(out)<64:
        for t in deps(r.choice(order)):out[t]=1
    return list(out)[:64]
def run():
    start=now()
    M=json.loads(Path('orders.json').read_text())
    out=[];clock=[];rand=Random(530003)
    def at(trace):return [trace[b-1] for b in budgets]
    for f,i,V,spec in inputs(True):
        rec=dict(family=f,i=i,V=V,spec=spec,kind=classify(V),ties=raw(V).bit_count())
        times={}
        def timed(k,fn,*args):
            t=now();v=fn(*args);times[k]=now()-t;return v
        H=timed('all',evaluate,V)
        ok,trace,layers=timed('semantic',semantic,V)
        union=0;witness=[]
        for cost,level in enumerate(levels[1:]):
            for t in level:
                if H[t]&~union:witness.append([t,H[t]&~union])
                union|=H[t]
            assert union.bit_count()==layers[cost][2]
        assert union==ok
        wl,rounds=timed('colour',refine,V)
        rec.update(possible=ok.bit_count(),certificate=witness,layers=layers,colour=wl.bit_count(),
                   rounds=rounds,colour_only=(wl&~ok).bit_count(),grammar_only=(ok&~wl).bit_count())
        scores={'semantic':at(trace)}
        seq,picks=timed('oracle_select',learn,H,1)
        rec['oracle_picks']=picks
        for key in ['short','individual','pooled','type','oracle','swap']:
            sched=order[:64] if key=='short' else seq if key=='oracle' else M[rec['kind'] if key in ['type','swap'] else key]['seq']
            D=[I,V[2],V[1]] if key=='swap' else V
            trace=timed(key,score,D,sched)
            scores[key]=at(trace)
            if key in ['type','pooled']:rec[key+'_trace']=trace
            for b in [4,16]:assert timed(key+str(b),score,D,sched[:b])==trace[:b]
        t=now()
        draws=[at(score(V,randomseq(rand))) for _ in range(32)]
        times['random32']=now()-t
        scores['random']=[sum(x)/32 for x in zip(*draws)]
        assert all(max(x)<=rec['possible'] for x in scores.values())
        rec.update(scores=scores,random32=draws)
        out.append(rec);clock.append(times)
        if i==23:print(f,'done',flush=True)
    write('test.json',out);write('testing_ns.json',dict(total=now()-start,rows=clock))
if __name__=='__main__':
    if not __debug__:raise ValueError('assertions required')
    {'train':train,'test':run}[sys.argv[1]]()
