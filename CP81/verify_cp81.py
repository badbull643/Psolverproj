"""Audit CP81 proof wires against freshly constructed tasks and check study origins."""
from cp81_experiment import L, O, U, C, task, json, ROOT, Counter, digest, freeze, CAP
import cp81_feedback as F
import cp81_direction as D
import cp81_symbolic as S

counts=Counter()
if not __debug__:
    raise RuntimeError('replay requires assertions')


def read(name):
    return json.loads((ROOT/name).read_text())


def ledger(z,cap=CAP):
    assert all(type(x) is int and x>=0 for x in z['ledger'].values())
    assert sum(z['ledger'].values())==z['paid']<=cap
    counts['ledgers']+=1


def hashes(rec):
    for p,h in rec['hashes'].items():
        assert digest(p)==h,p


class Auditor:
    def __init__(self):
        self.m=U.Meter(100000000)
        self.a=O.Arena(self.m)
        self.lab=L.Lab(self.a,self.m)

    def proof(self,t,r,kind):
        a,m=self.a,self.m
        p=a.unpack(r['proof'])
        C.replay(a,m,t,p)
        counts[kind]+=1
        return p

    def answer(self,t,r,raw=False,cp80=False):
        if not r:
            return
        a,m=self.a,self.m
        assert t is a.unpack(r['task'])
        proof=self.proof(t,r,'numeric_proofs')
        if cp80:
            vals=L.IV.layout(a,m,t)[2]
            x=U.run_program(m,U.tupleize(r['program']),vals,{})
        else:
            p=a.unpack(r['program'])
            if r['job']:
                j=a.unpack(r['job'])
                coord=a.unpack(r['coordinate'])
                assert self.lab.instantiate(j,coord) is p
                counts['generated_programs']+=1
            problem=L.Problem(a,m,t)
            inputs=(problem.y,None,None,*problem.literals) if raw else self.lab.inputs(problem,problem.y)
            x=L.run(m,p,inputs)
        assert L.IV.prove(a,m,t,x) is proof

    def events(self,events,roots):
        a,m=self.a,self.m
        for e in events:
            if e['kind']=='probe':
                parent=a.unpack(e['parent'])
                assert parent in roots
                t=a.unpack(e['task'])
                assert t is not parent
                p=self.proof(t,e,'probe_proofs')
                _,pl,_=C.proof_parts(a,t,p)
                x=L.Q.literal(a,pl.args[0])
                assert L.Problem(a,m,parent).question(x)[0] is t
            else:
                assert e['kind']=='acquire'
                a.unpack(e['program'])


def main():
    f=read('cp81_freeze.json')
    assert f==json.loads(json.dumps(freeze()))
    d=read('cp81_results.json')
    for key,train,test in f['panels']:
        assert set(d[key])==set(f['modes'])
        for mode,z in d[key].items():
            h=Auditor()
            assert len(z['rows'])==len(train+test)
            assert h.m.paid+sum(r['paid'] for r in z['rows'])==z['paid']
            learned=set()
            jobs=set()
            testroots={task(h.a,t) for _,t in test}
            for i,(r,(domain,t)) in enumerate(zip(z['rows'],train+test)):
                assert (r['domain'],r['statement'],r['learn'])==(domain,t,i<len(train))
                ledger(r)
                root=task(h.a,t)
                if r['learn']:
                    assert root not in testroots
                else:
                    assert not r['events']
                h.answer(root,r['result'],mode=='raw')
                if domain=='nonintegral':
                    assert r['result'] is None
                if r['result']:
                    ans=r['result']
                    if ans['source']=='reuse':
                        assert h.a.unpack(ans['program']) in learned
                    if ans['job']:
                        assert h.a.unpack(ans['job']) in jobs
                h.events(r['events'],{root})
                for e in r['events']:
                    if e['kind']=='probe':
                        assert h.a.unpack(e['task']) not in testroots
                    else:
                        p=h.a.unpack(e['program'])
                        assert r['result']['program']==e['program']
                        learned.add(p)
                        jobs.update(h.lab.lift(p))
            assert len(learned)==z['programs']
    sym=read('cp81_symbolic_results.json')
    hashes(sym)
    assert sym['data']==json.loads(json.dumps(S.run()))
    for rows in sym['data'].values():
        h=Auditor()
        for r in rows:
            ledger(r)
            t=S.make(h.a,r['domain'],r['word'],r['salt'])
            ans=r['result']
            if ans:
                proof=h.proof(t,ans,'symbolic_proofs')
                p=h.a.unpack(ans['program'])
                assert S.derive(h.a,h.m,p,t.args[1])==(t,proof)
                if ans['job']:
                    assert h.lab.instantiate(h.a.unpack(ans['job']),h.a.unpack(ans['coordinate'])) is p
    for name,module in [('direction',D),('feedback',F)]:
        f=read('cp81_'+name+'_freeze.json')
        assert f==json.loads(json.dumps(module.freeze()))
        batches=read('cp81_'+name+'_results.json')
        assert len(batches)==len(f['batches'])
        for batch,arms in zip(f['batches'],batches):
            assert set(arms)==set(f['modes'])
            for mode,z in arms.items():
                ledger(z,len(batch)*CAP)
                h=Auditor()
                roots=[task(h.a,t) for _,t in batch]
                known=set(roots)
                assert len(known)==len(roots)
                bids={(bid,parent,path) for bid,parent,path,node in D.hypotheses(h.a,h.m,roots)}
                solved=set()
                for r in z['rows']:
                    if 'question' in r:
                        parent=roots[r['parent']]
                        path=tuple(r['path'])
                        assert (r['bid'],parent,path) in bids
                        t=D.ask(h.a,h.m,parent,path)
                        assert t is h.a.unpack(r['question']) and t not in roots
                        known.add(t)
                        counts['internal_studies']+=1
                    else:
                        t=roots[r['index']]
                        if r['result']:
                            assert t not in solved
                            solved.add(t)
                    h.answer(t,r['result'])
                h.events(z['events'],known)
                if mode=='feedback':
                    assert len(solved)==len(roots)
    comp=read('cp81_comparison_results.json')
    hashes(comp)
    assert len(comp['results'])==len(f['batches'])
    for batch,rows in zip(f['batches'],comp['results']):
        h=Auditor()
        assert len(batch)==len(rows)
        for (_,t),r in zip(batch,rows):
            ledger(r)
            assert r['statement']==t
            h.answer(task(h.a,t),r['result'],cp80=True)
    if (ROOT/'CP80_SHA256SUMS').exists():
        for line in (ROOT/'CP80_SHA256SUMS').read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            path=path.removeprefix('./')
            if path in ['README.md','START_HERE.md']:
                path='CP80_'+path
            assert digest(path)==sha,path
            counts['inherited']+=1
    print('PASS',dict(counts))


if __name__=='__main__':
    main()
