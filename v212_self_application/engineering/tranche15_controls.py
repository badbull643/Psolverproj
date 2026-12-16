"""Exposed structural recursion controls, NOT mathematical discovery."""
import unittest
from tranche2_controls import engine
from tranche6_controls import exact_resume
from psolve import recursive_programs as R, scoped_proof as C, programs as P, discovery as D
from psolve.program_kernel import Invalid

TERM='((((0==0 and 1==1) and 2==2) and ((3==3 and 4==4) and 5==5)) and (((6==6 and 7==7) and 8==8) and 9==9))'

def until(e,pred):
    for _ in range(1000):
        if pred(e):return e
        if e.status!='searching':break
        e.expand()
    if not pred(e):raise AssertionError(e.stats())
    return e

def finish(e):return until(e,lambda z:z.status!='searching')
def pause(e):return until(e,lambda z:any(j.kind=='recursive-call' and j.status=='waiting' and j.waiting.op=='task/recursive-call' for j in z.agenda.jobs.values()))
def calls(e):return [(q,r) for q,r in e.tasks.memo.items() if q.op=='task/recursive-call']

class RecursiveControls(unittest.TestCase):
    def test_cold_acquisition_and_actual_same_name_recursion(self):
        e=engine(TERM);a=e.a
        self.assertFalse(e.recursive.entries);self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        finish(e);self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(C.replay(a,e.m,e.root_task,e.certificate))
        self.assertEqual(len(e.recursive.entries),1)
        origin,=e.recursive.entries.values()
        name,cap,slot,rows=R.entry_parts(a,origin)
        for r in rows.args:self.assertIs(e.tasks.memo[r.args[0]],r)
        self.assertIs(R.derive(a,e.m,e.learn,*rows.args,slot,e.tasks.memo),origin)
        self.assertGreaterEqual(len(e.recursive.successes),1)
        actual=0;base=0
        for q,r in calls(e):
            self.assertIs(R.binding(a,e.m,q,r.args[2],e.tasks.memo),r.args[1])
            for child in r.args[2].args[1].args:
                dep=child.args[0]
                if dep.op=='task/recursive-call':
                    self.assertIs(dep.args[1],q.args[1]);self.assertTrue(R.proper(a,R.parts(a,q)[0],R.parts(a,dep)[0]))
                    self.assertIs(e.tasks.memo[dep],child);actual+=1
                else:base+=1
        self.assertGreaterEqual(actual,2);self.assertGreater(base,0)
        self.assertTrue(any(v['status']=='recursive_self_request' and v['dependency_status']=='open' for v in e.events))
        self.assertFalse(e.tasks.active)

    def test_exact_resume_during_same_name_request(self):
        e=pause(engine(TERM));exact_resume(e,1000)
        self.assertEqual(e.status,'certificate_candidate')
        self.assertTrue(e.recursive.successes)

    def test_forged_origin_and_foreign_dependency_rejected(self):
        e=finish(engine(TERM));a=e.a
        k,origin=next(iter(e.recursive.entries.items()))
        name,cap,slot,rows=origin.args
        wrong=a.call('definition/recursive-origin',a.symbol('forged'),cap,slot,rows)
        snapshot=e.recursive.snapshot()
        forged=a.call('recursive/book',a.seq(a.seq(k,wrong)),*snapshot.args[1:])
        with self.assertRaises(Invalid):R.Book.restore(a,e.m,forged,e.tasks.memo)
        q,r=next((q,r) for q,r in calls(e) if any(x.args[0].op=='task/recursive-call' for x in r.args[2].args[1].args))
        _,deps,p=r.args[2].args
        bad=a.call('evidence/recursive-call',q,a.seq(*reversed(deps.args)),p)
        with self.assertRaises(Invalid):R.binding(a,e.m,q,bad,e.tasks.memo)
        self.assertFalse(R.allowed_parent(a,q,q))
        self.assertFalse(R.allowed_parent(a,None,q))

    def test_base_result_cannot_be_promoted_to_proof_authority(self):
        e=finish(engine(TERM));q,r=calls(e)[0]
        with self.assertRaises(Invalid):e.tasks.value_proof(q)
        with self.assertRaises(Invalid):P.checked(e.a,e.m,r.args[2])

    def test_false_terminal_remains_unresolved_and_retains_failed_route(self):
        e=finish(engine(TERM.replace('9==9','9==10')))
        self.assertEqual(e.status,'unresolved');self.assertIsNone(e.certificate)
        self.assertTrue(e.recursive.failures);self.assertTrue(e.recursive.entries)
        self.assertFalse(e.tasks.active)

    def test_ordinary_route_remains_and_no_free_gain_claim(self):
        e=engine(TERM);e.recursive.offer=lambda t:None
        finish(e)
        self.assertEqual(e.status,'certificate_candidate');self.assertFalse(calls(e))
        self.assertTrue(C.replay(e.a,e.m,e.root_task,e.certificate))
        live=finish(engine(TERM))
        self.assertGreater(len(calls(live)),0)
        self.assertEqual(live.a.pack(live.certificate),e.a.pack(e.certificate))

if __name__=='__main__':unittest.main()
