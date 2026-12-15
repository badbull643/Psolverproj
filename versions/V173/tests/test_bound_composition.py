"""Checked local bound composition, adversarial proof guards and stress replay."""
import copy,itertools,json,random,unittest,hashlib
from pathlib import Path
from psolve import bound_composition as B,projection as P,resumable_optimization as O,reasoning as R,terms as T
from v156_stress import source,literal_witness
ROOT=Path('runs/v158_development')
def read(n):return json.loads((ROOT/(n+'.json')).read_text())
def truth(mask,edges):
    best=0;x=mask
    while True:
        if not any(x&e==e for e in edges):best=max(best,x.bit_count())
        if not x:break
        x=(x-1)&mask
    return best
class BoundCompositionTests(unittest.TestCase):
    def test_local_table_exhaustive_random(self):
        rng=random.Random(158)
        for n in range(2,8):
            es=tuple(sorted({rng.randrange(1,1<<n) for _ in range(2*n)}))
            p=B.local_pattern(n,es);self.assertTrue(B.check_pattern(p))
            self.assertEqual(p['table'],[truth(m,es) for m in range(1<<n)])
    def test_weighted_cover_valid_for_every_mask(self):
        rng=random.Random(159)
        for n in range(3,9):
            es=tuple(sorted({rng.randrange(1,1<<n) for _ in range(2*n)}))
            ds=B.partitions(tuple(range(n)),max_block=3,cap=3)+(B.edge_cover(n,es),)
            z=B.conflict_certificate(n,es,ds);b=B.verify_conflicts(n,es,z)
            for m in range(1<<n):self.assertGreaterEqual(b.upper(m),truth(m,es))
            s=B.CoveredMaximumSession(n,es,b,restarts=1)
            q=s.advance(3000)
            self.assertTrue(q['proved_relaxation']);self.assertEqual(q['upper'],truth((1<<n)-1,es))
    def test_odd_cycle_overlap_rounding(self):
        n=5;es=tuple((1<<i)|(1<<((i+1)%n)) for i in range(n))
        d=B.edge_cover(n,es);self.assertEqual(d[0],2)
        z=B.conflict_certificate(n,es,(d,));b=B.verify_conflicts(n,es,z)
        self.assertEqual(b.root_upper,2);self.assertEqual(P._upper((1<<n)-1,es),3)
    def test_bad_tables_coverage_foreign_context(self):
        es=(3,6,12,24,17);z=B.conflict_certificate(5,es,(B.edge_cover(5,es),))
        bad=copy.deepcopy(z);next(iter(bad['patterns'].values()))['table'][-1]-=1
        with self.assertRaisesRegex(ValueError,'local bound does not replay'):B.verify_conflicts(5,es,bad)
        bad=copy.deepcopy(z);bad['covers'][0]['blocks'].pop()
        with self.assertRaisesRegex(ValueError,'missing weighted coverage'):B.verify_conflicts(5,es,bad)
        with self.assertRaisesRegex(ValueError,'foreign bound context'):B.verify_conflicts(5,(3,6),z)
        # A correctly replayed but unrelated stronger pattern must not be used.
        bad=copy.deepcopy(z);old=next(iter(bad['patterns']));new=B.local_pattern(2,(1,2))
        del bad['patterns'][old];bad['patterns'][new['name']]=new
        for c in bad['covers']:
            for b in c['blocks']:
                if b['pattern']==old:b['pattern']=new['name']
        with self.assertRaisesRegex(ValueError,'not induced'):B.verify_conflicts(5,es,bad)
        bound=B.verify_conflicts(5,es,z)
        with self.assertRaisesRegex(ValueError,'foreign bound context'):B.CoveredMaximumSession(5,(3,6),bound)
    def test_named_exact_search_proof_and_transfer(self):
        n=5;es=tuple((1<<i)|(1<<((i+1)%n)) for i in range(n))
        z=B.conflict_certificate(n,es,(B.edge_cover(n,es),));b=B.verify_conflicts(n,es,z)
        s=B.CoveredMaximumSession(n,es,b);q=s.advance(3000)
        p=B.search_proof(n,es,z,3000,q)
        self.assertEqual(B.verify_search_proof(p),2)
        # Copy the proven conflict pattern to two disjoint blocks.
        larger=es+tuple(e<<n for e in es);defs=((1,((tuple(range(n)),1),(tuple(range(n,2*n)),1))),)
        cert=B.conflict_search_certificate(2*n,larger,defs,[p]);bound=B.verify_conflict_search(2*n,larger,cert)
        self.assertEqual(bound.root_upper,4);self.assertEqual(bound.upper(3),2)
        # A different local graph cannot inherit the bound.
        with self.assertRaisesRegex(ValueError,'no matching'):B.conflict_search_certificate(2*n,larger[:-1],defs,[p])
        bad=copy.deepcopy(p);bad['result']['upper']=bad['result']['relaxation_lower']=1
        bad['name']='search_'+B.digest({k:v for k,v in bad.items() if k!='name'})
        with self.assertRaisesRegex(ValueError,'did not replay'):B.verify_search_proof(bad)
    def test_recorded_dim3_exact_and_dim5_source_replay(self):
        base,table=read('cap3_baseline'),read('cap3_table')
        self.assertEqual(base['stages'][-1]['search']['upper'],10)
        last=table['stages'][-1]['search'];self.assertEqual((last['relaxation_lower'],last['upper']),(9,9))
        self.assertLess(last['expanded'],100000)
        self.assertEqual(B.verify_search_proof(read('named_cap3_search')),9)
        t=source();p={'N':5}
        with self.assertRaisesRegex(P.Unsupported,'ground size cap'):P.inspect(P.descriptor(t,p))
        a=B.verify_source(t,p,read('cap5_table_cert'));b=B.verify_source_search(t,p,read('cap5_search_cert'))
        self.assertEqual((a.root_upper,b.root_upper),(108,81))
        z=read('cap5_result')
        self.assertFalse(z['global_projection_performed'])
        self.assertEqual(z['ground'],243);self.assertEqual(z['upper'],81)
        self.assertGreater(z['lower'],0);self.assertLessEqual(z['lower'],81)
        self.assertTrue(literal_witness(5,R.decode(z['witness']['witness'])))
        with self.assertRaisesRegex(ValueError,'foreign bound context'):B.verify_source(t,{'N':4},read('cap5_table_cert'))
    def test_recorded_same_node_budgets_and_tasks(self):
        base=read('cap4_baseline')['stages'];local=read('cap4_table')['stages'];hier=read('cap4_hierarchical')['stages']
        self.assertEqual([v['search']['upper'] for v in base],[49,48])
        self.assertEqual([v['search']['upper'] for v in local],[36,35])
        self.assertEqual([v['search']['upper'] for v in hier],[27,27])
        t=read('task_control')
        self.assertTrue(t['retained'])
        self.assertEqual([(x['status'],x['spent']) for x in t['phases']],[('pending',1024),('done',3000)])
        self.assertEqual(t['solve']['search'],read('cap3_table')['stages'][0]['search'])
        self.assertEqual(t['foreign_result']['error'],'foreign bound certificate')
        self.assertTrue(all(any(e['id']==r['coverage_task'] and e['kind']=='term' and e['status']=='done' for e in t['events']) for r in t['large_evidence']))
        self.assertEqual(read('cycle_truth')['exact'],7)
    def test_protocol_frozen(self):
        for line in (ROOT/'protocol_freeze.txt').read_text().splitlines():
            d,p=line.split();self.assertEqual(hashlib.sha256(Path(p).read_bytes()).hexdigest(),d)

if __name__=='__main__':unittest.main()
