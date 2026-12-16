"""Matched ordinary task workflow: compose descriptors from existing refs,
emit work, query changing live relations, and consume dependency results."""
from v153_experiment import *
from psolve import evaluator_population as EP
from psolve import reference_population as P,task_capabilities as K
def run(mode):
    f=frozen153();start=time.process_time_ns()
    c=K.Capabilities(f,{})
    pop=P.runtime({**f,'max_objects':160,'max_steps':512},{}) if mode=='wire' else EP.runtime({**f,'max_objects':160,'max_steps':512},{},evaluator_mode=mode)
    ref=True
    base=Q.descriptor('term',T.param('x')*T.param('x')+1,env={'x':0})
    if ref:
        a=pop.objects;parts=tuple(a.intern(x) for x in base)
    ids=[]
    for n in range(48):
        d=Q.descriptor('term',T.param('x')*T.param('x')+1,env={'x':n})
        if ref:
            # Construct from carried parts, not recursive re-interning
            # of the same goal / empty options / claims / depth.
            fields=parts[:Q.ENV]+(a.intern(d[Q.ENV]),)+parts[Q.ENV+1:]
            h=a.compose(tuple,fields);assert R.same(a.resolve(h),d);i=pop.submit_ref(h)
            for _ in range(6):assert pop.submit_ref(h)==i
        else:
            i=pop.submit(d)
            for _ in range(6):assert pop.submit(d)==i
        ids.append(i)
    ids=tuple(ids);x=T.var('row')
    q=T.total(x,T.setof(x,T.param('rows'),x[Q.STATUS]=='done'),x[Q.PUBLIC])
    values=[];queries=[]
    for n in range(1,9):
        pop.advance(pop.tick+6,scope=ids)
        rows=pop.project(ids)
        d=Q.descriptor('term',q,env={'rows':rows});i=pop.submit(d)
        for _ in range(3):assert pop.submit(d)==i
        pop.step(i);v=pop.records[i].public
        assert v==sum(k*k+1 for k in range(6*n));values.append(v);queries.append(i)
    # A symbolic consumer of the last task's actual checked dependency.
    d=Q.descriptor('term',T.param('prior')+1,deps=(queries[-1],),options={'input_names':('prior',)})
    t=pop.submit(d);pop.step(t);assert pop.records[t].public==sum(x*x+1 for x in range(48))+1
    out=dict(ids=ids,queries=queries,values=values,consumer=pop.records[t].public,events=pop.events,
        snapshot=R.encode(pop.snapshot()),duplicates=pop.duplicates,work=pop.work,cpu_ns=time.process_time_ns()-start)
    if ref:out['objects']=pop.report()
    print(mode,'events',len(pop.events),'duplicates',pop.duplicates,'consumer',out['consumer'],'CPU',round(out['cpu_ns']/1e9,4),flush=True)
    return out
def main():
    out=[run(x) for x in ('wire','coarse_plan','coarse')]
    for k in ('ids','queries','values','consumer','events','snapshot','duplicates','work'):
        for z in out[1:]:assert A.canonical(out[0][k])==A.canonical(z[k]),k
        prior=read(Path('runs/v152_development/generic.json'))[1];assert A.canonical(out[0][k])==A.canonical(prior[k]),k
    path=ROOT/'generic_coarse.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(path)))
    else:save(path,out)
if __name__=='__main__':main()
