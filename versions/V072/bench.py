import json,csv
from time import perf_counter_ns as ns
from pathlib import Path
from cases72 import bank
from solver import Problem,depth
from validate import valid,contradictions
def dump(f,v):Path(f+'.json').write_text(json.dumps(v,separators=(',',':'),sort_keys=True)+'\n')
def run(D,arm):
    t=ns();s=Problem(D);pack=[]
    typ='xor' if arm in ('point','hull','scan','brute') else 'tree'
    if typ=='tree':
        ans=s.tree(arm)
        if arm in ('batch','first','joint'):pack=s.pack()
    else:ans=s.query(arm)
    u=ns()
    valid(D,typ,ans)
    if arm in ('point','hull'):contradictions(D,s.reject,ans is None)
    v=ns()
    score=-2 if ans=='cap' else -1 if ans is None else depth(ans) if typ=='tree' else int(bool(ans[0]))
    if score>=0 and pack:assert len(pack)<=score
    data=dict(result=ans,trace=s.tr,points=list(s.seen),pack=pack,cores=getattr(s,'cores',[]),reject=getattr(s,'reject',[]),work=dict(s.C))
    row=dict(arm=arm,kind=typ,score=score,weight=ans[0].bit_count() if typ=='xor' and score>=0 else -1,examples=len(s.seen),pack=len(pack),cores=len(data['cores']),**{k:s.C[k] for k in 'fits oracle inspected systems xor fail states graph table_graph materialised pairs requirements plans basis_points'.split()})
    return row,data,[u-t,v-u,s.t]
if __name__=='__main__':
    t=ns();D=dict(bank());total=ns()-t;dump('inputs',D)
    rows=[];tr={};times={}
    for rep in range(3):
        for i,(case,x) in enumerate(D.items()):
            arms=['point','hull']
            if x[2]<=10:arms+=['brute','scan','v71','cascade','grouped','canonical','direct','first','batch','joint']
            j=(rep*5+i)%len(arms);vals={}
            for arm in arms[j:]+arms[:j]:
                r,d,clock=run(x,arm)
                key=case+':'+arm;times.setdefault(key,[]).append(clock);typ=r['kind']
                if arm!='canonical' and r['score']!=-2:assert vals.setdefault(typ,r['score'])==r['score'],(case,r,vals)
                if not rep:
                    rows.append(dict(case=case,domain=x[0],N=x[2],p=len(x[3]),**r));tr[key]=d
                else:assert tr[key]==d
        print('rotation',rep+1,flush=True)
        if not rep:
            dump('records',tr)
            with open('scores.csv','w',newline='') as f:
                wr=csv.DictWriter(f,list(rows[0]),lineterminator='\n');wr.writeheader();wr.writerows(rows)
    dump('times',dict(generation=total,rows=times))
