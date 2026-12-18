"""Post-run regression example. Do not use this case for future blind claims."""
import unittest
from engine import Workspace, audit
from run_allocation import control, search


class Example(unittest.TestCase):
    def test_handoff(self):
        w = Workspace(61616,(0,1))
        self.assertEqual(w.advance(0,360),360)
        self.assertIsNone(w.answer)
        left,right = w.bank[20303],w.bank[4095]
        self.assertEqual((left[1],right[1]),(1,1))
        self.assertEqual(w.advance(1,360),188)
        self.assertEqual(w.answer,(left[0],right[0]))
        self.assertEqual(audit(w.answer,4),61616)
        for k in ('fifo','priority','split'):
            self.assertIsNone(control(61616,2880,k)[0])
        self.assertIsNone(search(61616,2880,False)[0])
