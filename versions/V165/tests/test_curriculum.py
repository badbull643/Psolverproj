"""V131 automatically mined families, portfolio selection, disjoint transfer."""
import unittest,copy,json
from psolve import curriculum as U,agenda as A,definitions as D,terms as T,reasoning as R,obligations as O,proofopt as P,synthesis as Y
from psolve.evaluate import witness_term
from test_agenda import transitivity,grammar
from test_planning import libraries,ctx,definition

def task(name,names,kind='named',bad=None):
    vs=tuple(map(T.var,names));a,b,c=vs[:3];h=vs[3] if len(vs)>3 else T.var('factor_'+name)
    left=T.named(name+'left',a<=b);right=T.named(name+'right',(h if bad=='middle' else b)<=c);ps=(left,right);out=a<=c
    if kind=='scaled':
        ps=ps+((h<=0 if bad=='guard' else 0<=h),);out=h*a<=h*c
    if kind=='three':
        ps=ps+(T.named(name+'third',c<=h),);out=a<=h
    context=O.FactContext(ps) if bad=='sort' else ctx(ps,(out,))
    return U.Task(name,context,out,bad is None)

def round1_inputs():
    scale,_,_,_=libraries();g=grammar((scale,transitivity()))
    train=(task('scaled_named_chain_A','abck','scaled'),task('scaled_named_chain_B','xyzj','scaled'))
    val=(task('named_chain_V','pqr'),task('scaled_chain_V','stuv','scaled'),
         task('wrong_middle_V','efgh',bad='middle'),task('missing_guard_V','lmno','scaled','guard'),task('missing_sort_V','ijk','named','sort'))
    return train,val,g
def round1_transfer():
    return (task('named_chain_T','AQR'),task('scaled_chain_T','BCDE','scaled'),task('wrong_middle_T','FGHI',bad='middle'),
            task('missing_guard_T','JKLM','scaled','guard'),task('missing_sort_T','NOP','named','sort'))
def round2_inputs(first):
    # A pre-existing certified mixed bridge plus the full automatically
    # selected portfolio. Disable the primitive leaves as explicit ablation:
    # the first-round definition must now supply the intermediate proof.
    a,b,c=map(D.hole,range(3));bridge=definition(D.Contract((D.named(0,a<=b),b<=c),(a<=c,)))
    g=grammar((bridge,*first.definitions),rules=())
    train=(task('three_named_A','pqrs','three'),task('three_named_B','tuvw','three'))
    val=(task('three_named_V','abcd','three'),task('wrong_three_V','efgh','three','middle'))
    return train,val,g
def round2_transfer():
    return (task('three_named_T','WXYZ','three'),task('wrong_three_T','QRST','three','middle'))
def run1():return U.run_round(*round1_inputs())
def run2(r):return U.run_round(*round2_inputs(D.Library.from_data(r['promoted'])))

class CurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first=run1();cls.second=run2(cls.first)
    def test_mine_interior_and_boundaries(self):
        r=self.first;self.assertTrue(U.verify_mining(r['sources'],r['mining']))
        fragments=r['mining']['fragments']
        self.assertTrue(any(f['interior'] and len(f['inside'])==3 for f in fragments))
        self.assertTrue(any(f['derived_boundary'] for f in fragments))
        selected=set(d.name for d in D.Library.from_data(r['promoted']).definitions)
        interior=[c for c in r['mining']['candidates'] if c['definition']['name'] in selected and any(all(fragments[i]['interior'] for i in e['fragments']) for e in c['evidence'])]
        self.assertTrue(interior)
    def test_portfolio(self):
        r=self.first;p=r['portfolio'];self.assertEqual(p['records'][0]['metrics']['covered'],0)
        self.assertEqual(p['selected']['metrics']['covered'],2);self.assertEqual(p['selected']['metrics']['size'],2)
        self.assertEqual(p['selected']['metrics']['negative_proofs'],0)
        q=R.decode(p['query']);self.assertTrue(R.same(T.evaluate(q,{}),R.decode(p['score'])));self.assertTrue(R.same(T.fast(q)({}),R.decode(p['score'])))
        self.assertTrue(R.same(witness_term(R.decode(p['witness_query']),{})['witness'],R.decode(p['witness'])))
        U.verify_round(r)
    def test_transfer(self):
        r=U.transfer(self.first,round1_transfer())
        self.assertEqual(r['baseline_metrics']['covered'],0);self.assertEqual(r['promoted_metrics']['covered'],2)
        self.assertEqual(r['promoted_metrics']['negative_proofs'],0)
        self.assertEqual(sum(q['report']['bundle'] is not None for q in r['agenda']),2)
    def test_second_generation(self):
        first=D.Library.from_data(self.first['promoted']);r=self.second
        self.assertTrue(all(any(c['definition'] in {d.name for d in first.definitions} for c in a['report']['calls']) for a in r['sources']))
        self.assertEqual(r['portfolio']['records'][0]['metrics']['covered'],0)
        self.assertEqual(r['portfolio']['selected']['metrics']['covered'],1);self.assertEqual(r['portfolio']['selected']['metrics']['size'],1)
        t=U.transfer(r,round2_transfer());self.assertEqual(t['promoted_metrics']['covered'],1);self.assertEqual(t['promoted_metrics']['negative_proofs'],0)
        self.assertEqual(sum(x['report']['bundle'] is not None for x in t['agenda']),1)
        # Ablate previous promotion from the same restricted training grammar.
        train,_,g=round2_inputs(first)
        base=grammar((g.definitions[0],),rules=())
        self.assertTrue(all(U.prove(t,base)['report']['bundle'] is None for t in train))
    def test_tamper_and_overlap(self):
        for which in ('inside','boundary'):
            bad=copy.deepcopy(self.first['mining']);bad['fragments'][0][which]=[]
            with self.assertRaises(ValueError):U.verify_mining(self.first['sources'],bad)
        bad=copy.deepcopy(self.first['mining']);bad['candidates'][0]['definition']['certificate']['costs']['steps']=0
        with self.assertRaises(ValueError):U.verify_mining(self.first['sources'],bad)
        train,val,g=round1_inputs()
        with self.assertRaises(ValueError):U.run_round(train,(train[0],*val),g)
        with self.assertRaises(ValueError):U.transfer(self.first,(val[0],))
    def test_budget(self):
        tr,val,g=round1_inputs();r=U.run_round(tr,val,g,U.Limits(fragment_trials=1,portfolios=1))
        self.assertIn('fragment_budget',r['mining']['stats']['reasons']);self.assertEqual(r['promoted']['definitions'],[])
    def test_validation_not_mining(self):
        train,val,g=round1_inputs();r=U.run_round(train,(val[0],),g)
        self.assertEqual(r['mining'],self.first['mining'])
        self.assertEqual(r['portfolio']['selected']['metrics']['size'],1)
    def test_inconclusive_negative_blocks_promotion(self):
        tr,val,g=round1_inputs()
        d=U.portfolio_descriptor(g,(),(val[0],val[2]),U.Limits(validation_states=1))
        r=U.portfolio(d);self.assertEqual(r['status'],'no_safe_portfolio')
        self.assertGreater(r['records'][0]['metrics']['negative_budget_open'],0)
        U.verify_portfolio(d,r)
if __name__=='__main__':unittest.main()
