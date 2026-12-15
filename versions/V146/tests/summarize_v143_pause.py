"""Post-freeze matched pause summary (derived from saved exact replays)."""
from symbolic_control_experiment import *
def main():
    f=frozen();summary={}
    for g in f['heldout_groups']:
        r={}
        for mode in ('pause_primitive','pause_flat','round_robin','adaptive'):
            z=read(ROOT/(g['id']+'_'+mode+'.json'))
            r[mode]=dict(trials=z['spent'],score=M.score(z['best']),cpu_ns=z['search_cpu_ns'],stop=z['stop'])
        summary[g['id']]=r;print(g['id'],[(m,w['trials'],w['score']) for m,w in r.items()])
    for m in ('pause_primitive','pause_flat','round_robin','adaptive'):
        print(m,sum(r[m]['trials'] for r in summary.values()),sum(r[m]['cpu_ns'] for r in summary.values())/1e9)
    save(ROOT/'pause_summary.json',summary)
if __name__=='__main__':main()
