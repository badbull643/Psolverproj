from engine import *
import json,collections,hashlib,statistics
from time import perf_counter_ns
from itertools import product

def normalise(c):
    f=c['family'];v=c['input']
    if f=='bits':return bitwise(*v)
    if f=='pieces':return pieces(*v)
    if f=='coins':return Integer((tuple(v[0]),),(0,),(v[1],))
    if f=='integer':A,s,t,r,g=v;return Integer(tuple(map(tuple,A)),tuple(s),tuple(t),r,g)
    return None

def verify_adapters():
    count=0
    for n in range(2,5):
        for u in product('01',repeat=n):
            s=''.join(u);p=bitwise(s,s);want=set()
            for i in range(n):
                for j in range(n):
                    if i!=j:
                        a,b=map(int,(s[i],s[j]));v=list(s);v[i]=str(a|b);v[j]=str(a^b);want.add(encode_binary(''.join(v)))
            assert {r.apply(p.s) for r in p.rules if r.enabled(p.s)}==want;count+=1
        for u in product('_LR',repeat=n):
            s=''.join(u);p=pieces(s,s);want=set()
            for i,c in enumerate(s):
                j=i+(-1 if c=='L' else 1)
                if c!='_' and 0<=j<n and s[j]=='_':v=list(s);v[i],v[j]=v[j],v[i];want.add(encode_pieces(''.join(v)))
            assert {r.apply(p.s) for r in p.rules if r.enabled(p.s)}==want;count+=1
    return count

def main():
    raw=open('benchmark.json','rb').read();assert hashlib.sha256(raw).hexdigest()==open('BENCHMARK.sha256').read().split()[0]
    cases=json.loads(raw);out=[];adapters=verify_adapters();methods={'adaptive':Dispatcher(cap=1000,cache=False),'direct':Dispatcher(cap=1000,cache=False,mode='direct'),'bfs':Dispatcher(cap=1000,cache=False,mode='bfs')}
    for c in cases:
        start=perf_counter_ns();p=normalise(c);encoding_ns=perf_counter_ns()-start
        rec=dict(case=c,encoding_ns=encoding_ns,results={})
        for k,d in methods.items():
            r=d.solve(p);expected=c['expected'];status=r['status'];correct=status==('REACHABLE' if expected else 'UNREACHABLE') if expected is not None else status=='UNKNOWN'
            assert status=='UNKNOWN' or correct,(c,k,r)
            rec['results'][k]=dict(r,correct=correct)
        out.append(rec)
    # Repeated queries with cached rule representations, same frozen suite.
    reuse={}
    for name,cache in [('cold',False),('cached',True)]:
        d=Dispatcher(cap=1000,cache=cache);rs=[]
        for c in cases:
            if c['family']!='coins':continue
            p=normalise(c);r=d.solve(p);assert r['status']==('REACHABLE' if c['expected'] else 'UNREACHABLE');rs.append(r)
        reuse[name]={'queries':len(rs),'search_ns':sum(x['search_ns'] for x in rs),'verify_ns':sum(x['verify_ns'] for x in rs),'cached_representations':len(d.library)}
    # Independent concrete replay for all positive/negative Boolean certificates on n<=8.
    concrete_checks=0;tamper_checks=0
    for rec in out:
        p=normalise(rec['case']);c=rec['results']['adaptive']['certificate'];k=c['kind']
        if isinstance(p,Boolean) and p.n<=8 and k in ('conservation','inductive'):
            if k=='conservation':
                pred=lambda x:sum((x&m)==m for m in c['poly'])%2
                assert pred(p.s)!=pred(p.t) and all(pred(x)==pred(r.apply(x)) for x in range(1<<p.n) for r in p.rules if r.enabled(x))
            else:
                pred=lambda x:lift(c['features'],x) in c['reach']
                assert pred(p.s) and not pred(p.t) and all(not pred(x) or pred(r.apply(x)) for x in range(1<<p.n) for r in p.rules if r.enabled(x))
            concrete_checks+=1
        if isinstance(p,Boolean) and k in NO:
            bad=dict(c)
            if k=='conservation':bad['poly']=[]
            elif k=='inductive':bad['reach']=[]
            elif k=='bool_cut':bad['states']=[]
            assert not verify(p,bad);tamper_checks+=1
        if isinstance(p,Integer) and k in ('counts','signed_counts','buffered','signed_buffered') and p.s!=p.t:
            assert not verify(p,dict(c,counts=[0]*len(c['counts'])));tamper_checks+=1
    summary={}
    for name in methods:
        summary[name]={}
        for group in ['all','public_decision_projection','public','public_unsupported','synthetic','regression']:
            rr=[r['results'][name] for r in out if group=='all' or r['case']['group']==group]
            summary[name][group]={'n':len(rr),'verdicts':dict(collections.Counter(x['status'] for x in rr)),'certificates':dict(collections.Counter(x['certificate']['kind'] for x in rr)),'search_ms':sum(x['search_ns'] for x in rr)/1e6,'verify_ms':sum(x['verify_ns'] for x in rr)/1e6}
    result=dict(summary=summary,reuse=reuse,adapter_checks=adapters,concrete_certificate_checks=concrete_checks,tamper_checks=tamper_checks,encoding_ms=sum(r['encoding_ns'] for r in out)/1e6,records=out)
    json.dump(result,open('results.json','w'),indent=2);print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__':main()
