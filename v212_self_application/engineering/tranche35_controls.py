"""External readiness controls. Disclosed plumbing cases, never held-out."""
import collections,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import candidate_readiness as CR,discovery_campaign as DC,campaign_score as CS

def literal(term):
    return dict(schema='psolver-v185',kind='evaluate',parameters={},term=term)

def fixture(f):
    # Existing elementary syntax and trivial exposed claims; the private
    # independent suite must not use these as held-out problems.
    train=['1 == 1','2 == 2','(1 == 1 and 2 == 2)']
    validate=['3 == 3','4 == 4']
    transfer=['5 == 5','6 == 6','False']
    curr=dict(schema='psolver-v212-curriculum',branch_paid_cap=f['branch_paid_cap'],branch_steps=f['branch_steps'],
              tasks=[dict(role=role,mission=literal(t)) for role,ts in [('train',train),('validate',validate),('transfer',transfer)] for t in ts])
    cold=[literal(t) for t in ['10 == 10','11 == 11','12 == 12','13 == 13','14 == 14','15 == 15','16 == 16','True']]
    return dict(schema='psolver-discovery-input-1',cold=cold,curriculum=curr)

def dummy_image(d):
    # Inventory plumbing only, not an executable or attested image.
    d.mkdir()
    for name in CR.MOUNT_DIRS:(d/name).mkdir()
    for name in ('input.json','config.json'):(d/'mission'/name).touch()
    (d/'usr/bin').mkdir(parents=True);(d/'usr/bin/python3').write_text('mock runtime inventory')
    return CR.runtime_identity(d)['sha256']

def exposed_run(stage,out,curr=False):
    # Explicit, independent *engineering* call, never a launcher fallback.
    env=dict(os.environ,PYTHONPATH=str(stage/'source'),PYTHONDONTWRITEBYTECODE='1')
    module='psolve.curriculum_worker' if curr else 'psolve.worker'
    subprocess.run([sys.executable,'-B','-m',module,'--input',str(stage/'input.json'),'--config',str(stage/'config.json'),'--directory',str(out)],env=env,check=True,timeout=60)

class CandidateFreezeControls(unittest.TestCase):
    def test_exact_frozen_candidate_and_empty_boundary(self):
        f=DC.freeze()
        self.assertEqual(len(f['source_files']),60)
        self.assertTrue(f['cold_config']['structural_handoffs'])
        self.assertTrue(f['cold_config']['construction_search'])
        self.assertEqual(f['cold_config']['strategy_episode_width'],0)
        self.assertEqual(f['source_sha256'],'2e048fcf8330a2f7be61f324676ef5a603e90b17a16bebd0cc82a31a81857262')

    def test_precommit_all_cases_and_reject_overlap(self):
        f=DC.freeze();data=fixture(f)
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);image=d/'runtime';sha=dummy_image(image);root=d/'campaign';inp=d/'private.json';CR.save(inp,data)
            ref='a'*64;commit=DC.prepare(root,inp,image,sha,ref);m=DC.check(root,commit)
            self.assertEqual(len(m['cases']),9)
            for x in m['cases']:
                s=root/'cases'/x['case']
                self.assertFalse(any(ref in p.read_text() for p in (s/'manifest.json',s/'input.json',s/'config.json')))
            with self.assertRaises(ValueError):DC.check(root,'0'*64)
            p=root/'cases/cold-01/config.json';raw=p.read_bytes();p.write_bytes(raw+b' ')
            with self.assertRaises(ValueError):DC.check(root,commit)
            p.write_bytes(raw)
            self.assertEqual(DC.check(root,commit),m)
            data['cold'][0]=data['curriculum']['tasks'][0]['mission']
            with self.assertRaises(ValueError):DC.validate_plan(data,f)

    def test_blocked_probe_stops_all_case_execution(self):
        f=DC.freeze()
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);image=d/'runtime';sha=dummy_image(image);root=d/'campaign';inp=d/'private.json';CR.save(inp,fixture(f))
            commit=DC.prepare(root,inp,image,sha,'a'*64)
            with self.assertRaises(ValueError):DC.launch(root,commit,d/'out',image,False)
            with patch.object(CR,'probe',return_value=False) as probe,patch.object(CR.subprocess,'run') as run:
                rows=DC.launch(root,commit,d/'out',image,True)
                self.assertEqual(probe.call_count,1);self.assertFalse(run.called)
            self.assertEqual(rows[0]['disposition'],'isolation-or-custody-blocked')
            self.assertTrue(all(x['disposition']=='not-run-after-isolation-block' for x in rows[1:]))
            self.assertFalse((d/'out/cold-01').exists())

    def test_sealed_scoring_retains_all_blocked_slots(self):
        f=DC.freeze()
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);image=d/'runtime';sha=dummy_image(image);root=d/'campaign';inp=d/'private.json';CR.save(inp,fixture(f))
            ref=d/'references.json';CS.template(inp,ref);labels=CR.read(ref)
            for x in labels['claims']:
                x['truth']=True;x['justification']='disclosed test-only label; no independent score claimed'
            CR.save(ref,labels);rsha=CR.sha(ref.read_bytes())
            commit=DC.prepare(root,inp,image,sha,rsha)
            with patch.object(CR,'probe',return_value=False):
                DC.launch(root,commit,d/'output',image,True)
            audit=d/'audit.json';DC.verify(root,commit,d/'output',audit)
            asha=CR.sha(audit.read_bytes())
            score=CS.score(root,commit,audit,asha,ref,d/'score.json')
            self.assertEqual(len(score['rows']),21)
            self.assertTrue(all(x['assessment']=='not-verified' for x in score['rows']))
            self.assertFalse(score['autonomous_discovery_established'])
            # Changed reference data must be rejected, even if label
            # checklist remains syntactically valid.
            labels['claims'][0]['truth']=False;CR.save(ref,labels)
            with self.assertRaises(ValueError):CS.score(root,commit,audit,asha,ref,d/'other.json')

    def test_cold_and_nonclaim_accounting_replay(self):
        f=DC.freeze()
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);config=d/'config.json';CR.save(config,f['cold_config'])
            for i,term in enumerate(('1 == 1','False')):
                inp=d/('in'+str(i));CR.save(inp,literal(term));stage=d/('stage'+str(i));out=d/('out'+str(i))
                commit=CR.prepare(stage,inp,config);exposed_run(stage,out)
                audit=DC.replay_case(stage,commit,out,f['verifier'])
                self.assertEqual(audit['status'],('replayed_claim','no_certified_claim')[i])
                self.assertTrue(audit['empty_startup_verified'])
                self.assertFalse(audit['method_discovery_verified'])
                p=out/'result.json';r=CR.read(p);r['counts']['forged']=-1;r['paid']-=1;CR.save(p,r)
                with self.assertRaises(ValueError):DC.replay_case(stage,commit,out,f['verifier'])

    def test_frozen_curriculum_report_lineage_replay(self):
        f=DC.freeze()
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);inp=d/'input.json';config=d/'config.json';stage=d/'stage';out=d/'out'
            CR.save(inp,fixture(f)['curriculum']);CR.save(config,f['curriculum_config'])
            commit=CR.prepare(stage,inp,config,mode='curriculum')
            self.assertEqual(CR.check(stage,commit)['condition'],'empty-start-curriculum-with-paired-transfer')
            exposed_run(stage,out,True)
            audit=DC.replay_case(stage,commit,out,f['verifier'])
            self.assertEqual(audit['status'],'replayed_curriculum')
            self.assertTrue(audit['empty_startup_verified']);self.assertFalse(audit['method_discovery_verified'])
            self.assertEqual(collections.Counter(x['role'] for x in audit['reports']),dict(train=3,validate=4,transfer=6))
            self.assertEqual(audit['proofs_replayed'],11)
            p=out/'result.json';r=CR.read(p);r['completed']+=1;CR.save(p,r)
            with self.assertRaises(ValueError):DC.replay_case(stage,commit,out,f['verifier'])

if __name__=='__main__':unittest.main(verbosity=2)
