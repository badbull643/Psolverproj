import itertools,time,unittest
from psolve import joint_search as J,interface_search as I,growth as G,terms as T,reasoning as R
def task():
    x,y=T.var('x0'),T.var('x1')
    return dict(kind='auto_cut',inputs=[dict(type='int',values=[-2,-1,0,1,2])]*2,antecedent=R.encode(x+y>=2),alternative=R.encode(x+y==0),conclusion=R.encode(x+y>=0))
class Joint(unittest.TestCase):
    def test_resume_identical(self):
        _,types,rows,obs=I.problem(task())
        f=tuple(('arg',i) for i in range(len(types)))
        _,groups=I.partition(I.columns_of(f,rows),obs)
        a=J.Cursor(types,groups,30000,5);b=J.Cursor(types,groups,30000,5)
        ma=I.Meter(30000,time.monotonic()+5);mb=I.Meter(30000,time.monotonic()+5)
        a.step(ma,30000)
        while not b.done and mb.paid<30000:b.step(mb,7)
        self.assertIsNotNone(a.hit);self.assertEqual(a.hit,b.hit)
        self.assertEqual(a.paid,b.paid);self.assertEqual(a.probes,b.probes)
        self.assertEqual(a.loss,0);self.assertEqual(b.loss,0)
        self.assertEqual(J.verify_best(task(),f,a.hit),0)
    def test_loss_original_rows(self):
        t=task();_,types,rows,obs=I.problem(t)
        f=(('op','add',('arg',0),('arg',1)),)
        _,groups=I.partition(I.columns_of(f,rows),obs)
        q=J.Cursor(('int',),groups,30000,5)
        for e in [('const','bool',False),('const','bool',True),('op','lt',('const','int',0),('arg',0)),('op','lt',('arg',0),('const','int',0))]:
            v=tuple(G.vector_eval(e,(tuple(row[0] for row in q.rows),),len(q.rows)))
            self.assertEqual(q._loss(v),J.verify_best(t,f,e))
    def test_modes_and_budget(self):
        t=task()
        for mode in J.MODES:
            r=J.solve(t,mode,5,30000)
            self.assertEqual(r['status'],'certified_cut',mode)
            self.assertLessEqual(r['paid'],30000)
            self.assertTrue(I.verify(t,r['certificate'])['strict'])
        r=J.solve(t,'v181-adaptive',5,200)
        self.assertLessEqual(r['paid'],200)
    def test_negative_obstruction(self):
        t=task();t['alternative']=R.encode(T.wrap(True))
        for mode in J.MODES:
            r=J.solve(t,mode,5,30000)
            self.assertEqual(r['status'],'certified_obstruction')
    def test_cursor_bounded_pause(self):
        _,types,rows,obs=I.problem(task())
        f=tuple(('arg',i) for i in range(len(types)))
        _,groups=I.partition(I.columns_of(f,rows),obs)
        c=J.Cursor(types,groups,30000);m=I.Meter(30000,time.monotonic()+5)
        c.step(m,2);self.assertEqual(m.paid,2);self.assertFalse(c.done)
        c.step(m,3);self.assertEqual(m.paid,5);self.assertFalse(c.done)
