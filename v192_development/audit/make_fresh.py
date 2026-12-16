"""Authored after source and B library freeze; no reference arithmetic."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1];co='v192_fresh'
specs=[
('Quartic and quadratic sum over one million terms','total(k,integers(17,1000016),9*k**4-7*k**2+11,True)'),
('Cubic over negative-to-positive bounds','total(k,integers(-123456,654321),7*k**3-2*k,True)'),
('Previously unseen seventh-degree polynomial','total(k,integers(201,200200),k**7+3*k**5-5*k**2,True)'),
('Sparse ninth degree and a rational coefficient','total(k,integers(-17003,23001),k**9/7-2*k**4+13,True)'),
('Nested sum over two long independent ranges','total(i,integers(-4001,19000),total(j,integers(21,20020),(i+j)**4+2*i*j,True),True)'),
('Nested nonseparable polynomial with negative range','total(u,integers(1,10000),total(v,integers(-6000,7000),u**3*v**2+5*u*v-3*v**4,True),True)'),
('Two independent totals composed arithmetically','total(i,integers(1,800000),i**3,True)-2*total(j,integers(-1000,40000),j**2,True)'),
('Zero polynomial on a very large interval','total(i,integers(-900000000,900000000),i**4-i**4,True)'),
('Empty interval with complex body','total(i,integers(17,10),i**9,True)'),
('Guarded polynomial sum (not native unrestricted sum)','total(i,integers(-250,900),i**2,i%13==4)'),
('Integer root count unrelated to finite differences','count(i,integers(-10000,10000),i**2+9*i==36)'),
('Three-way nesting with independently closed bounds','total(i,integers(1,101),total(j,integers(-100,200),total(k,integers(3,1003),(i+j+k)**3,True),True),True)')
]
jobs=E.read(ROOT/'cases/jobs.json')
for j in jobs:j['modes']=['compatibility','base_learned'] if j['cohort']=='new_design' else ['baseline','base_learned']
for k,(statement,term) in enumerate(specs,1):
 i=f'{k:02}';path=f'cases/{co}/{i}.json';(ROOT/path).parent.mkdir(parents=True,exist_ok=True)
 E.dump(ROOT/path,M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=term)))
 jobs.append(dict(cohort=co,id=i,input=path,statement=statement,expected=None,cap=300000,modes=['baseline','base_empty','base_learned'],training_overlap=False))
E.dump(ROOT/'cases/jobs.json',jobs)
