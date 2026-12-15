import unittest,time
from psolve import open_growth as V,interface_search as I,terms as T,reasoning as R,growth as G
from test_joint_v181 import task
class OpenGrowth(unittest.TestCase):
    def test_open_modes(self):
        for mode in V.NEW:
            r=V.solve(task(),mode,30000,6,V.empty())
            self.assertEqual(r['status'],'certified_cut',mode)
            self.assertTrue(V.verify(task(),r['certificate'])['strict'])
            self.assertLessEqual(r['paid'],30000)
    def test_no_input_arity_ceiling(self):
        x,y=T.var('x0'),T.var('x5')
        t=dict(kind='auto_cut',inputs=[dict(type='bool',values=[False,True])]*6,
               antecedent=R.encode(x&y),alternative=R.encode(T.wrap(False)),conclusion=R.encode(x|y))
        r=V.solve(t,'v184-obligation',30000,6)
        self.assertEqual(r['status'],'certified_cut');self.assertEqual(r['rows'],64)
    def test_unbounded_catalogue_validation(self):
        entries=[]
        for i in range(30):
            b=('op','add',('arg',0),('const','int',i))
            entries.append(dict(name=V.identity(('int',),'int',b),inputs=['int'],output='int',body=b))
        self.assertEqual(len(V.validate_catalogue(dict(kind='v184_definitions',entries=entries))),30)
    def test_promotion_exact(self):
        t=task();r=V.solve(t,'v184-obligation',30000,6)
        data,added,_=V.promote(t,r,V.empty(),I.Meter(30000,time.monotonic()+6))
        self.assertEqual(len(data['entries']),len(added));V.validate_catalogue(data)
        if added:
            data['entries'][0]['body']=('arg',999)
            with self.assertRaises(G.Invalid):V.validate_catalogue(data)
    def test_obstruction(self):
        t=task();t['alternative']=R.encode(T.wrap(True))
        for mode in V.NEW:self.assertEqual(V.solve(t,mode)['status'],'certified_obstruction')
