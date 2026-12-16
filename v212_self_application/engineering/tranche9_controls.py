"""Exposed exact provenance reuse controls: not mathematical holdouts."""
import unittest
from tranche8_controls import DATA,POLICY_DATA,CONFIG,CONFIG5,arena,finish,events,restore,session
from psolve import curriculum as CU,acquisition_evidence as AE,scoped_proof as C
from psolve.program_kernel import Invalid
from psolve.structural_runtime import RuntimeArena

def run(data,config,reuse):
    a,m=arena();return finish(CU.Curriculum(a,m,config,CU.plan(a,data),reuse=reuse,selective=False))

def signatures(s):
    a=s.a;old=a.m;a.m=None
    try:
        return [(a.pack(r.args[0]),r.args[1].atom,a.pack(r.args[2])) for r in s.history],a.pack(s.catalogue)
    finally:a.m=old

class RegionControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full=run(DATA,CONFIG,False);cls.fast=run(DATA,CONFIG,True)
        cls.fullpolicy=run(POLICY_DATA,CONFIG5,False);cls.fastpolicy=run(POLICY_DATA,CONFIG5,True)

    def test_original_claims_certificates_and_final_acquisitions_identical(self):
        for full,fast in ((self.full,self.fast),(self.fullpolicy,self.fastpolicy)):
            self.assertEqual(signatures(full),signatures(fast));self.assertEqual(full.ticks,fast.ticks)
            self.assertLess(fast.m.paid,full.m.paid)
            self.assertEqual(fast.selection.args[1].atom,'cold')
            self.assertTrue(all(r['initial_checked_tasks']==r['initial_fragment_names']==0 for r in events(fast,'curriculum_task_start')))
            self.assertFalse(events(full,'curriculum_acquisition_region_reused'))
            starts={e['branch']:e for e in events(fast,'curriculum_task_start')}
            self.assertTrue(all(starts[e['branch']]['mode']!='cold' for e in events(fast,'curriculum_acquisition_region_reused')))
            self.assertGreater(fast.m.count['acquisition_region_hit'],0)
        self.assertEqual(len(events(self.fastpolicy,'curriculum_policy_used')),3)
        self.assertEqual(len(events(self.fastpolicy,'curriculum_policy_rollback')),3)

    def test_paid_incremental_regions_and_setup_reduction(self):
        fast=self.fast
        self.assertGreater(fast.m.count['curriculum_branch_acquisition_hit_source'],0)
        self.assertGreater(fast.m.count['curriculum_branch_acquisition_hit_program_origin'],0)
        self.assertGreater(fast.m.count['curriculum_branch_acquisition_miss_program_origin'],0)
        self.assertGreater(self.fastpolicy.m.count['curriculum_branch_acquisition_hit_policy_origin'],0)
        for full,fast in ((self.full,self.fast),(self.fullpolicy,self.fastpolicy)):
            a=[e for e in events(full,'curriculum_task_finished') if e['mode']=='candidate']
            b=[e for e in events(fast,'curriculum_task_finished') if e['mode']=='candidate']
            for x,y in zip(a,b):
                self.assertLess(y['telemetry']['setup_paid'],x['telemetry']['setup_paid'])
                self.assertEqual(x['outcome'],y['outcome'])
                self.assertEqual(x['telemetry']['program_hits'],y['telemetry']['program_hits'])
                # Cheaper setup changes exact cache warm state and paid
                # scheduling opportunities; rejection counts need not match.
                if x['telemetry']['program_rejections']>0:self.assertGreater(y['telemetry']['program_rejections'],0)

    def test_exact_record_scope_and_projection(self):
        s=self.fast;a=s.a;cat=s.catalogue;r=s.regions.lookup(cat)
        self.assertIs(r.args[2],AE.projection(a,cat))
        self.assertIs(r.args[2].args[0],cat.args[0]);self.assertIs(r.args[2].args[1],cat.args[1])
        self.assertIsNone(s.regions.lookup(CU.empty_catalogue(a)))
        ps,gs,receipts,policy=cat.args
        p,owner,ordinal=receipts.args[0].args
        altered=a.call('session/source-receipt',p,owner,a.atom(ordinal.atom+1))
        changed=a.call('session/catalogue',ps,gs,a.seq(altered,*receipts.args[1:]),policy)
        self.assertIsNone(s.regions.lookup(changed))
        other=AE.Book(a,CU.OuterArenaMeter(s.m),s.plan,dict(s.config,library_cap=31),True)
        other.record=r
        self.assertIsNone(other.lookup(cat))
        # A same-key record with a substituted activation is not a hit.
        old=s.regions.record
        try:
            s.regions.record=a.call('session/checked-acquisition-region',old.args[0],cat,
                                   AE.projection(a,CU.empty_catalogue(a)),old.args[3])
            with self.assertRaises(Invalid):s.regions.lookup(cat)
        finally:s.regions.record=old

    def test_changed_program_origin_cannot_bypass_original_checker(self):
        s=self.fast;a,m=arena();old=s.a.m;s.a.m=None
        try:cat=a.unpack(s.a.pack(s.catalogue));q=a.unpack(s.a.pack(s.plan.args[0].args[0].args[1]))
        finally:s.a.m=old
        en=CU.D.Discovery(a,m,q,CONFIG);en.initialize()
        idx=AE.PriorRegions(a,m,cat)
        ps,gs,receipts,policy=cat.args;entries,examples,stats,keys,vid,port=ps.args
        r,e0,e1,key=entries.args[0].args
        self.assertTrue(idx.hit('program_origin',entries.args[0]))
        badkey=a.seq(a.symbol('term/foreign'),*key.args[1:])
        wrong=a.call('definition/program-origin',r,e0,e1,badkey)
        self.assertFalse(idx.hit('program_origin',wrong))
        badps=a.call('library/program-state',a.seq(wrong,*entries.args[1:]),examples,stats,
                     a.seq(badkey,*keys.args[1:]),vid,port)
        changed=a.call('session/catalogue',badps,gs,receipts,policy)
        with self.assertRaises(Invalid):CU.verify_catalogue(a,m,changed,en,idx)
        self.assertGreater(m.count['acquisition_miss_program_origin'],0)
        with self.assertRaises(Invalid):CU.publish(a,m,en,changed,0,idx)

    def test_invalid_receipt_and_policy_projection_rejected_on_restore(self):
        s=self.fastpolicy;a=s.a;old=a.m;a.m=None
        try:
            snap=s.snapshot();fields=list(snap.args);ac,book=fields[8].args
            enabled,scope,record=book.args;sc,cat,proj,ordinal=record.args
            ps,gs,chosen=proj.args
            bads=[a.call('session/checked-acquisition-region',sc,cat,a.call('session/activation',ps,gs,a.atom(None)),ordinal),
                  a.call('session/checked-acquisition-region',sc,cat,proj,a.atom(ordinal.atom+1)),
                  a.atom(None)]
            wires=[]
            for bad in bads:
                fields[8]=a.call('session/retained-cache',ac,a.call('session/region-book',enabled,scope,bad))
                wires.append(a.pack(a.call('session/state',*fields)))
        finally:a.m=old
        for w in wires:
            b,n=arena();b.m=None;p=CU.plan(b,POLICY_DATA)
            with self.assertRaises(Invalid):CU.Curriculum.restore(b,n,CONFIG5,p,b.unpack(w),selective=False)

    def test_active_cached_continuation_exact(self):
        s=session(POLICY_DATA,CONFIG5)
        while not s.lease:
            self.assertFalse(s.done);s.advance()
        s.advance();self.assertGreater(s.lease,0)
        self.assertTrue(events(s,'curriculum_acquisition_region_reused'))
        t=restore(s,POLICY_DATA);off=len(s.events);finish(s);finish(t)
        self.assertEqual(s.events[off:],t.events)
        self.assertEqual((s.m.paid,s.m.count),(t.m.paid,t.m.count))
        s.a.m=t.a.m=None
        self.assertEqual(s.a.pack(s.snapshot()),t.a.pack(t.snapshot()))

    def test_no_partial_publication_and_global_stop(self):
        s=run(dict(DATA,branch_paid_cap=5),CONFIG,True)
        self.assertIsNone(s.regions.record);self.assertFalse(events(s,'curriculum_acquisition_region_reused'))
        a,m=arena();s=CU.Curriculum(a,m,CONFIG,CU.plan(a,DATA));m.cap=m.paid
        with self.assertRaises(CU.OuterStop):s.regions.lookup(s.catalogue)

if __name__=='__main__':unittest.main()
