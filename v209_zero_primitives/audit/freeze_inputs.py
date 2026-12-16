"""Bind existing V208 problem inputs and frozen reference answers without changing them."""
from run import *
from collections import Counter
j=jobs();assert len(j)==416 and len(set((x['cohort'],x['id']) for x in j))==416
refs=load(PARENT/'cases/references.json')
for v in (194,195,196,197,199,200,201,202,203,204,205):refs[f'v{v}_fresh']=load(PARENT/f'cases/v{v}_references.json')
for v,base in ((206,V206),(207,V207),(208,V208)):refs[f'v{v}_fresh']=load(base/'cases/references.json')
dump(ROOT/'input_hashes.json',{x['cohort']+'/'+x['id']:digest(input_path(x)) for x in j})
dump(ROOT/'references.json',{x['cohort']+'/'+x['id']:refs.get(x['cohort'],{}).get(x['id'],{}).get('answer',x.get('expected')) for x in j})
dump(ROOT/'jobs_frozen.json',j)
print('Frozen',len(j),'cases; original reference distribution',Counter(type(x).__name__ for x in load(ROOT/'references.json').values()))
