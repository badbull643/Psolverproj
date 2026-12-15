"""Exact elementary mathematical evaluation over changing finite inputs.
The same evaluator used by real task populations, not a specialized solver."""
from pathlib import Path
import sys,time
from psolve import terms as T, reasoning as R, shared_evaluator as E, task_population as Q
from symbolic_control_experiment import save,read
from v147_experiment import strip
from psolve import compose_agenda as A
ROOT=Path('runs/v153_development')

def cases():
    # Unfamiliar nonaffine finite maximum, changing N. Convoluted modular
    # constraints deliberately not reducible to a hand-supplied primitive.
    N=T.param('N');S,a,b,c=map(T.var,('S','a','b','c'));G=T.integers(1,N)
    q=T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,
        ~((a<b)&(b<c)&((((a*b+c*c)%11==3)&(b-a!=c-b))|((a+c)%5==1)))))))
    # A relation of moving records; each unchanged object's score is a
    # finite arithmetic reduction, and the overall query uses elementary
    # image/setof/total. Arbitrary rows, changes at fixed positions;
    # no supplied per-row answer/cache key.
    row,k=T.var('row'),T.var('k');rows=T.param('rows')
    score=T.total(k,T.integers(1,row[2]),(k*k+row[1]*k+3)%17,(k+row[1])%5!=0)
    rq=T.image(row,T.setof(row,rows,row[3]),T.wrap((row[0],score)))
    snapshots=[]
    for n in range(12):
        snapshots.append({'rows':tuple((i,(i*7+3)%31,48+i%13,i%4!=0 or i<n*2) if i!=n*3 else (i,(i*7+n+3)%31,48+i%13,True) for i in range(96))})
    # Low reuse control: all values change each epoch.
    low=[{'rows':tuple((i,(i*7+n+3)%31,48+(i+n)%13,True) for i in range(96))} for n in range(12)]
    return [('math_triples',q,[{'N':n} for n in (5,6,7,8,9,7,10)]),('changing_relation',rq,snapshots),('low_reuse',rq,low)]
def main():
    out={}
    for tag,q,envs in cases():
        rows=[]
        for mode in ('wire','coarse_plan','coarse'):
            e=E.Evaluator(mode if mode!='wire' else 'plan');start=time.process_time_ns()
            values=[R.encode(T.fast(q)(env) if mode=='wire' else e.evaluate(q,env)) for env in envs]
            z=dict(mode=mode,values=values,cpu_ns=time.process_time_ns()-start)
            if mode!='wire':z['eval']=e.report()
            if rows:assert values==rows[0]['values'],(tag,mode)
            rows.append(z);print(tag,mode,'CPU',round(z['cpu_ns']/1e9,3),'counts',z.get('eval',{}).get('counts'),flush=True)
        out[tag]=rows
    path=ROOT/'math_coarse.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(path)))
    else:save(path,out)
if __name__=='__main__':main()
