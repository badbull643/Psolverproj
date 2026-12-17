"""Exposed actual whole continuation and heterogeneous strategy portfolio tests."""
import unittest
from tranche2_controls import arena,CONFIG
from tranche6_controls import exact_resume
from tranche15_controls import until
from tranche20_controls import typ
from tranche21_controls import root
from tranche29_controls import population,return_population,complete,events,policies,syntheses
from tranche31_controls import raw_outputs
from psolve import strategy_episode as SE,construction as GC,scoped_proof as C,proof_rules as Q
from psolve.discovery import Discovery
from psolve.program_kernel import Invalid

def with_episode(e,width=1):
    e.config=dict(e.config,strategy_episode_width=width,strategy_recursive_tasks=False)
    e.strategy_episode=SE.Book(e.a,width)
    return e

def mixed(width=2,n=15):
    import time
    a,m=arena();m.cap=20_000_000;m.deadline=time.monotonic()+120
    anchor=C.task(a,Q.const(a,False))
    t=typ(a,'atom');types=(t,t,t,t)
    h=a.call('synth/hole',a.atom(0),t)
    p=a.call('synth/tagged',a.symbol('object/box'),a.seq(h,h))
    tags=[GC.request(a,anchor,types,tuple(a.atom('mix-%d-%d'%(i,j)) for j in range(4)),p) for i in range(n)]
    p=a.call('synth/observes',a.symbol('count'),a.seq(a.call('synth/source',a.atom(1))))
    obs=[GC.request(a,anchor,(typ(a,'object'),),(a.call('object/payload',a.atom(str(i)),a.seq(a.atom(i))),),p) for i in range(n)]
    level=tags[:8]+obs[:8]+tags[8:]+obs[8:]
    while len(level)>1:level=[root(a,anchor,level[i:i+8]) for i in range(0,len(level),8)]
    c=dict(CONFIG,frontier_states=2000,paid_cap=20_000_000,wall_seconds=120,strategy_episode_width=width,strategy_recursive_tasks=False)
    e=Discovery(a,m,level[0],c);e.initialize();return e

class StrategyEpisodeControls(unittest.TestCase):
    def test_single_comparison_and_exact_resume(self):
        e=until(with_episode(population(12)),lambda e:bool(e.strategy_episode.report))
        r=e.strategy_episode.report;rows=r.args[1].args
        self.assertEqual(len(rows),2)
        self.assertTrue(SE.comparable(e.a,rows[1],rows[0]))
        self.assertEqual(r.args[2].atom,0)
        self.assertEqual(sum(x.args[6].atom for x in rows),sum(v for k,v in e.m.count.items() if k.startswith('meta_trial_')))
        self.assertGreater(e.strategy_episode.live-e.strategy_episode.begin,sum(x.args[6].atom for x in rows))
        exact_resume(e,1000)
        self.assertEqual(e.status,'evidence_candidate')
        self.assertEqual(len(events(e,'strategy_episode_terminal')),1)
        self.assertEqual(raw_outputs(e),raw_outputs(complete(population(12))))
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)

    def test_return_full_path_prefers_direct(self):
        e=until(with_episode(return_population()),lambda e:bool(e.strategy_episode.report))
        r=e.strategy_episode.report;rows=r.args[1].args
        self.assertTrue(SE.comparable(e.a,rows[1],rows[0]))
        self.assertEqual(r.args[2].atom,1)
        self.assertLess(rows[1].args[5].atom,rows[0].args[5].atom)
        exact_resume(e,2500)
        self.assertEqual(e.status,'evidence_candidate')
        self.assertFalse(policies(e)) # live pending purchase was bypassed
        self.assertFalse(events(e,'construction_policy_rollback'))
        self.assertGreater(e.a.value(rows[0].args[9])['events']['construction_policy_rollback'],0)
        self.assertEqual(e.a.value(rows[1].args[9])['events']['construction_policy_rollback'],0)
        self.assertEqual(raw_outputs(e),raw_outputs(complete(return_population(mode='disabled'))))

    def test_actual_bounded_incomplete_arm(self):
        e=until(with_episode(return_population()),lambda e:e.strategy_episode.armed)
        a=e.a;e.strategy_episode.armed=False
        snap=e.snapshot_object()
        for quota in (SE.MIN_QUOTA,81000):
            t=SE.request(a,snap,1,quota);start=e.m.paid
            r=SE.execute(a,e.m,t,0,e.config)
            self.assertEqual(r.args[1].atom,'incomplete')
            self.assertIs(r.args[7],a.atom(None));self.assertIs(r.args[9],a.atom(None))
            self.assertLessEqual(r.args[6].atom,quota)
            self.assertGreaterEqual(e.m.paid-start,r.args[6].atom)

    def test_heterogeneous_portfolio(self):
        e=complete(mixed());r=e.strategy_episode.report;self.assertIsNotNone(r)
        t,rows,chosen,route=r.args
        self.assertEqual(len(t.args[2].args),2);self.assertEqual(len(rows.args),4)
        self.assertEqual(len(set(r.args[0] for r in rows.args)),4)
        self.assertTrue(all(SE.comparable(e.a,x,rows.args[0]) for x in rows.args))
        self.assertEqual(raw_outputs(e),raw_outputs(complete(mixed(0))))
        self.assertEqual(len(syntheses(e)),30)

    def test_incomplete_arms_do_not_authorize_change_and_forgery_refused(self):
        e=until(with_episode(population(12)),lambda e:bool(e.strategy_episode.report))
        a=e.a;t,rs,chosen,route=e.strategy_episode.report.args
        row=rs.args[1]
        bad=a.call(row.op,*row.args[:6],a.atom(row.args[6].atom+1),*row.args[7:])
        with self.assertRaises(Invalid):SE.selection(a,t,(rs.args[0],bad))
        incomplete=a.call(row.op,row.args[0],a.symbol('incomplete'),*row.args[2:7],a.atom(None),row.args[8],a.atom(None))
        self.assertEqual(SE.selection(a,t,(rs.args[0],incomplete)).args[2].atom,0)
        forged=a.call(e.strategy_episode.report.op,t,a.seq(rs.args[0],incomplete),chosen,route)
        wire=a.call('strategy/episode-state',a.atom(False),forged,a.atom(e.strategy_episode.begin),a.atom(e.strategy_episode.live))
        old=a.m;a.m=None
        try:
            with self.assertRaises(Invalid):SE.Book.restore(a,1,wire,e.config)
        finally:a.m=old
if __name__=='__main__':unittest.main(verbosity=2)
