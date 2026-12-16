import copy,json,time,tempfile,unittest
from pathlib import Path
from psolve import growth as G, terms as T, reasoning as R, obligations as O, synthesis as Y

x,y,z,r=map(T.var,('x0','x1','x2','result'))
def task(vals,prop,out='int'):
    return dict(kind='design',inputs=[dict(type='int',values=v) for v in vals],output=out,condition=R.encode(prop))
def cut():
    return dict(kind='cut',inputs=[dict(type='int',values=[-2,-1,0,1,2])]*3,output='bool',allowed_inputs=[0,1],antecedent=R.encode((x>=1)&(y>=1)&(z>=1)),alternative=R.encode(x+y==0),conclusion=R.encode(x+y>=0))
def proof(n):
    a,b,c=map(T.var,'abc');src=a<=b
    for i in range(n):src=T.named(str(i),src&(b<=c))
    return dict(kind='proof',goal=Y.Goal(O.FactContext((src,)),'fact',a<=b).to_data(),max_depth=2)
class Growth(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.path=Path(self.temp.name)
    def solve(self,t,mode):
        f=self.path/'problem.json';f.write_text(json.dumps(t));return G.solve_contract(f,5,mode,self.path/(mode+'.json'))[0]
    def test_growth_and_roundtrip(self):
        seed=task([[-3,-1,0,2]]*2,(r<=x)&(r<=y)&((r==x)|(r==y)))
        transfer=task([[-4,-2,1,3]]*3,(r<=x)&(r<=y)&(r<=z)&((r==x)|(r==y)|(r==z)))
        for mode in ('fixed','name','cut'):
            a=self.solve(seed,mode);self.assertEqual(a['status'],'certified')
            b=self.solve(transfer,mode)
            if mode=='cut':
                self.assertEqual(b['status'],'certified');c=b['certificate'];self.assertTrue(c['used_names'])
                self.assertLess(c['grammar_cost'],c['elementary_cost'])
                self.assertTrue(G.verify_expression(json.loads(json.dumps(c)))['contract_verified'])
                c=copy.deepcopy(c);c['used_names']=[];self.assertRaises(G.Invalid,G.verify_expression,c)
            else:self.assertEqual(b['status'],'unresolved')
    def test_cut_both_obligations(self):
        a=self.solve(cut(),'cut');self.assertEqual(a['status'],'certified')
        self.assertTrue(a['verification']['antecedent_implies_intermediate'])
        self.assertTrue(a['verification']['intermediate_or_alternative_implies_conclusion'])
        self.assertTrue(a['new_definitions'])
        t=cut();t['alternative']=R.encode(T.wrap(True));self.assertEqual(self.solve(t,'cut')['status'],'unresolved')
    def test_procedure_reuse(self):
        for mode in ('fixed','cut'):
            self.assertEqual(self.solve(proof(1),mode)['status'],'certified')
            q=self.solve(proof(2),mode)
            if mode=='cut':
                self.assertEqual(q['status'],'certified');self.assertTrue(q['certificate']['used_names'])
                self.assertEqual(q['verification']['kernel_steps'],4)
                self.assertEqual(q['verification']['search_steps'],2)
            else:self.assertEqual(q['status'],'unresolved')
    def test_catalogue_corruption(self):
        self.solve(cut(),'cut');d=G.load_catalogue(self.path/'cut.json')
        d['entries'][0]['expansion']=['const','bool',True]
        self.assertRaises(G.Invalid,G.validate_catalogue,d)
if __name__=='__main__':unittest.main()
