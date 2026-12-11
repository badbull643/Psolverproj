import json,random,hashlib
from pathlib import Path
cases=[]
for n in (6,10,16,24):
 for family in ('rotation','local_affine','mixing','one_filter','unrestricted_filter'):
  rng=random.Random(104000+100*n+len(cases)); ids=[1<<i for i in range(n)]
  rot=ids[1:]+ids[:1]; local=ids[:]; local[0]=3
  localrot=ids[:];localrot[:3]=[2,4,1]
  def aff(name,rows,bias=0):return {'name':name,'rows':rows,'bias':bias}
  if family=='rotation': ops=[aff('rotate',rot),aff('flip',ids,1)]
  elif family=='local_affine':ops=[aff('rotate3',localrot),aff('cnot',local),aff('flip',ids,1)]
  elif family=='mixing':ops=[aff('rotate',rot),aff('cnot',local),aff('flip',ids,1)]
  else:ops=[aff('rotate',rot),aff('flip',ids,1),{'name':'filter0','filter':0}]
  phases=2 if family=='one_filter' else 1
  edges=[[0,i,0] for i in range(len(ops))]
  if phases==2: edges=[[0,0,0],[0,1,0],[0,2,1],[1,0,1],[1,1,1]]
  words=[]
  for _ in range(24):
   p=0;w=[]
   for t in range(24):
    _,a,p=rng.choice([e for e in edges if e[0]==p]);w.append(a)
   words.append(w)
  mixtures=[[[rng.randint(1,3),rng.randint(1,3)] for i in range(n)] for _ in range(3)]
  cases.append(dict(n=n,family=family,ops=ops,edges=edges,phases=phases,queries=[0,1],words=words,mixtures=mixtures))
p={'version':'V10','seed_rule':'104000+100*n+case index','coordinate_cap':4096,'direct_term_visit_cap_per_word':200000,'batch_sizes':[1,8,24],'cases':cases,'task':'unnormalised integer mass and signed bit0 moment after each supplied legal 24-operation word; same initial mixture, independent words','dense_reference_n_max':10,'polynomial_cases':[{'name':'translation','maps':[['x+1','y']],'queries':['x**4']},{'name':'linear_shear','maps':[['x+y','y']],'queries':['x**2']},{'name':'triangular_nonlinear','maps':[['x+y**2','y+1']],'queries':['x']},{'name':'invariant_sum','maps':[['y','x']],'queries':['x+y']},{'name':'degree_explosion','maps':[['x**2','y']],'queries':['x']},{'name':'mixed_shears','maps':[['x+y**2','y'],['x','y+x**2']],'queries':['x']}], 'polynomial_degree_cap':16}
b=json.dumps(p,indent=2,sort_keys=True).encode();Path('protocol.json').write_bytes(b);Path('PROTOCOL.sha256').write_text(hashlib.sha256(b).hexdigest()+'  protocol.json\n')
