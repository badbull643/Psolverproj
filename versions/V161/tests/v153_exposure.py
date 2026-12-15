"""Fixed exposure/work-size sweep, no fitted threshold or selection rule.
Holding changing rows and expression family fixed, vary elementary
arithmetic work per region; compare fresh codegen to coarse regions."""
import time,sys
from pathlib import Path
from psolve import terms as T,reasoning as R,shared_evaluator as E,compose_agenda as A
from symbolic_control_experiment import save,read
from v147_experiment import strip
ROOT=Path('runs/v153_development')
def main():
    row,k=T.var('row'),T.var('k');data=T.param('data');bound=T.param('bound')
    score=T.total(k,T.integers(1,bound+row[1]),(k*k+row[1]*k+11)%43,(k+row[1])%7!=0)
    q=T.image(row,T.setof(row,data,row[2]),T.wrap((row[0],score)))
    states=[tuple((i,(i*17+3)%31,(i%3!=0 or i<n*2)) if i!=n else (i,(i*17+n+3)%31,True) for i in range(48)) for n in range(10)]
    out={}
    for bound in (64,512,4096,16384):
        result=[]
        for mode in ('wire','coarse_plan','coarse'):
            e=E.Evaluator(mode if mode!='wire' else 'plan');start=time.process_time_ns()
            values=[R.encode(T.fast(q)({'data':x,'bound':bound}) if mode=='wire' else e.evaluate(q,{'data':x,'bound':bound})) for x in states]
            z=dict(mode=mode,values=values,cpu_ns=time.process_time_ns()-start)
            if mode!='wire':z['eval']=e.report()
            if result:assert z['values']==result[0]['values']
            result.append(z);print(bound,mode,'CPU',round(z['cpu_ns']/1e9,4),z.get('eval',{}).get('counts'),flush=True)
        out[str(bound)]=result
    p=ROOT/'exposure.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(p)))
    else:save(p,out)
if __name__=='__main__':main()
