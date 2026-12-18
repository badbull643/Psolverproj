"""Exercise both sides of the routing decision and the live replay protocol."""
import json
import unittest

from CP98.run import Workspace, corpus
from CP99.router import Match, Policy, fork, BATCH


class Routing(unittest.TestCase):
    def test_match(self):
        policy = object()
        for incumbent,challenger in ((None,policy),(policy,None)):
            m = Match(incumbent,challenger)
            m.observe((1,8),(1,8))
            self.assertIs(m.winner(),incumbent)
            m.observe((1,8),(1,4))
            self.assertIs(m.winner(),challenger)
            m.observe((1,100),(0,1))
            self.assertIs(m.winner(),incumbent)
            m.observe((0,1),(1,100))
            self.assertIs(m.winner(),challenger)

    def test_frozen_state(self):
        w = Workspace(learning='adaptive')
        bank = w.learning.local.begin('a')
        x = w.a.atom(17)
        bank.stats[2]['trials'] = 7
        bank.labels[x] = 2
        bank.folds[2]['example'] = 3
        policy = Policy('a',bank)
        bank.labels.clear()
        bank.stats[2]['trials'] += 1
        bank.folds[2].clear()
        self.assertEqual(policy.bank.labels[x],2)
        self.assertEqual(policy.bank.stats[2]['trials'],7)
        self.assertEqual(policy.bank.folds[2]['example'],3)

    def test_shadow_isolation(self):
        w = Workspace()
        for block in list(corpus('original'))[:2]:
            for job,_ in block:
                w.enqueue(job)
        before = w.save()
        twin = fork(w)
        while twin.queue:
            twin.step()
        self.assertEqual(w.save(),before)
        self.assertFalse(w.session.index)
        self.assertFalse(w.votes)
        self.assertFalse(w.proofs)
        self.assertFalse(w.successes)
        while w.queue:
            w.step()
        self.assertEqual(twin.save(),w.save())

    def test_inflight_replay(self):
        w = Workspace(learning='adaptive',horizon=150)
        for block in corpus('original'):
            for job,_ in block:
                if job['kind']=='fit':
                    w.enqueue(job)
            if len(w.queue)>=20:
                break
        while w.queue and not w.learning.matches:
            w.step()
        self.assertTrue(w.learning.matches)
        self.assertLess(w.learning.matches['fit'].n,BATCH)
        saved = json.loads(json.dumps(w.save()))
        resumed = Workspace.restore(saved)
        while w.queue:
            self.assertEqual(w.step(),resumed.step())
        self.assertEqual(w.save(),resumed.save())
        trace = w.learning.log
        self.assertTrue(any('next' in r for r in trace))
        for r in trace:
            if 'next' in r:
                self.assertEqual(r['n'],BATCH)
        # A modified decision must fail reconstruction even if jobs are intact.
        w.learning.log[-1]['selected'] = 'fabricated'
        with self.assertRaisesRegex(ValueError,'checkpoint replay mismatch'):
            Workspace.restore(w.save())
