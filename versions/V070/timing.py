"""Secondary timing check. Primary outputs stay fixed. Iterations share imports only."""
import proof,variation,control,json,statistics
from pathlib import Path
from time import perf_counter_ns as ns
T=list(proof.generate())+list(variation.more())
out={}
for name,g in [('all55',T[:55]),('short43',[t for t in T[:55] if t[0] not in ('wide','false')]),('extra24',T[55:])]:
    methods=['inv','need_inv','need_degree_inv','need_root_inv','exact','division']
    times={k:[] for k in methods};out[name]=times
    for i in range(6):
        for mode in methods[i:]+methods[:i]:
            total=0;count=0
            for f,t,x in g:
                if mode=='division':
                    z=ns();r=proof.quotient(x[0],x[1]);total+=ns()-z;count+=r is not None
                else:
                    control.full=1
                    solve,arm=(control.solve,'need_root_inv') if mode=='exact' else (proof.solve if mode in ['inv','need_inv'] else variation.solve,mode)
                    z=ns();r,_=solve(x,arm);total+=ns()-z;count+=r['expr'] is not None
            assert count==sum(f!='false' and (mode=='division' or f not in ('wide','extra4')) for f,t,x in g)
            times[mode].append(total)
    print(name,{k:round(statistics.median(t)/1e6,3) for k,t in times.items()})
Path('repeat_time.json').write_text(json.dumps(out,sort_keys=True)+'\n')
