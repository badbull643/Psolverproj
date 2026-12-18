import unittest
from cp83_experiment import fresh,TRAIN,rows,exam,digest
from psolve.b_language import (U,Invalid,chain,transform,apply,execute,identity,
                                substitute,features)
from verify_cp83 import verify_model


class TestLanguage(unittest.TestCase):
    def test_pairs(self):
        s=fresh()
        a=s.a
        x,y=[a.call('lab/read',a.atom(i)) for i in range(2)]
        self.assertEqual(len(s.rules),6)
        for r in s.rules:
            e,d,guards=chain(r)[0].args
            self.assertEqual(a.value(guards),(identity(s.m,substitute(a,d,x,e),y),
                                              identity(s.m,substitute(a,e,x,d),y)))
            seeds,v=transform(s.m,r,(2,3,4,5))
            self.assertEqual(seeds,[2])
            self.assertEqual(len(v),3)
        with self.assertRaises(Invalid):
            transform(s.m,s.rules[-1],(0,1,2))

    def test_higher_order(self):
        s=fresh()
        a=s.a
        rule=next(r for r in s.rules if transform(s.m,r,(2,5))[1]==(3,))
        p=apply(a,rule,[1],a.call('lab/read',a.atom(0)))
        self.assertEqual(execute(a,s.m,p,5),[1,1,2,4,7])
        with self.assertRaises(ValueError):
            apply(a,rule,[],p.args[-1])

    def test_recursive(self):
        s=fresh()
        for _,_,f in TRAIN[:8]:
            s.solve(rows(f),learn=True)
        self.assertTrue(s.schemas())
        self.assertTrue(any(len(chain(r))>2 for r in s.rules))
        self.assertTrue(s.objective()[0].args[1].atom)
        wire=s.save()
        t=fresh(wire)
        self.assertEqual(t.save(),wire)
        self.assertEqual(t.a.pack(t.objective()[0]),s.a.pack(s.objective()[0]))
        self.assertIsNot(t.rules[0],s.rules[0])
        t.theorize()
        self.assertTrue(t.laws)
        for law in t.laws:
            p,q,g=law.args
            self.assertEqual(identity(t.m,p,q),t.a.value(g))

    def test_agenda(self):
        s=fresh()
        s.solve(rows(TRAIN[-1][2]),'directed',True)
        self.assertEqual(len(s.agenda),1)
        s.investigate()
        t=fresh(s.save())
        t.investigate()
        self.assertEqual(len(t.inquiries),2)
        self.assertIsNot(t.inquiries[0].args[1],t.inquiries[1].args[1])

    def test_proofs(self):
        s=fresh()
        f=lambda n:2**n
        p=s.solve(rows(f))
        proofs=[]
        v=execute(s.a,s.m,p,13,proofs)
        wire=s.a.pack(p)
        k=digest(['test',wire])
        item=dict(name='test',model=wire,values=list(map(str,v)),proofs=proofs,ok=True)
        self.assertEqual(verify_model(k,item,{'test':f}),24)  # 12 body evaluations and 12 updates
        item['values'][-1]='7'
        with self.assertRaises(ValueError):
            verify_model(k,item,{'test':f})
        item['values'][-1]=str(v[-1])
        proofs.pop()
        with self.assertRaises(StopIteration):
            verify_model(k,item,{'test':f})

    def test_no_feedback(self):
        s=fresh()
        wire=s.save()
        before=digest(wire)
        exam(wire,'full',{})
        self.assertEqual(before,digest(wire))
        self.assertEqual(wire,s.save())

    def test_budget(self):
        s=fresh()
        s.m.cap=s.m.paid+30
        with self.assertRaises(U.Exhausted):
            s.solve(rows(TRAIN[0][2]),learn=True)
        self.assertEqual(s.m.paid,s.m.cap)
        self.assertFalse(s.models)


if __name__=='__main__':
    unittest.main()
