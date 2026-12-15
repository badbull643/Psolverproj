import unittest
from psolve import route_search as V,interface_search as I,terms as T,reasoning as R
from test_joint_v181 import task
class Routes(unittest.TestCase):
    def test_modes_and_reserve(self):
        for mode in V.NEW:
            t=task();a=V.solve(t,mode,5,30000)
            self.assertEqual(a['status'],'certified_cut',mode)
            self.assertTrue(I.verify(t,a['certificate'])['strict'])
            self.assertLessEqual(a['paid'],30000)
            self.assertTrue(all(e['kind']=='probe' and e['route']==0 for e in a['events'] if e['direct_before']<min(1024,a['direct_target'])))
    def test_rotation_retained_bounds(self):
        x,y,z=map(T.var,('x0','x1','x2'))
        t=dict(kind='auto_cut',inputs=[dict(type='int',values=v) for v in [[-5,-2,0,2,3],[-4,-1,0,1,4],[-2,1,3]]],
            antecedent=R.encode((x+y)*z>1),alternative=R.encode((x+y)*z==0),conclusion=R.encode((x+y)*z>=0))
        for mode in V.NEW:
            a=V.solve(t,mode,5,30000)
            self.assertLessEqual(a['paid'],30000)
            self.assertTrue(all(e['active']<=V.ACTIVE and e['retained']<=V.RETAINED for e in a['transitions']))
            self.assertEqual(sum(o['trials'] for o in a['offers']),a['counts'].get('separator_trial',0))
            self.assertTrue(any(e['action']=='pause' for e in a['transitions']))
            for o in a['offers']:
                self.assertEqual(o['trials'],sum(e['after']-e['before'] for e in a['events'] if e['kind']=='probe' and e['route']==o['id']))
    def test_negative(self):
        t=task();t['alternative']=R.encode(T.wrap(True))
        for mode in V.NEW:self.assertEqual(V.solve(t,mode,5,30000)['status'],'certified_obstruction')
