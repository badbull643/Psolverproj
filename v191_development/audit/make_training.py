from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
jobs=[{k:j[k] for k in ('cohort','id','input','cap')} for j in E.read(ROOT.parent/'v190_development/cases/jobs.json') if j['cohort']=='regression_exposed']
terms=[
'count(q,permutations(integers(0,6)),forall(i,integers(0,5),abs(q[i]-q[i+1])>=2))',
'count(q,permutations(integers(1,9)),forall(i,integers(0,7),abs(q[i]-q[i+1])>=3))',
'count(q,permutations(integers(0,9)),forall(i,integers(0,8),abs(q[i]-q[i+1])!=2))',
'maximum(q,subsets(integers(1,23)),card(q),forall(u,q,forall(v,q,forall(w,q,abs(u-v)!=3 and not (u+1==v and v+3==w)))))',
'maximum(q,subsets(integers(0,31)),total(i,q,1+i%5,True),forall(u,q,forall(v,q,forall(w,q,abs(u-v)!=5 and not (u+2==v and v+1==w)))))',
'maximum(q,subsets(integers(0,47)),card(q),forall(u,q,forall(v,q,abs(u-v)!=12 and abs(u-v)!=24)))',
'maximum(q,tuples(reals(-8,8),reals(-8,8)),q[0]+2*q[1],q[0]**2+q[1]**2<=25 and (q[0]-2)**2+2*q[1]**2<=33)',
'maximum(q,tuples(reals(-8,8),reals(-8,8)),2*q[0]+3*q[1],q[0]**2+q[1]**2<=25 and (q[0]-1)**2+3*q[1]**2<=52)',
]
for k,t in enumerate(terms,1):
 i=f'{k:02}';path=f'training/curriculum/{i}.json';(ROOT/path).parent.mkdir(parents=True,exist_ok=True)
 E.dump(ROOT/path,M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=t)))
 jobs.append(dict(cohort='curriculum',id=i,input=path,cap=300000))
E.dump(ROOT/'training/jobs.json',jobs)
