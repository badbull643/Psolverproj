from v147_experiment import *
from psolve.lane_task_fusion import FusedLanePopulation
def main():
    f=frozen()
    for line in (ROOT/'fusion_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    ext=read(Path('tests/fixtures/v147_fusion_extension.json'));f['fusion_window']=ext['fusion_window']
    group=next(g for g in f['groups'] if g['id']==sys.argv[1]);assert group['id'] in ext['groups']
    mode=ext['mode'];old=read(ROOT/(group['id']+'_'+mode+'.json'))
    z=experiment(group,mode,f,FusedLanePopulation,control=old)
    for k in ('steps','proofs','checked','results','unique_proofs','reused_proofs','surface_reuse'):
        assert A.canonical(z[k])==A.canonical(old[k]),k
    assert A.canonical(strip(z['phases']))==A.canonical(strip(old['phases']))
    def dec(z):return [{k:v for k,v in t.items() if k!='task'} for t in z['decisions']]
    assert A.canonical(dec(z))==A.canonical(dec(old))
    print('fusion',group['id'],'groups',len(z['fusions']),'cached requests',sum(x['count'] for x in z['fusions']),
          'atomic events',len(old['events']),'fused events',len(z['events']),
          'atomic CPU',round(old['graph_cpu_ns']/1e9,3),'fused CPU',round(z['graph_cpu_ns']/1e9,3),flush=True)
    p=ROOT/(group['id']+'_fusion.json')
    if '--replay' in sys.argv:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact fusion replay passed')
    else:save(p,z)
if __name__=='__main__':main()
