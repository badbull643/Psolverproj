import unittest
from engine import Arena, Workspace, program, search, audit
from bridge import attempt


class Tests(unittest.TestCase):
    def test_single_route(self):
        for j in (0,1):
            for t in (65535,255,1234,88,148,4386,4095,21845):
                w = Workspace(t,(j,))
                c = w.advance(j,720)
                self.assertEqual((w.answer,c),attempt(4,t,j,720))

    def test_resume(self):
        for j in (0,1):
            x,y = Workspace(1234,(j,)),Workspace(1234,(j,))
            x.advance(j,720)
            for n in [1,2,3,1,97,116,500]:
                y.advance(j,n)
            self.assertEqual(vars(x),vars(y))

    def test_switch(self):
        w = Workspace(1234,(0,1))
        w.advance(0,1)
        self.assertEqual(w.pending[1],1)
        w.advance(1,1)
        self.assertIsNone(w.pending)
        self.assertEqual(len(w.queues[1]),1)
        w.advance(1,113)
        w.advance(0,107)
        self.assertGreater(w.mixed,0)
        self.assertEqual(sum(w.work),222)

    def test_meter(self):
        a = Arena()
        for shared in (True,False):
            p = program(a,'distance','min')
            r = search(1234,720,shared,p)
            self.assertEqual(r,search(1234,720,shared,Arena().unpack(a.pack(p))))
            self.assertEqual(r[2],7*max(0,len(r[3])-2))
            self.assertEqual(r[1],sum(x[1]+x[2] for x in r[3]))
            self.assertLessEqual(r[1],720)
            with self.assertRaises(ValueError):
                search(1234,720,shared,p,[0]*8)
