import unittest,time,itertools,tempfile,copy
from pathlib import Path
from psolve import statement as Q, autonomous as N,program_search as S,projection as P,terms as T,reasoning as R,run
class V177(unittest.TestCase):
 def desc(self,text):return P.descriptor(Q.parse(text),{})
 def proof(self,text,want):
  z,a=N.search(self.desc(text),time.monotonic()+8);self.assertIsNotNone(z,a);self.assertEqual(N.verify(z,time.monotonic()+8),want);return z
 def test_reader(self):
  self.proof('How many integers x from 1 to 30 satisfy x squared has remainder 1 modulo 5?',12)
  with self.assertRaises(Q.StatementError):Q.parse('How many x in integers from 0 to 3 such that y = 2?')
  with self.assertRaises(Q.StatementError):Q.parse('Find a good number.')
  with self.assertRaises(Q.StatementError):Q.parse('Calculate __import__(1)')
 def test_synthesized_sequences(self):
  for n in range(3,8):
   for gap in (1,2):
    text=f'Count q in sequences of length {n} over integers from 0 to 1 such that for every i in integers from 0 to {n-gap-1}: q[i] + q[i+{gap}] <= 1.'
    d=self.desc(text);want=sum(all(a[i]+a[i+gap]<=1 for i in range(n-gap)) for a in itertools.product((0,1),repeat=n));z=S.compose(d);self.assertEqual(S.verify(z),want)
    bad=copy.deepcopy(z);bad['program']['order'][0]=999
    with self.assertRaises(ValueError):S.verify(bad)
 def test_synthesized_subset(self):
  for n in range(4,9):
   d=self.desc(f'Find the maximum of card(s) over s in subsets of integers from 0 to {n-1} such that for every x in s: for every y in s: x = y or abs(x-y) != 2.')
   want=max(sum(a) for a in itertools.product((0,1),repeat=n) if all(not(a[i] and a[i+2]) for i in range(n-2)));self.assertEqual(S.verify(S.compose(d)),want)
 def test_nested(self):self.proof('Find the minimum of m over m in integers from 1 to 8 such that there exists q in functions from integers from 1 to 7 into integers from 1 to m: for every v in integers from 1 to m: count of i in integers from 1 to 7 satisfying (q[i] = v) <= 3.',3)
 def test_modular(self):
  d=self.desc('Count q in tuples of (integers from 1 to 150, integers from -5 to 300) such that (q[0]+q[1]) mod 7 = 0 and q[0]*q[1] mod 5 = 0.')
  self.assertEqual(N.verify(N.modular(d,time.monotonic()+5)),sum((x+y)%7==0 and x*y%5==0 for x in range(1,151) for y in range(-5,301)))
 def test_certificate_mutation(self):
  z=self.proof('Count integers x from 1 to 500000 satisfy x mod 7 = 2.',71429)
  bad=copy.deepcopy(z);bad['value']+=1
  with self.assertRaises(ValueError):N.verify(bad)
 def test_cli(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'statement.txt';p.write_text('Count integers x from 1 to 1000001 satisfy x mod 3 = 1.')
   r,_=run.solve(str(p),4,None,0,'search');self.assertEqual(r['answer'],333334);self.assertEqual(r['interpretation'],'parsed')
   p.write_text('Unrecognised prose');r,_=run.solve(str(p),4,None,0,'search');self.assertEqual(r['interpretation'],'rejected')
if __name__=='__main__':unittest.main()
