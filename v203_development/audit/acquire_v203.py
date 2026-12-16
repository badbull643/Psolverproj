"""Actual V197 connected B cut and joint typed anti-unification from
distinct exposed, independently replayed sources. No fresh task seen.
Derived wrapper is untrusted: every future invocation rechecks premises.
"""
from pathlib import Path
from itertools import combinations
import time,collections
from psolve import recursive_engine as S,capability_learning as L,base_objects as O,base_engine as B,mission_engine as E,mission as M,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
SOURCES=(('v202_fresh','01'),('v202_fresh','08'),('v202_fresh','02'),('v191_fresh','09'),('v201_fresh','10'),('v201_fresh','13'),('v201_fresh','19'),('v202_fresh','12'))
def main():
    m=U.Meter(2000000,time.monotonic()+60);a=O.Arena(m);checker=S.Checker(a,m)
    groups=collections.defaultdict(list);sources=[]
    for co,i in SOURCES:
        d=E.read(ROOT/'cases'/co/(i+'.json'));r=E.read(ROOT/'diagnostics_v203'/(co+'_'+i+'.json'))
        assert r['verified'] and S.verify(d,r['certificate'],300000,time.monotonic()+20)[0]==r['answer']
        root=a.unpack(r['certificate']);t=B.mission_task(a,d)
        checker.check(t,root);digest=M.digest(d);sources.append(dict(case=co+'/'+i,task=digest,paid=r['total_paid']))
        for p,inside in L.cuts(root,m):
            if len(inside)!=1 or p.args[1].op!='proof/square-step':continue
            cut=tuple(L.boundary(p,inside,m))
            if len(cut)!=2:continue
            shape=L.shape(p,inside,m)
            groups[shape].append((digest,p,inside,cut))
    selected={}
    for group in groups.values():
        for x,y in combinations(group,2):
            if x[0]==y[0]:continue
            try:
                g=L.Generalizer(a,m,(x[2],y[2]));s=g.scheme((x[1],y[1]));wire=a.pack(s);name=L.name(wire)
                for src,p,_,facts in (x,y):
                    if not any(w is p and checker.check(p.args[0],w) is a.atom(True) for w in L.apply(a,s,p.args[0],facts,m)):
                        raise B.Invalid('source cut did not instantiate')
                if name not in selected:selected[name]=dict(name=name,scheme=wire,source_tasks=[x[0],y[0]],source_cuts=[a.pack(x[1]),a.pack(y[1])])
            except B.REJECT:continue
    rows=[dict(name=v['name'],scheme=v['scheme'],source_tasks=v['source_tasks']) for v in selected.values()]
    assert rows, 'no mined typed wrapper'
    E.dump(ROOT/'square_library.json',rows)
    E.dump(ROOT/'diagnostics_v203/acquisition.json',dict(sources=sources,groups=len(groups),fragments=sum(map(len,groups.values())),schemes=list(selected.values()),paid=m.paid))
    print('groups',len(groups),'fragments',sum(map(len,groups.values())),'schemes',len(rows),'acquisition work',m.paid)
if __name__=='__main__':main()
