import unittest
from core import *
class Tests(unittest.TestCase):
    def test_apply(self):
        self.assertEqual(bind((0,1),(0,1),0),((0,1),0))
    def test_semantics(self):
        for p in [0,1,(0,1),((0,1),(1,1))]:
            self.assertEqual(audit(p,2),value(p,columns(2),15))
    def test_bounds(self):
        for cap in range(8):
            t,w=search(2,3,(0,1),[],cap,1)
            self.assertLessEqual(w,cap)
            if t is not None: self.assertEqual(audit(t,2),3)
    def test_bad(self):
        for t in [-1,2,True,(1,)]:
            with self.assertRaises(ValueError): audit(t,2)
