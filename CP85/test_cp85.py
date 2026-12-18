import json
import unittest
from cp85_experiment import prefix
from cp85_worlds import HISTORY,TRANSFER
from psolve.b_rebuild import (Research,trial,run,sources,wire,restore,unify,
                               fill,proposals,N,ONE,J,A,ZERO)
from psolve.b_revision import schedules
from verify_cp85 import forecast


class Rebuild(unittest.TestCase):
    def test_no_specialists(self):
        import subprocess,sys
        subprocess.run([sys.executable,'-c',
            "import sys,cp85_long,cp85_fresh; assert not any(k in sys.modules for k in "
            "['psolve.b_language','psolve.b_campaign','psolve.b_streams'])"],check=True)

    def test_read_boundary(self):
        p=('read',-1,N)
        model=((2,3,4),p)
        self.assertEqual(run(model,[],8),(2,3,4,0,0,0,0,0))
        self.assertEqual(run(model,[],8),forecast(model,[],8))

    def test_recover_memory(self):
        data=prefix(HISTORY[27])
        model,c,_=trial(data,[],Research().plan,1000)
        self.assertEqual(forecast(model,[],41),prefix(HISTORY[27],41))
        self.assertIsNone(trial(data,[],Research().plan,c-1)[0])

    def test_source_removal(self):
        t=HISTORY[28]
        x,_,_=trial(prefix(t),[],('chain',('generate','predicate')),65000)
        self.assertEqual(forecast(x,[],41),prefix(t,41))
        plan=('chain',('generate','join'))
        goal=TRANSFER[12]
        self.assertIsNone(trial(prefix(goal),[],plan,10000)[0])
        y,_,_=trial(prefix(goal),[x],plan,10000)
        self.assertIn(0,sources(y[1]))
        self.assertEqual(forecast(y,[forecast(x,[],81)],81),prefix(goal,81))

    def test_abstract(self):
        p=('+',ONE,ONE)
        q=('+',N,N)
        shape,holes=unify(p,q)
        self.assertEqual(len(holes),1)
        self.assertEqual(fill(shape,[J]),('+',J,J))
        self.assertEqual(fill(shape,[holes[0][1]]),q)

    def test_resume(self):
        s=Research()
        s.add([prefix(HISTORY[i]) for i in (1,2,3,27)])
        s.step()
        t=Research.load(json.loads(json.dumps(s.save())))
        for obj in (s,t):
            while obj.step(): pass
        self.assertEqual(t.save(),s.save())
        self.assertTrue(s.changes)
        for p in schedules(s,3000):
            self.assertEqual(p,restore(wire(p)))

    def test_plateau(self):
        s=Research()
        s.add([prefix(HISTORY[1])])
        while s.step(): pass
        self.assertFalse(s.step())
        self.assertEqual(len(s.bank),1)
        with self.assertRaises(ValueError): s.add([[True]*10])

    def test_slice(self):
        orig=('generate','grow')
        sl=('slice',orig,3,9)
        from itertools import islice
        self.assertEqual(list(proposals(sl,0)),list(islice(proposals(orig,0),3,9)))

    def test_generator_lifting(self):
        from psolve.b_lift import lift
        s=Research()
        s.add([prefix(HISTORY[9])])
        while s.step(): pass
        target=prefix(TRANSFER[5])
        s.add([target])
        trace=lift(s)
        self.assertTrue(trace[0][3])
        self.assertEqual(run(s.bank[-1],s.bank,41),prefix(TRANSFER[5],41))

    def test_integer_vm(self):
        p=('loop',ZERO,('+',A,('*',J,J)))
        m=((0,1,5),p)
        self.assertEqual(run(m,[],20),forecast(m,[],20))


if __name__=='__main__': unittest.main()
