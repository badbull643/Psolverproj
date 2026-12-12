import json,csv
from collections import Counter
from pathlib import Path
def rd(x):return json.loads(Path(x+'.json').read_text())
S=rd('summary');T=rd('times');w=rd('witnesses')
t=T['cases']
def ms(x):return round(x/1e6,3)
out=[]
for group in ('all','exposed','group','monoid','affine','isotope','fresh','A5','S5','associative'):
    L=[s for s in S if group in ('all',s['kind'],s['name']) or (group=='fresh' and s['kind']!='exposed') or (group=='associative' and s['kind'] in ('group','exposed','monoid'))]
    print(group)
    for a in ('cached','lazy','meet','guided','specialist'):
        R=[s for s in L if s['arm']==a]
        if not R:continue
        c=Counter();wins=0;ts=tv=0
        for r in R:
            clk=t[r['name']+'_'+str(r['rep'])]
            u,v=clk[a]; ts+=u;tv+=v
            wins+=u+v==min(sum(clk[h]) for h in ('cached','lazy','meet','guided'))
            c.update({k:r.get(k,0) for k in ['cell_reads','atom_entries','equalities','pivots','map_entries','key_bytes','check_cells','cached_entries','output_entries','inverse_maps']})
        out.append(dict(group=group,arm=a,n=len(R),**c,solve_ms=ms(ts),check_ms=ms(tv),combined_ms=ms(ts+tv),generic_wins=wins))
        print(a,len(R),c['cell_reads'],c['pivots'],ms(ts),ms(tv),ms(ts+tv),wins)
    U=[s for s in L if s['arm']=='guided' and s['rep']==0]
    print('classes changed',sum(s['one_classes']>s['classes'] for s in U),'depth3+ map gap',sum(s.get('unbounded',0)>s['two'] for s in U),'partition gap',sum(s.get('classes_full',1000)<s['classes'] for s in U))
with open('aggregate.csv','w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n');wr.writeheader();wr.writerows(out)
for s in S:
    if s['rep']==0 and s['arm']=='guided' and (s['kind']!='isotope' or s.get('classes_full',1000)<s['classes']):
        print(s['name'],*[s.get(i,'-') for i in ['n','atoms','one','two','one_classes','classes','unbounded','classes_full','maxdepth','pivots']])
print('A5 trace',w['A5_0']['trace'][:6],Counter(w['A5_0']['partition']))
print('setup ns',T['generation_ns'])
for k in ['promise','closure','reference']:print(k,ms(sum(v.get(k,0) for v in t.values())))
