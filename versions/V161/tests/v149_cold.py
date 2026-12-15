"""Cold-start horizon 1 ablation. Same actual lane scope as fresh size
transfer, no learned query when frozen acquisition forecast is negative."""
from v149_experiment import *
def main():
    f=frozen();a=frozen_policy();assert not next(x['admit'] for x in a['forecast']['horizon_estimates'] if x['horizon']==1)
    policy={**a,'view':None,'name':None,'horizon':1};g=next(x for x in f['groups'] if x['tag']=='size_transfer')
    group={k:v for k,v in g.items() if k!='tag'};box={}
    def cls(*args):
        r=E.EconomicLanePopulation(*args,policy,old_name());box['r']=r;return r
    old=read(ROOT/'size_transfer_atomic.json');z=experiment(group,'round_robin',f,cls,control=old)
    r=box['r'];assert not r.active and not r.calls and not r.fusions and r.gates
    assert all(not x['admit'] for x in r.gates)
    for k in ('events','steps','proofs','checked','results','work','task_count'):assert A.canonical(z[k])==A.canonical(old[k]),k
    z['gates']=r.gates;z['variant']='cold';z['active']=r.active
    print('cold start exact atomic events',len(z['events']),'declined',len(r.gates),'cpu',z['graph_cpu_ns']/1e9,flush=True)
    p=ROOT/'size_transfer_cold.json'
    if '--replay' in sys.argv:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact cold replay')
    else:save(p,z)
if __name__=='__main__':main()
