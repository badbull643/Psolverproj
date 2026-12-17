"""CP29 structural economic and custody-readiness controls (exposed)."""
import unittest
from tranche2_controls import arena,CONFIG,engine
from tranche6_controls import exact_resume
from tranche15_controls import finish,until
from tranche20_controls import lit,ref,typ,tup
from tranche21_controls import root
from tranche23_controls import TRANSFER
from psolve import construction as GC,construction_economics as EC,construction_policy as SP,scoped_proof as C,proof_rules as Q
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid

def events(e,status):return [x for x in e.events if x['status']==status]
def policies(e):return [r for q,r in e.tasks.memo.items() if q.op=='task/construction-policy']
def syntheses(e):return [r for q,r in e.tasks.memo.items() if q.op=='task/synthesize']

def population(n=36,mode='economic',family='tagged',representation=True,composition=True):
    a,m=arena();m.cap=20_000_000
    import time
    m.deadline=time.monotonic()+90
    anchor=C.task(a,Q.const(a,False))
    t=typ(a,'atom')
    if family=='tagged':
        types=(t,t,t,t)
        h=a.call('synth/hole',a.atom(0),t)
        pattern=a.call('synth/tagged',a.symbol('object/box'),a.seq(h,h))
        qs=[GC.request(a,anchor,types,tuple(a.atom('value-%d-%d'%(i,j)) for j in range(4)),pattern) for i in range(n)]
    elif family=='observe':
        types=(typ(a,'object'),)
        pattern=a.call('synth/observes',a.symbol('count'),a.seq(a.call('synth/source',a.atom(1))))
        qs=[GC.request(a,anchor,types,(a.call('object/payload',a.atom(str(i)),a.seq(a.atom(i))),),pattern) for i in range(n)]
    else:raise AssertionError(family)
    level=qs
    while len(level)>1:
        level=[root(a,anchor,level[i:i+8]) for i in range(0,len(level),8)]
    c=dict(CONFIG,frontier_states=2000,paid_cap=20_000_000,wall_seconds=90)
    c['structural_representation_optimization']=representation
    c['structural_strategy_composition']=composition
    if mode=='eager':c['construction_policy_economics']=False
    if mode=='disabled':c['structural_self_optimization']=False
    e=Discovery(a,m,level[0],c);e.initialize();return e

def complete(e,expected='evidence_candidate'):
    for _ in range(5000):
        if e.status!='searching':break
        e.expand()
    assert e.status==expected,e.stats()
    return e

def report(e):
    quotes=[z['decision'] for z in events(e,'construction_purchase_decision') if z['decision'] is not None]
    return dict(paid=e.m.paid,expansions=e.expansions,status=e.status,syntheses=len(syntheses(e)),policies=len(policies(e)),
                first_quote=quotes[0] if quotes else None,last_quote=quotes[-1] if quotes else None,
                purchases=[z for z in quotes if z['decision']=='purchase'],
                uses=len(events(e,'construction_policy_reused'))+len(events(e,'construction_policy_consumed')),
                rollback=len(events(e,'construction_policy_rollback')),
                gate_paid=sum(z['decision_paid'] for z in events(e,'construction_purchase_decision')),
                trial_slice_paid=sum(z['slice_paid'] for z in events(e,'construction_policy_trial'))+sum(z['slice_paid'] for z in events(e,'construction_policy_checked')),
                trial_worklet_paid=sum(z['delta'] for z in events(e,'worklet_slice') if z['kind']=='construction-policy'),
                activation_paid=sum(z['activation_paid'] for z in events(e,'construction_policy_reused')+events(e,'construction_policy_consumed')),
                rollback_paid=sum(z['rollback_paid'] for z in events(e,'construction_policy_rollback')))

def return_population(n=36,rollback_at=24,mode='economic',representation=True,composition=True,repeat_first=1):
    a,m=arena();m.cap=20_000_000
    import time
    m.deadline=time.monotonic()+90
    def eq(x,y):return C.task(a,a.call('term/eq',Q.const(a,x),Q.const(a,y)))
    p0,p1=eq(1,1),eq(2,2);anchor=eq(100,101)
    anchors=[p0 if i==rollback_at else eq(100+i,101+i) for i in range(n)]
    types=a.seq(*(typ(a,'receipt') for _ in range(repeat_first+1)));pattern=a.call('synth/return-for')
    groups=[]
    for k in range(0,n,6):
        steps=(lit(a,p0),lit(a,p1))+tuple(a.call('build/synthesize',lit(a,q),lit(a,types),tup(a,*(ref(a,0) for _ in range(repeat_first)),ref(a,1)),lit(a,pattern)) for q in anchors[k:k+6])
        groups.append(a.call('task/build',anchor,a.seq(*steps),tup(a,*(ref(a,j) for j in range(2,len(steps))))))
    c=dict(CONFIG,frontier_states=2000,paid_cap=20_000_000,wall_seconds=90)
    c['structural_representation_optimization']=representation
    c['structural_strategy_composition']=composition
    if mode=='eager':c['construction_policy_economics']=False
    if mode=='disabled':c['structural_self_optimization']=False
    e=Discovery(a,m,root(a,anchor,groups),c);e.initialize();return e

class EconomicConstructionControls(unittest.TestCase):
    def test_small_actual_proof_debt_defers_policy(self):
        enabled=finish(engine(TRANSFER));other=engine(TRANSFER)
        other.config=dict(other.config,construction_policy_economics=False);finish(other)
        ev=report(enabled);self.assertEqual(enabled.status,'unresolved')
        self.assertEqual(ev['policies'],0);self.assertEqual(ev['last_quote']['decision'],'defer')
        self.assertFalse(events(enabled,'construction_policy_trial'))
        self.assertLess(enabled.m.paid,other.m.paid)
        self.assertEqual([r.args[0] for r in syntheses(enabled)],list(enabled.tasks.construction_index['task/synthesize'][i].args[0] for i in range(4)))
        # Same actual fresh inputs and original debts, not same scheduling.
        def debts(e):return sorted(str(z['request']) for z in events(e,'information_debt_request') if z['dependency_status']=='open')
        self.assertEqual(debts(enabled),debts(other))

    def test_two_general_structural_populations_pay_off(self):
        for family in ('tagged','observe'):
            e=complete(population(36,family=family));direct=complete(population(36,'disabled',family))
            r,=policies(e);self.assertEqual(r.args[2].args[3].atom,'checked-prefix-improvement')
            self.assertEqual(len(r.args[0].args),10)
            self.assertEqual(r.args[0].args[8].args[-1].atom,'purchase')
            self.assertLess(e.m.paid,direct.m.paid)
            self.assertGreaterEqual(report(e)['uses'],30)
            self.assertEqual(len(syntheses(e)),len(syntheses(direct)))
            self.assertEqual([e.a.pack(r.args[1].args[1].args[1].args[0]) for r in syntheses(e)],
                             [direct.a.pack(r.args[1].args[1].args[1].args[0]) for r in syntheses(direct)])
            self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
            self.assertFalse(e.tasks.active);self.assertFalse(e.tasks._construction_policy_arms)

    def test_return_policy_rollback_and_unfunded_revision(self):
        e=complete(return_population());r,=policies(e)
        self.assertEqual(len(events(e,'construction_policy_rollback')),1)
        self.assertTrue(any(SP.rolled(s,r,e.a,e.tasks.memo) for s in syntheses(e)))
        q=report(e)['last_quote'];self.assertEqual(q['prefix'],2);self.assertEqual(q['decision'],'defer')
        self.assertEqual(len(syntheses(e)),36)
        self.assertFalse(e.tasks.active)

    def test_prices_and_purchase_cannot_be_forged(self):
        e=complete(population(8));a=e.a
        r=next(r for r in syntheses(e) if r.args[2].args[1].op=='worklet/synthesis-priced')
        t=r.args[0];s=r.args[2].args[1];price=s.args[5]
        # Direct independent execution of each prefix matches the trace
        # price after subtracting explicit per-candidate observation fees.
        for n,observed in enumerate(price.args[4].args,1):
            outer=a.m;pm=EC.PriceMeter(outer);export=a.frozen_export
            a.m=pm;a.frozen_export=True
            try:o,d=GC.plan(a,t,e.tasks.memo,s.args[0].atom,n)
            finally:a.m=outer;a.frozen_export=export
            self.assertIs(o,s.args[1]);self.assertEqual(d.args,s.args[2].args[:n])
            self.assertEqual(pm.paid,observed.atom-n)
        bogus=a.call(price.op,*price.args[:-1],a.atom(price.args[-1].atom+1))
        wrong=a.call(s.op,*s.args[:5],bogus)
        with self.assertRaises(Invalid):GC.restore_state(a,t,wrong,e.tasks.memo)
        policy,=policies(e);p=policy.args[0];gate=p.args[8]
        fake=a.call(gate.op,*gate.args[:4],a.atom(gate.args[4].atom+1),*gate.args[5:])
        with self.assertRaises(Invalid):SP.parts(a,a.call(p.op,*p.args[:8],fake,p.args[-1]),e.tasks.memo)

    def test_resume_with_prices_and_during_funded_trial(self):
        for pred in (lambda e:any(z['decision'] and z['decision']['decision']=='defer' for z in events(e,'construction_purchase_decision')),
                     lambda e:any(j.kind=='construction-policy' and len(j.state.args[0].args)==1 for j in e.agenda.jobs.values()),
                     lambda e:bool(events(e,'construction_policy_reused'))):
            e=until(population(12),pred)
            exact_resume(e,1000)
            self.assertEqual(e.status,'evidence_candidate')

class CandidateCustodyControls(unittest.TestCase):
    def _stage(self,d):
        import json
        from candidate_readiness import prepare
        inp=d/'original.json';cfg=d/'limits.json';stage=d/'staged'
        inp.write_text(json.dumps(dict(schema='psolver-v185',kind='evaluate',parameters={},term='1 == 1')))
        cfg.write_text(json.dumps(CONFIG))
        return stage,prepare(stage,inp,cfg)

    def test_manifest_rejects_changed_input_source_or_extra_file(self):
        import tempfile,pathlib
        from candidate_readiness import check
        with tempfile.TemporaryDirectory() as td:
            stage,digest=self._stage(pathlib.Path(td));check(stage,digest)
            for name in ('input.json','config.json','source/psolve/worker.py'):
                p=stage/name;raw=p.read_bytes()
                p.write_bytes(raw+b' ')
                with self.assertRaises(ValueError):check(stage,digest)
                p.write_bytes(raw);check(stage,digest)
            p=stage/'source'/'psolve'/'unexpected.txt';p.write_text('test')
            with self.assertRaises(ValueError):check(stage,digest)
            p.unlink()
            with self.assertRaises(ValueError):check(stage,'0'*64)

    def test_failed_probe_never_runs_primary(self):
        import tempfile,pathlib
        from unittest.mock import patch
        from candidate_readiness import launch
        with tempfile.TemporaryDirectory() as td:
            d=pathlib.Path(td);stage,digest=self._stage(d)
            with patch('candidate_readiness.probe',return_value=False),patch('candidate_readiness.subprocess.run') as run:
                with self.assertRaises(RuntimeError):launch(stage,digest,d/'out',True)
                self.assertFalse(run.called);self.assertFalse((d/'out').exists())
            with self.assertRaises(ValueError):launch(stage,digest,d/'out',False)

    def test_separate_process_replays_exposed_claim_and_rejects_tamper(self):
        import tempfile,pathlib,os,sys,subprocess,json
        from candidate_readiness import verify
        with tempfile.TemporaryDirectory() as td:
            d=pathlib.Path(td);stage,digest=self._stage(d);out=d/'exposed'
            # Ordinary disclosed engineering execution, explicitly not a
            # fallback path in the custody launcher.
            env=dict(os.environ,PYTHONPATH=str(stage/'source'),PYTHONDONTWRITEBYTECODE='1')
            subprocess.run([sys.executable,'-B','-m','psolve.worker','--input',str(stage/'input.json'),'--config',str(stage/'config.json'),'--directory',str(out)],env=env,check=True)
            self.assertEqual(verify(stage,digest,out)['status'],'replayed_claim')
            p=out/'result.json';r=json.loads(p.read_bytes());r['identity']['input']='0'*64;p.write_text(json.dumps(r))
            with self.assertRaises(subprocess.CalledProcessError):verify(stage,digest,out)

if __name__=='__main__':unittest.main(verbosity=2)
