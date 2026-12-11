import experiment as e
from pathlib import Path
import json,time,hashlib,collections
P=json.loads(Path('CORE_PROTOCOL.json').read_text())
class Limit(Exception):pass

def minimum_hit(edges,n,c):
    best=(1<<n)-1;seen=set()
    def visit(s):
        nonlocal best
        c['hitting_nodes']+=1
        if c['hitting_nodes']>P['caps']['hitting_nodes']:raise Limit
        if s in seen or s.bit_count()>=best.bit_count():return
        seen.add(s);missing=[d for d in edges if not d&s]
        if not missing:best=s;return
        d=min(missing,key=lambda d:(d.bit_count(),d))
        while d:
            b=d&-d;d-=b;visit(s|b)
    visit(0);return best

def run(ev):
    A=tuple(tuple(c) for c in ev['A']);cube=ev['cube'];n=len(cube);edges=[];models=[];c=collections.Counter();m=e.Meter();t=time.perf_counter();result=None;status='CAPPED'
    try:
        while True:
            S=minimum_hit(edges,n,c);sub=[cube[i] for i in range(n) if S>>i&1];c['queries']+=1
            if c['queries']>P['caps']['oracle_queries']:raise Limit
            a=e.dpll(A+tuple((x,) for x in sub),m)
            if a is None:result=sub;status='OPTIMAL';break
            d=sum(1<<i for i,x in enumerate(cube) if a[abs(x)]!=(x>0));assert d and d&S==0
            edges.append(d);models.append(a)
    except (Limit,e.Cap):pass
    return dict(status=status,core=result,edges=edges,models=models,counts=dict(c),solver_counts=dict(m.c),ms=(time.perf_counter()-t)*1000)

def main():
    assert hashlib.sha256(Path('CORE_PROTOCOL.json').read_bytes()).hexdigest()==Path('CORE_PROTOCOL.sha256').read_text().split()[0]
    out=[]
    for r in json.loads(Path('results.json').read_text()):
        if r['rep']!=0 or r['method']!='recursive_core':continue
        for i,ev in enumerate(r['events']):
            if ev['type']!='lemma' or ev['depth']!=0:continue
            res=run(ev);res.update(name=r['name'],event=i,greedy_size=len(ev['core']),boundary=len(ev['cube']));out.append(res)
    Path('core_results.json').write_text(json.dumps(out,separators=(',',':')))
    print(collections.Counter(x['status'] for x in out));z=[x for x in out if x['status']=='OPTIMAL'];print('strict gains',sum(len(x['core'])<x['greedy_size'] for x in z),'same',sum(len(x['core'])==x['greedy_size'] for x in z),'nodes',sum(x['counts'].get('hitting_nodes',0) for x in out),'queries',sum(x['counts'].get('queries',0) for x in out),'ms',sum(x['ms'] for x in out))
if __name__=='__main__':main()
