"""Post-freeze matched early-pause ablation. Separates resource allocation
from merely stopping a static lane after the same learned patience."""
from symbolic_control_experiment import *
from replay_v143_experiment import strip
def main():
    f=frozen();lib=library(f);policy=read(ROOT/'calibration.json')['policy']
    g=next(g for g in f['heldout_groups'] if g['id']==sys.argv[1])
    for mode in ('pause_primitive','pause_flat','round_robin'):
        p=ROOT/(g['id']+'_'+mode+'.json')
        z=run(g,mode,f,lib,policy);save(p,z)
        replay=run(g,mode,f,lib,policy,replay=z)
        assert strip(replay)==strip(z);assert all(M.verify_decision(d) for d in z['decisions'])
        print('exact exploratory replay',g['id'],mode,flush=True)
if __name__=='__main__':main()
