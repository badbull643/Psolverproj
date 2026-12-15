"""Recheck saved certificates from a fresh process; no trusted controller state."""
from psolve import evidence_allocation as E,reasoning as R
from v161_end_to_end_challenge import grid,cap,interval,independently_check
from v162_experiment import ROOT,load
def main():
    for l,t,p in [('grid6',grid(),{'N':6}),('grid7',grid(),{'N':7}),('cap3',cap(),{'N':3}),('interval29',interval(),{'N':29})]:
        z=load(ROOT/(l+'.json'));c=z['certificate'];rep=load(ROOT/(l+'_representation.json'))
        root=c['nodes'][c['root']]
        v=E.verify(root['size'],root['edges'],c);assert v==z['verified']
        check,_=independently_check(t,p,'synthesized_transport',rep,c['root'],c['nodes'],R.decode(z['witness']),v)
        assert check==z['original_check']
        print(l,v['lower'],v['upper'],'literal and DAG replay checked',flush=True)
    for l in ('coupled35','random160','random161','random162'):
        z=load(ROOT/(l+'.json'));c=z['certificate'];root=c['nodes'][c['root']]
        assert E.verify(root['size'],root['edges'],c)==z['verified'];print(l,z['verified'],flush=True)
    for z in load(ROOT/'ablation.json'):
        c=z['certificate'];root=c['nodes'][c['root']]
        assert E.verify(root['size'],root['edges'],c)==z['verified']
        print('ablation',z['label'],z['restart_cap'],z['verified']['lower'],z['verified']['upper'],flush=True)
if __name__=='__main__':main()
