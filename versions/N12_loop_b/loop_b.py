"""Certified template growth pilot; no model inference or generated code."""
from conservation_base import *
from composition import direct,query_direct,subst
from engine import Boolean,Dispatcher,verify
from run_benchmark import normalise
from freeze_loop import dec
from itertools import permutations
from collections import Counter
from pathlib import Path
from time import perf_counter_ns as now
import json,hashlib
ROOT=Path(__file__).resolve().parent
CAP=64;MAX_N=12;MAX_DEG=3

def read_locked(file,manifest):
    raw=(ROOT/file).read_bytes();assert hashlib.sha256(raw).hexdigest()==(ROOT/manifest).read_text().split()[0];return json.loads(raw)
def save(file,data):(ROOT/file).write_text(json.dumps(data,indent=2)+'\n')
def pfrom(d,q):return Boolean(d['n'],tuple(dec(r) for r in d['rules']),q['s'],q['t'])
def rename(poly,coords):return frozenset(sum(1<<coords[j] for j in bits(m)) for m in poly)
def canonical(poly):
    poly=frozenset(poly)-{0};u=0
    for m in poly:u|=m
    coords=list(bits(u));idx={j:i for i,j in enumerate(coords)};p=frozenset(sum(1<<idx[j] for j in bits(m)) for m in poly)
    return min(tuple(sorted(rename(p,perm))) for perm in permutations(range(len(coords)))),len(coords)
def discover(d):
    q=d['queries'][0];p=pfrom(d,q);assert not q['reachable'];records=[]
    for deg in range(1,5):
        start=now();r=synth(p.n,deg,p.rules,p.s,p.t);r['elapsed_ns']=now()-start;records.append(r)
        if r['status']=='PROVED_UNREACHABLE':
            poly=r['polynomial'];template,arity=canonical(poly)
            assert verify(p,{'kind':'conservation','poly':poly}) and records[0]['status']=='NO_CONSERVATION_SEPARATOR'
            return dict(id=d['id'],family=d['family'],poly=list(template),arity=arity,degree=deg,records=records)
    raise AssertionError('training failure')
class Library:
    def __init__(self,items):self.items=items;self.cache={};self.checks=Counter();self.ns=0
    def compile(self,p,item):
        k=(p.n,p.rules,item['id']);a=item['arity'];poly=frozenset(item['poly'])
        if k in self.cache:return self.cache[k]
        start=now();out=[];seen=set()
        if a<=p.n<=MAX_N:
            sample=sorted({0,(1<<p.n)-1,*[1<<i for i in range(p.n)],*[(1<<i)|(1<<j) for i in range(p.n) for j in range(i+1,p.n)]})
            transitions=[(x,r.apply(x)) for x in sample for r in p.rules if r.enabled(x)]
            for coords in permutations(range(p.n),a):
                f=rename(poly,coords)
                if f in seen:continue
                seen.add(f);self.checks['instances']+=1
                if any(ev(f,x)!=ev(f,y) for x,y in transitions):self.checks['prefilter_rejected']+=1;continue
                self.checks['symbolic_tests']+=1
                if all(not mul(r.guard,subst(f,r)^f) for r in p.rules):out.append(f)
        self.cache[k]=out;self.ns+=now()-start;return out
    def shortcut(self,p):
        if not isinstance(p,Boolean):return None
        for item in self.items:
            for f in self.compile(p,item):
                if ev(f,p.s)!=ev(f,p.t):
                    cert=dict(kind='conservation',poly=sorted(f));assert verify(p,cert)
                    return dict(item=item['id'],certificate=cert)
        return None

def expected(reach):return 'REACHABLE' if reach else 'UNREACHABLE'
def augmented(p,L,d):
    start=now();s=L.shortcut(p)
    if s:return dict(status='UNREACHABLE',certificate=s['certificate'],item=s['item'],elapsed_ns=now()-start)
    r=d.solve(p);return dict(status=r['status'],certificate=r['certificate'],item=None,elapsed_ns=now()-start)
def cold(p,cache,d):
    start=now();key=(p.n,p.rules)
    if key not in cache:
        fs=tuple(frozenset({m}) for m in features(p.n,MAX_DEG));b,_=direct(p.rules,fs);cache[key]=(b,fs)
    b,fs=cache[key];f=query_direct(b,fs,p.s,p.t)
    if f is not None:
        c=dict(kind='conservation',poly=sorted(f));assert verify(p,c);return dict(status='UNREACHABLE',certificate=c,elapsed_ns=now()-start)
    r=d.solve(p);return dict(status=r['status'],certificate=r['certificate'],elapsed_ns=now()-start)
def regress(items,old):
    L=Library(items);d=Dispatcher(cap=1000,cache=True);base=Dispatcher(cap=1000,cache=True);hits=Counter();cnt=Counter();start=now()
    for c in old:
        p=normalise(c);r=augmented(p,L,d);b=base.solve(p);e=c['expected']
        assert r['status']=='UNKNOWN' or (e is not None and r['status']==expected(e))
        assert b['status']=='UNKNOWN' or r['status']==b['status']
        if r['item']:hits[r['item']]+=1
        cnt[r['status']]+=1
    return dict(queries=len(old),verdicts=cnt,hits=hits,elapsed_ns=now()-start,checks=L.checks)
def main():
    data=read_locked('split.json','SPLIT.sha256');old=read_locked('benchmark.json','BENCHMARK.sha256')
    items=[discover(d) for d in data if d['split']=='train'];save('candidates.json',items)
    print('discovery',[(i['family'],i['poly'],i['degree']) for i in items],flush=True)
    promoted=[];ledger=[]
    for item in items:
        start=now();reg=regress([item],old);L=Library([item]);transfers=[]
        for d in data:
            if d['split']!='validation':continue
            for q in d['queries']:
                p=pfrom(d,q);r=L.shortcut(p)
                if r:
                    assert not q['reachable'];transfers.append(dict(system=d['id'],query=q,certificate=r['certificate']))
        keep=bool(transfers);ledger.append(dict(item=item['id'],family=item['family'],regression=reg,validation_transfers=transfers,promoted=keep,gate_ns=now()-start))
        if keep:promoted.append({k:v for k,v in item.items() if k!='records'})
        print('promotion',item['family'],keep,'validation hits',len(transfers),'regression',reg['verdicts'],flush=True)
    save('promotion_ledger.json',ledger);save('library.json',promoted)
    (ROOT/'LIBRARY.sha256').write_text(hashlib.sha256((ROOT/'library.json').read_bytes()).hexdigest()+'  library.json\n')
    final_reg=regress(promoted,old);save('combined_regression.json',final_reg)
    L=Library(read_locked('library.json','LIBRARY.sha256'));d=Dispatcher(cap=CAP,cache=True);b=Dispatcher(cap=CAP,cache=True);c=Dispatcher(cap=CAP,cache=True);cache={};rows=[]
    for system in data:
        if system['split']!='holdout':continue
        for q in system['queries']:
            p=pfrom(system,q);start=now();br=b.solve(p);br=dict(status=br['status'],certificate=br['certificate'],elapsed_ns=now()-start)
            ar=augmented(p,L,d);cr=cold(p,cache,c)
            for r in (br,ar,cr):assert r['status']=='UNKNOWN' or r['status']==expected(q['reachable'])
            assert br['status']=='UNKNOWN' or ar['status']==br['status']
            if ar['item']:
                poly=ar['certificate']['poly'];f=lambda x:sum((m&x)==m for m in poly)%2
                assert f(p.s)!=f(p.t) and all(f(x)==f(r.apply(x)) for x in range(1<<p.n) for r in p.rules if r.enabled(x))
            rows.append(dict(system=system['id'],family=system['family'],q=q,base=br,learned=ar,cold_degree3=cr))
        print('heldout',system['id'],system['family'],[(r['base']['status'],r['learned']['status'],r['cold_degree3']['status'],r['learned']['item']) for r in rows if r['system']==system['id']],flush=True)
    summary={}
    for method in ('base','learned','cold_degree3'):
        summary[method]=dict(verdicts=Counter(r[method]['status'] for r in rows),elapsed_ns=sum(r[method]['elapsed_ns'] for r in rows))
    summary['shortcut_hits']=Counter(r['learned']['item'] for r in rows if r['learned']['item']);summary['rescues']=sum(r['base']['status']=='UNKNOWN' and r['learned']['status']!='UNKNOWN' for r in rows)
    summary['checks']=L.checks;summary['library_compile_ns']=L.ns;summary['training_ns']=sum(r['elapsed_ns'] for i in items for r in i['records']);summary['candidate_gate_ns']=sum(i['gate_ns'] for i in ledger);summary['combined_regression_ns']=final_reg['elapsed_ns']
    save('results.json',dict(summary=summary,rows=rows));print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
