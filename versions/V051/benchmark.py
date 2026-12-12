from pathlib import Path
from time import perf_counter_ns as now
import sys,collections,json
sys.path.insert(0,str(Path(__file__).resolve().parent/'kit'))
from tasks51 import draw,tasks
from offline import cases,historical,audit_record
from verify import oracle
from policy51 import Policy
old=historical();groups=collections.defaultdict(collections.Counter);out=[]
for t in [*cases(),*tasks(),*draw(510073,512,'Z')]:
 i=t['id'];g=i[0];r=audit_record(t,{a:s for (key,a),s in old.items() if i==key})
 start=now();xs,m,ceiling,_=oracle(t);r['oracle_ns']=now()-start
 assert m==r['opt'];r['ceiling']=ceiling
 c=groups[g,'direct'];c['n']+=1;c['work_ns']+=r['linear_ns']+r['linear_check_ns'];c['gap']+=m>ceiling;c['enum_ns']+=r['oracle_ns']
 for a,x in r['records'].items():
  y=x['result'];c=groups[g,a];c['n']+=1;c['initial']+=x['initial'];c['final']+=y['complete'];c['cutoff']+=y['aborted'];c['witness_change']+=y['witness']!=y['draft'][:8]
  c['split_or_raise']+=bool(y['trees']);c['nodes']+=y['nodes'];c['max']=max(c['max'],y['nodes']);c['work_ns']+=x['search_ns']+x['check_ns']+x.get('build_ns',0)
  if not y['complete'] or g=='S' or a=='D' and not x['initial']:print(i,a,y['lower'],y['upper'],y['nodes'],len(y['trees']))
 out.append(r)
for k,c in groups.items():print(*k,dict(c))
Path('benchmark.json').write_text(json.dumps(out))
