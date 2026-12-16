"""CP30 exposed structural transport controls: not discovery."""
import unittest
from tranche2_controls import arena,engine
from tranche6_controls import exact_resume
from tranche29_controls import population,return_population,complete,syntheses
from psolve.base_objects import Arena
from psolve.structural_runtime import RuntimeArena,MAX_NODES,NODE_CAP,RESIDENT_CAP,OBSERVATION_CAP
from psolve.program_kernel import Invalid

def enable(a):a.evidence_enabled=True

def large(a,i=0):
    # A generic B DAG: all eight constructor kinds, shared children,
    # arbitrary symbols (including ones that are not mathematical syntax).
    seq=a.seq(*(a.atom('payload-%d-%d'%(i,j)) for j in range(270)))
    li=a.make('list',(seq,a.atom(i)))
    se=a.make('set',(a.symbol('arbitrary'),a.atom(i)))
    rec=a.datum({'any':i})
    pair=a.make('pair',(li,se))
    return a.call('arbitrary/operation',seq,li,se,rec,pair)

def arm(family,enabled=True,mode='economic'):
    # Disable before genuine first demand (initialize emits task events).
    # Factories gain the configuration parameter below; not a post-hoc
    # subtraction or synthetic pricing comparison.
    e=return_population(mode=mode,representation=enabled,composition=False) if family=='return' else population(mode=mode,family=family,representation=enabled,composition=False)
    return complete(e)

def results(e):
    a=e.a
    # No metered export or cache perturbation in the external comparison.
    m=a.m;a.m=None
    try:return [Arena.pack(a,r.args[1].args[1].args[0]) for r in syntheses(e)]
    finally:a.m=m

class RepresentationControls(unittest.TestCase):
    def test_repeated_actual_export_and_independent_canonical_wire(self):
        a,m=arena();enable(a);b=large(a)
        w=a.pack_evidence(b);n=len(w['nodes'])
        self.assertEqual(a.evidence_stats()['resident'],0)
        c=m.count['B_export'];w2=a.pack_evidence(b)
        self.assertEqual(m.count['B_export']-c,n)
        self.assertEqual(a.evidence_stats()['resident'],1)
        p=m.paid;w3=a.pack_evidence(b)
        self.assertEqual(m.paid-p,2)
        self.assertEqual(w,w2);self.assertEqual(w2,w3)
        self.assertEqual(w3,Arena.pack(a,b))
        foreign=Arena();self.assertEqual(foreign.pack(foreign.unpack(w3)),w3)
        # General-purpose transport does not return the large retained wire.
        ordinary=a.pack(b);ordinary['root']=-1
        self.assertEqual(a.pack_evidence(b),w3)
        # A differing exact root has no learned representation.
        other=large(a,1);a.pack_evidence(other)
        self.assertEqual(a.evidence_stats()['resident'],1)

    def test_frozen_prices_and_restore_reject_forged_cache(self):
        a,m=arena();enable(a);b=large(a)
        a.pack_evidence(b);state=a.cache_state()
        a.frozen_export=True
        p=m.paid;raw=a.pack_evidence(b);self.assertEqual(m.paid-p,len(raw['nodes']))
        self.assertIs(a.cache_state(),state)
        a.frozen_export=False;a.pack_evidence(b);a.pack_evidence(b)
        state=a.cache_state();wire=Arena.pack(a,state)
        q=RuntimeArena();q.restore_cache(q.unpack(wire),True)
        self.assertEqual(q.evidence_stats(),a.evidence_stats())
        self.assertEqual(Arena.pack(q,q.cache_state()),wire)
        with self.assertRaises(Invalid):q.restore_cache(q.unpack(wire),False)
        seen,resident,stats=state.args[2].args
        row,=resident.args
        def forged(seen,resident,stats):return a.call('runtime/cache',*state.args[:2],a.call('representation/evidence-state',seen,resident,stats))
        for corrupt in (forged(seen,a.seq(a.seq(row.args[0],a.atom(row.args[1].atom+1))),stats),
                        forged(a.seq(row),resident,stats),
                        forged(seen,a.seq(row,row),stats),
                        forged(seen,resident,a.datum((1,0,1,0)))):
            with self.assertRaises(Invalid):q.restore_cache(q.unpack(Arena.pack(a,corrupt)),True)

    def test_bounded_population_eviction_and_no_foreign_reuse(self):
        a,m=arena();enable(a);bs=[large(a,i) for i in range(RESIDENT_CAP+5)]
        for b in bs:a.pack_evidence(b);a.pack_evidence(b)
        stats=a.evidence_stats()
        self.assertLessEqual(stats['resident'],RESIDENT_CAP)
        self.assertLessEqual(stats['resident_nodes'],NODE_CAP)
        self.assertGreater(stats['evictions'],0)
        p=m.count['B_export'];a.pack_evidence(bs[0])
        self.assertGreater(m.count['B_export'],p)
        for i in range(RESIDENT_CAP+5,RESIDENT_CAP+5+OBSERVATION_CAP+5):a.pack_evidence(large(a,i))
        self.assertLessEqual(len(a.evidence_seen),OBSERVATION_CAP)
        self.assertGreater(m.count['B_representation_forget'],0)

    def test_live_whole_family_ablation(self):
        for family in ('tagged','observe','return'):
            e=arm(family);d=arm(family,False)
            self.assertEqual(len(syntheses(e)),36)
            self.assertEqual(results(e),results(d))
            self.assertEqual(e.expansions,d.expansions)
            self.assertLess(e.m.paid,d.m.paid)
            self.assertGreater(e.a.evidence_hits,0)
            self.assertEqual(d.a.evidence_hits,0)
            # The return control has actual elementary proof acquisitions;
            # compare them with the matched disabled arm, never load them.
            for x,y in ((e.learn.entries,d.learn.entries),(e.growth.defs,d.growth.defs)):
                ea,da=e.a,d.a;em,dm=ea.m,da.m;ea.m=da.m=None
                try:self.assertEqual([Arena.pack(ea,q) for q in x],[Arena.pack(da,q) for q in y])
                finally:ea.m,da.m=em,dm
            self.assertFalse(e.tasks.active)

    def test_exact_live_resume_before_and_after_use(self):
        from tranche15_controls import until
        for pred in (lambda e:bool(e.a.evidence_seen),lambda e:e.a.evidence_hits>0):
            e=until(population(36,family='observe',composition=False),pred)
            exact_resume(e,1000)
            self.assertEqual(e.status,'evidence_candidate')

    def test_small_claim_has_no_representation_learning(self):
        from tranche2_controls import finish,root_verify
        e=finish(engine('1 == 1'));root_verify(e)
        self.assertEqual(e.a.evidence_hits,0)
        self.assertFalse(e.a.evidence_seen)
        self.assertFalse(e.a.evidence_wires)


class RuntimeCustodyControls(unittest.TestCase):
    def test_committed_image_and_changed_file_rejection(self):
        import tempfile,pathlib
        from candidate_readiness import runtime_identity,check_runtime,MOUNT_DIRS
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td)/'image';root.mkdir()
            for name in MOUNT_DIRS:(root/name).mkdir()
            for name in ('input.json','config.json'):(root/'mission'/name).touch()
            (root/'usr'/'bin').mkdir(parents=True)
            exe=root/'usr'/'bin'/'python3';exe.write_bytes(b'exposed inventory fixture; not executable')
            exe.chmod(0o755)
            info=runtime_identity(root);check_runtime(root,info['sha256'])
            exe.chmod(0o644)
            with self.assertRaises(ValueError):check_runtime(root,info['sha256'])
            exe.chmod(0o755);exe.write_bytes(b'changed')
            with self.assertRaises(ValueError):check_runtime(root,info['sha256'])
            (root/'reference').mkdir()
            with self.assertRaises(ValueError):runtime_identity(root)

    def test_fail_closed_missing_image_and_probe(self):
        import tempfile,pathlib
        from unittest.mock import patch
        from candidate_readiness import launch
        from tranche29_controls import CandidateCustodyControls
        with tempfile.TemporaryDirectory() as td:
            d=pathlib.Path(td);stage,digest=CandidateCustodyControls()._stage(d)
            with patch('candidate_readiness.subprocess.run') as run:
                with self.assertRaises(RuntimeError):launch(stage,digest,d/'out',True)
                self.assertFalse(run.called)
            with patch('candidate_readiness.check_runtime'),patch('candidate_readiness.probe',return_value=False),patch('candidate_readiness.subprocess.run') as run:
                with self.assertRaises(RuntimeError):launch(stage,digest,d/'out',True,d/'image','0'*64)
                self.assertFalse(run.called)
                self.assertFalse((d/'out').exists())
if __name__=='__main__':unittest.main()
