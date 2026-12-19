"""Verify transcripts, scalar truth tables, charges and branch choices."""
from collections import Counter
import json
import sys
from run import panel
from bridge import Arena, audit, attempt, decide, learn


def require(ok):
    if not ok:
        raise ValueError('transcript mismatch')


def check(path):
    with open(path) as file:
        records = iter(map(json.loads, file))
        for n in (3,4):
            train, test = panel(n)
            require(not set(train)&set(test))
            for cap in (180,720,2880):
                record = next(records)
                require((record['n'],record['cap'],record['arm'])==(n,cap,'train'))
                rows = []
                for t, outs in record['rows']:
                    require(len(outs)==2)
                    for j,(p,c) in enumerate(outs):
                        model, cost = attempt(n,t,j,cap)
                        require([p,c]==json.loads(json.dumps([model,cost])) and 0<=c<=cap)
                        if p is not None:
                            require(audit(p,n)==t)
                    rows.append((t, *(p is not None for p,_ in outs), *(c for _,c in outs)))
                require([r[0] for r in rows]==train)
                print(n,cap,'training',sum(r[3]+r[4] for r in rows))
                print('arm wins targets spent queries probe_cost changes_vs_global fit_steps')
                global_j = max((0,1),key=lambda j:(sum(r[j+1] for r in rows),
                                                   -sum(r[j+3] for r in rows)))
                for arm in ('fifo','nand','share','global','basic1','generated1','basic3','generated3'):
                    r = next(records)
                    require((r['n'],r['cap'],r['arm'])==(n,cap,arm))
                    require([x[0] for x in r['rows']]==test)
                    a, fit, trace = Arena(), Counter(), []
                    if arm in ('fifo','nand','share'):
                        tree = a.atom(int(arm=='nand'))
                    else:
                        depth = 0 if arm=='global' else int(arm[-1])
                        tree = learn(a,n,rows,2 if arm.startswith('generated') else 0,depth,fit,trace)
                    require(r['tree']==json.loads(json.dumps(a.pack(tree))))
                    require(r['fit']==fit and r['trace']==json.loads(json.dumps(trace)))
                    wins = spent = queries = fees = changed = 0
                    for t,meter,tries in r['rows']:
                        charges = Counter()
                        j = decide(tree,t,n,charges)
                        require(charges==meter)
                        fee = sum(charges.values())
                        fees += fee
                        queries += charges['count']
                        changed += int(j!=global_j)
                        if arm=='share':
                            require(len(tries) in (1,2))
                            require((len(tries)==2)==(tries[0][2] is None))
                        else:
                            require(len(tries)==1)
                        for i,(route,limit,p,c) in enumerate(tries):
                            require((route,limit)==((i,cap//2) if arm=='share' else (j,cap-fee)))
                            model,cost = attempt(n,t,route,limit)
                            require([p,c]==json.loads(json.dumps([model,cost])) and 0<=c<=limit)
                            if p is not None:
                                require(audit(p,n)==t)
                                wins += 1
                            fee += c
                        require(fee<=cap)
                        spent += fee
                    print(arm,wins,len(test),spent,queries,fees,changed if arm!='share' else '-',sum(fit.values()))
        require(next(records,None) is None)


if __name__=='__main__':
    check(sys.argv[1])
