import unittest
from psolve import lane_tasks as L,lane_task_fusion as F,task_population as Q,terms as T,reasoning as R,compose_agenda as A,symbolic_control as M
from v147_experiment import frozen,make_contexts,library,read,ROOT
class LaneTaskTests(unittest.TestCase):
    def setUp(self):self.f=frozen();self.cs=make_contexts(self.f['groups'][1],self.f)
    def test_initial_and_partial_grant(self):
        r=L.LanePopulation(self.cs,('primitive','intermediate','hierarchical'),self.f,library(),'round_robin')
        self.assertEqual(r.decision(False),0)
        self.assertEqual(r.advance(17),'trial_cutoff');self.assertEqual(r.spent,17)
        lane=r.pop.records[r.ids[0]].continuation
        self.assertEqual(r.advance(130),'trial_cutoff')
        self.assertIs(r.pop.records[r.ids[0]].continuation,lane)
        self.assertEqual(sum(x['state']['consumed'] for x in r.steps),130)
        with self.assertRaises(ValueError):r.advance(129)
    def test_grant_required_and_bounds(self):
        r=L.LanePopulation(self.cs,('primitive',),self.f,library(),'primitive')
        with self.assertRaises(ValueError):r.pop.step(r.ids[0])
        with self.assertRaises(ValueError):r.dispatch(r.ids[0],('search',129))
        self.assertEqual(r.pop.records[r.ids[0]].spent,0)
        self.assertFalse(r.cap.grants)
    def test_actual_obligation_and_reuse(self):
        r=L.LanePopulation(self.cs,('primitive','intermediate','hierarchical'),self.f,library(),'round_robin')
        r.advance(769)
        self.assertTrue(r.proof_requests);self.assertEqual(r.pop.work['transport'],len(r.checked)*len(self.cs))
        for x in r.proof_requests:
            p=r.pop.records[x['task']]
            self.assertEqual(p.status,'done');self.assertEqual(p.spec[Q.KIND],'transport')
            self.assertEqual(p.result,r.checked[x['program']])
        self.assertEqual(len(r.checked),sum(x['new'] for x in r.proof_requests))
        self.assertGreaterEqual(sum(not x['new'] for x in r.proof_requests),1)
    def test_scope_identity(self):
        co=L.sources(self.cs);g=L.sources(make_contexts(self.f['groups'][0],self.f));z=('op','root')
        self.assertNotEqual(Q.digest(L.lane_descriptor(co,'primitive')),Q.digest(L.lane_descriptor(co,'intermediate')))
        self.assertNotEqual(Q.digest(L.proof_descriptor(co,z)),Q.digest(L.proof_descriptor(g,z)))
        self.assertEqual(Q.digest(L.proof_descriptor(co,z)),Q.digest(L.proof_descriptor(co,z)))
    def test_cached_prefix_stops_at_unknown_or_positive(self):
        q=F.rejected_prefix_query();req=((0,'a'),(1,'b'),(2,'c'),(3,'a'))
        self.assertEqual(T.fast(q)({'_requests':req,'_known':(('a',False),('b',False))}),frozenset(req[:2]))
        self.assertEqual(T.fast(q)({'_requests':req,'_known':(('a',False),('b',True),('c',False))}),frozenset(req[:1]))
        self.assertEqual(T.fast(q)({'_requests':req,'_known':()}),frozenset())
        self.assertEqual(T.fast(q)({'_requests':req,'_known':(('a',False),('b',False),('c',False))}),frozenset(req))
    def test_query_pause_and_force(self):
        co=L.sources(self.cs);d=L.lane_descriptor(co,'primitive')
        rows=((Q.digest(d),d,'pending',10,0,0,('ready',True,512,0,100,(2,3,4),None)),)
        hist=tuple((i,0,i==0) for i in range(9))
        vals={'_lanes':rows,'_history':hist}
        v,spent,stale,have,projected=T.fast(L.allocation_query(1,self.f['pause_policy'],True,False))(vals)
        self.assertEqual((v[-1],spent,stale,have),(-1,512,8,True))
        force=T.fast(L.allocation_query(1,self.f['pause_policy'],True,True))(vals)
        self.assertEqual(force[0][-1],0)
        self.assertEqual(M.symbolic_choice(tuple(projected),self.f['pause_policy'],have,stale,spent)['selected'],-1)
    def test_expanded_named_program_identity(self):
        old=read(ROOT/'triple_offset_round_robin.json');pair=None;seen={}
        for x in old['proofs']:
            k=x['task']
            if k in seen and seen[k]['surface']!=x['surface']:pair=seen[k],x;break
            seen[k]=x
        self.assertIsNotNone(pair)
        a,b=pair;cs=make_contexts(self.f['groups'][0],self.f);r=L.LanePopulation(cs,old['arms'],self.f,library(),'round_robin')
        da=[]
        for x in (a,b):
            reg=r.cap.registry(old['arms'][x['lane']]);surface=R.decode(x['surface']);expanded=reg.expand(surface)
            p=reg.program(cs[0],surface);self.assertEqual(p,A.distill(cs[0],expanded))
            da.append(L.proof_descriptor(L.sources(cs),expanded))
        self.assertEqual(Q.digest(da[0]),Q.digest(da[1]))
        i=r.pop.submit(da[0]);self.assertEqual(r.pop.submit(da[1]),i);r.pop.step(i)
        self.assertEqual(r.pop.work['transport'],len(cs))
        self.assertEqual(r.pop.records[i].result,old['checked'][a['program']])
if __name__=='__main__':unittest.main()
