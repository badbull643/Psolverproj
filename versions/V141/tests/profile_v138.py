import cProfile,pstats,json
from reservation_experiment import setup,extra
from psolve import reservation as V
from pathlib import Path
ROOT=Path('runs/v139_development')
def main():
    _,g,p,lim,q,_,_,_,_=setup()
    policy=json.loads(Path('runs/v138_development/reservation_policy.json').read_text())
    def work():
        for name in ('late_guard','delayed_guard','guard_chain','paired_guard','joint_wrong','waiting_guard','distributed_guard'):
            V.run(extra(name,'Profile139'),g,policy,lim)
    pr=cProfile.Profile();pr.enable();work();pr.disable()
    pstats.Stats(pr).sort_stats('cumulative').print_stats(40)
    pstats.Stats(pr).sort_stats('tottime').print_stats(30)
if __name__=='__main__':main()
