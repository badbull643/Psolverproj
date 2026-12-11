"""Post-hoc diagnostics, NOT part of frozen primary experiment.
Use the same provably sound free-bit filter for learned and fresh methods.
"""
from loop_b import *
from engine import verify

def active(p):
    ident=identity(p.n);free=set()
    for r in p.rules:
        if r.guard!=ONE:continue
        diff=[i for i,(f,g) in enumerate(zip(r.outputs,ident)) if f!=g]
        if len(diff)==1 and r.outputs[diff[0]]==ident[diff[0]]^ONE:free.add(diff[0])
    return [i for i in range(p.n) if i not in free]
class Filtered(Library):
    def compile(self,p,item):
        key=(p.n,p.rules,item['id'])
        if key in self.cache:return self.cache[key]
        start=now();coords=active(p);a=item['arity'];out=[];seen=set()
        if a<=len(coords) and p.n<=MAX_N:
            for tup in permutations(coords,a):
                f=rename(frozenset(item['poly']),tup)
                if f in seen:continue
                seen.add(f);self.checks['instances']+=1;self.checks['symbolic_tests']+=1
                if all(not mul(r.guard,subst(f,r)^f) for r in p.rules):out.append(f)
        self.cache[key]=out;self.ns+=now()-start;return out

def filtered_cold(p,cache,d):
    start=now();key=(p.n,p.rules)
    if key not in cache:
        coords=active(p);fs=tuple(frozenset({sum(1<<i for i in inds)}) for k in range(1,MAX_DEG+1) for inds in combinations(coords,k));b,_=direct(p.rules,fs);cache[key]=(b,fs)
    b,fs=cache[key];f=query_direct(b,fs,p.s,p.t)
    if f is not None:
        cert=dict(kind='conservation',poly=sorted(f));assert verify(p,cert)
        return dict(status='UNREACHABLE',certificate=cert,elapsed_ns=now()-start)
    r=d.solve(p);return dict(status=r['status'],certificate=r['certificate'],elapsed_ns=now()-start)

def main():
    data=read_locked('split.json','SPLIT.sha256');items=read_locked('library.json','LIBRARY.sha256');old=json.loads((ROOT/'results.json').read_text());allitems=json.loads((ROOT/'candidates.json').read_text());archived=[i for i in allitems if i['id'] not in {j['id'] for j in items}]
    L=Filtered(items);A=Filtered(items+archived);d=Dispatcher(cap=CAP,cache=True);d2=Dispatcher(cap=CAP,cache=True);d3=Dispatcher(cap=CAP,cache=True);cache={};rows=[]
    for system in data:
        if system['split']!='holdout':continue
        for q in system['queries']:
            p=pfrom(system,q);r=augmented(p,L,d);b=filtered_cold(p,cache,d2);a=augmented(p,A,d3)
            prev=next(x for x in old['rows'] if x['system']==system['id'] and x['q']==q)
            assert r['status']==prev['learned']['status'] and b['status']==prev['cold_degree3']['status']
            for z in (r,b,a):assert z['status']=='UNKNOWN' or z['status']==expected(q['reachable'])
            if a['item']:
                poly=a['certificate']['poly'];f=lambda x:sum((m&x)==m for m in poly)%2
                assert f(p.s)!=f(p.t) and all(f(x)==f(rr.apply(x)) for x in range(1<<p.n) for rr in p.rules if rr.enabled(x))
            rows.append(dict(system=system['id'],family=system['family'],q=q,active=len(active(p)),filtered_library=r,filtered_fresh=b,archive_retained=a))
    summary={m:dict(verdicts=Counter(r[m]['status'] for r in rows),elapsed_ns=sum(r[m]['elapsed_ns'] for r in rows)) for m in ('filtered_library','filtered_fresh','archive_retained')}
    summary['filtered_library_checks']=L.checks;summary['archive_checks']=A.checks;summary['archive_rescues']=sum(r['filtered_library']['status']=='UNKNOWN' and r['archive_retained']['status']!='UNKNOWN' for r in rows)
    save('posthoc_results.json',dict(summary=summary,rows=rows));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
