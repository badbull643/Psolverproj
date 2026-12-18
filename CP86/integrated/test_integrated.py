import json
import unittest
from campaign import Campaign, ARMS
from engine import Arena, goal, run, acquire, bind, template, Search
from panel import scalar, status


class Integrated(unittest.TestCase):
    def test_collision(self):
        c=Campaign()
        s=c.solve(goal(c.a,[(0,),(0,)],[1,2]))
        self.assertIsNone(s.answer)
        self.assertEqual(s.first_witness.op,'collision')
        with self.assertRaises(ValueError):
            goal(c.a,[(True,)],[1])

    def test_budget(self):
        c=Campaign()
        t=goal(c.a,[(2,3),(5,4),(7,6)],[5,9,13])
        for mode in ARMS:
            s=c.solve(t,100,mode)
            self.assertEqual([scalar(s.answer,x) for x in s.xs],list(s.ys))
            self.assertLessEqual(s.spent,100)
            self.assertIsNone(c.solve(t,1,mode).answer)

    def test_ports(self):
        a=Arena()
        x,y=(a.call('arg',a.atom(i)) for i in (0,1))
        p=a.call('mul',a.call('add',x,y),x)
        q,k=template(a,p)
        self.assertEqual(k,2)
        self.assertEqual(run(bind(a,q,(y,x)),(3,2)),10)
        self.assertEqual(scalar(bind(a,q,(y,x)),(3,2)),10)
        self.assertEqual(acquire(a,[(a.atom(1),p)]).args[0].args[1].atom,2)
        with self.assertRaises(ValueError):
            run(a.call('unknown'),())

    def test_state_and_meta(self):
        c=Campaign()
        xs=[(x,y) for x in range(-2,3) for y in range(-1,3)]
        fs=[lambda x,y:x*y+x,lambda x,y:x*x+y,lambda x,y:y*y-x]
        c.train([goal(c.a,xs,[f(*x) for x in xs]) for f in fs])
        self.assertTrue(c.library.args)
        self.assertEqual(c.reflection.op,'reflection')
        self.assertEqual(c.reflection.args[1].op,'receipt')
        wire=json.loads(json.dumps(c.save()))
        d=Campaign.load(wire)
        self.assertEqual(json.loads(json.dumps(d.save())),wire)
        self.assertEqual(run(d.method,(2,1,0,-1,-2)),run(c.method,(2,1,0,-1,-2)))
        with self.assertRaises(ValueError):
            d.a.call('test',c.method)

    def test_information(self):
        c=Campaign()
        xs=[(0,0),(0,1),(1,0),(1,1)]
        t=goal(c.a,xs,[0,1,1,0])
        negative=c.solve(t)
        self.assertIsNotNone(negative.answer)
        self.assertEqual(negative.count['requested'],0)
        t=goal(c.a,xs,[1,0,0,1])
        s=c.solve(t)
        self.assertGreater(s.count['requested'],0)
        self.assertEqual(c.solve(t,arm='plain').count['requested'],0)

    def test_false_fit(self):
        a=Arena()
        row=('sequence','toy',[(3,1,1,1)],[1],[1,1,1,1,2]+[1]*36)
        self.assertEqual(status(a.atom(1),row),'wrong')
