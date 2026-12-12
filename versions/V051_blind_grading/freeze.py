"""Check original question arithmetic and reproduce the frozen CSV from recorded judgments."""
from audit import *
if not __debug__:raise ValueError('Assertions required')
lines=(p/'judgements.txt').read_text(encoding='utf8').splitlines()
assert len(lines)==len(ids)
a=io.StringIO(newline='');b=io.StringIO(newline='')
w=csv.writer(a);out=csv.writer(b)
w.writerow(['id','complete','notes'])
out.writerow(['id','optimum','all_optimal_vectors','explicit_optimal_vector_in_response','complete'])
tests=set();hits=[];passes=[]
for n,line in enumerate(lines,1):
 k,t,s,eq,fails,opt,best=case(n)
 tests.add(t)
 start,score,note=line.split(' ',2)
 assert k.startswith(start) and score in ['0','1'] and note.strip()
 # Recheck the optimum with independent integer bit masks.
 def val(v):
  return sum((int(v[i])<<i) for i in range(8))
 rows=[(sum(1<<i for i in I),y) for I,y in eq]
 feasible=[v for v in range(256) if all((v&r).bit_count()%2==rhs for r,rhs in rows)]
 assert len(feasible)==8 and min(v.bit_count() for v in feasible)==opt
 assert sorted(val(x) for x in best)==sorted(v for v in feasible if v.bit_count()==opt)
 # Conservative secondary diagnostic, no inference of omitted bits.
 cand=set(re.findall(r'(?<![01])[01]{8}(?![01])',compact(s)))&set(best)
 if n==20:
  assert 'x2=0' in compact(s) and 'x1=1, x3=0, x4=0, x7=0, x8=1, x5=0, x6=0' in compact(s)
  assert '10000001' in best
  cand.add('10000001')
 if cand:hits.append(n)
 if score=='1':
  assert cand
  passes.append(n)
 out.writerow([k,opt,' '.join(best),' '.join(sorted(cand)),score])
 w.writerow([k,score,note])
for name,buf in [('grades.csv',a),('arithmetic.csv',b)]:
 f=p/name;raw=buf.getvalue().encode('utf8')
 if f.exists():assert f.read_bytes()==raw
 else:f.write_bytes(raw)
 print(name,hashlib.sha256(raw).hexdigest())
with (p/'grades.csv').open(encoding='utf-8-sig',newline='') as f:
 rows=list(csv.DictReader(f))
assert [r['id'] for r in rows]==ids and all(r['complete'] in ('0','1') and r['notes'] for r in rows)
assert len(tests)==12 and len(passes)==2
print('systems',len(tests),'IDs',len(ids),'passes',passes)
print('explicit optimal vectors observed in',len(hits),'responses',hits)
