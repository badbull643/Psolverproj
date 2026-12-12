from time import perf_counter_ns as now
import json,hashlib,sys,platform,csv
from pathlib import Path
from collections import Counter
from tables import data
from engine import solve,partition
from verifier import reference,check,full
def dump(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def save(p,x):Path(p+'.json').write_text(dump(x)+'\n')
def main():
    assert __debug__
    for path in ('PLAN.sha256','FREEZE.sha256'):
        for line in Path(path).read_text().splitlines():
            h,f=line.split('  ');assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    t=now();inputs=list(data());timing={'generation_ns':now()-t,'platform':platform.platform(),'python':sys.version,'cases':{}}
    assert hashlib.sha256(dump(inputs).encode()).hexdigest()==Path('INPUTS.sha256').read_text().strip()
    report=[];detail={};prior={};modes=['cached','lazy','meet','guided']
    for num,(kind,name,rep,T,p) in enumerate(inputs):
        n=len(T);case=name+'_'+str(rep);tm={};timing['cases'][case]=tm
        t=now();expected=reference(T);tm['reference']=now()-t
        V=tuple(range(n));one=expected.intersection(list(T)+list(zip(*T))+[V])
        row=dict(kind=kind,name=name,rep=rep,n=n,one=len(one),two=len(expected),one_classes=len(set(partition(one,n))),classes=len(set(partition(expected,n))))
        if kind in ('group','monoid','exposed'):
            t=now()
            assert all(T[T[i][j]][k]==T[i][T[j][k]] for i in V for j in V for k in V)
            assert any(T[i]==V and all(r[i]==x for x,r in enumerate(T)) for i in V)
            tm['promise']=now()-t
        if n<=7:
            t=now();dist,valid=full(T)
            assert {z for z in valid if dist[z]<=2}==expected
            row.update(closure=len(dist),unbounded=len(valid),classes_full=len(set(partition(valid,n))),maxdepth=max(dist[z] for z in valid))
            tm['closure']=now()-t
        inv=[p.index(i) for i in V]
        normalized={tuple(inv[f[p[x]]] for x in V) for f in expected}
        if rep:assert prior[name]==normalized
        else:prior[name]=normalized
        order=modes[num%4:]+modes[:num%4]
        if kind in ('group','monoid','exposed'):order=order+['specialist']
        for arm in order:
            t=now();result=solve(T,arm);a=now()
            got=check(T,result);b=now();assert got==expected
            tm[arm]=[a-t,b-a]
            C=result['cost']
            report.append(dict(row,arm=arm,check_cells=len(got)*n*n,**C))
            if arm=='guided':detail[case]=result
        print(case,row['classes'],flush=True)
    save('summary',report);save('witnesses',detail);save('times',timing)
    with open('cost.csv','w',newline='') as f:
        w=csv.DictWriter(f,sorted({k for r in report for k in r}),lineterminator='\n');w.writeheader();w.writerows(report)
if __name__=='__main__':main()
