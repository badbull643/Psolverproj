"""Exact replay of learned definitions, consumed-trial checkpoints and
transported solve records. Timings are descriptive, never replay assertions."""
import sys
from psolve import budget_naming as B,compose_agenda as A,reasoning as R
from budget_naming_experiment import ROOT,read,frozen,learn,study,ctx

def strip(s):
    return {k:v for k,v in s.items() if k!='elapsed_ns'}
def main():
    f=frozen();lib=learn(f);assert lib==read(ROOT/'learned_fragments.json')
    choices=sys.argv[1:] or ['universal_primitive','universal_named','fiber_primitive','fiber_named']
    for choice in choices:
        tag,mode=choice.split('_');old=read(ROOT/(choice+'.json'))
        new=study(tag,mode,f,lib,replay=old)
        for k in ('depth','trial_milestones'):
            assert [strip(s) for s in old[k]]==[strip(s) for s in new[k]],(choice,k)
        for k in ('valid','checked'):assert old[k]==new[k],(choice,k)
        if mode=='named':
            for case in read(ROOT/(tag+'_transfer.json')):
                c=ctx(case['row'],f);cert=case['certificate'];program=cert['program']
                assert A.verify(cert)
                store=B.CheckedStore()
                for r in case['records']:
                    v=store.optimize(c,program,node_cap=r['node_cap'],count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed'])
                    assert v==r['result'];assert (store.hits,store.misses)==(r['hits'],r['misses'])
                assert case['cache']==dict(hits=store.hits,misses=store.misses,verifications=store.verifications,source_visits=store.source_visits)
        print('exact replay passed',choice,old['depth'][-1]['trials'],flush=True)
if __name__=='__main__':main()
