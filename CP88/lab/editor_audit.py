"""Replay training trace and all commitments on persistent grammar requests."""
from editor_test import *
def audit():
    a=Arena()
    c=load_c1(a)
    t=list(small())
    w=World(a,t)
    bad=requests(c,t)[0]
    logs=read('editor_fit.json')
    qs=[a.unpack(q) for q in logs['requests']]
    for arm in ['primitive','direct','composed','learning']:
        replay(a,w,qs,logs[arm]['rows'],bad)
    cur=start(a,c)
    orig=cur
    for stage in logs['online']:
        insist(a.unpack(stage['grammar']) is cur)
        q,n,e=w.ask(cur,bad)
        insist(n==stage['mixed'] and e==stage['minimum_errors'])
        attempts=stage['attempts']
        for j,(req,r) in enumerate(attempts):
            v=a.unpack(req)
            insist(v is q[j])
            replay(a,w,[v],[r],bad)
            if r['solved']:
                insist(j==len(attempts)-1)
                nxt=a.unpack(r['grammar'])
                insist(set(w.laws(cur))<=set(w.laws(nxt)))
                cur=nxt
    insist(cur is a.unpack(read('edited_generator.json')))
    insist(orig is start(a,c))
    print('Replayed all four training arms and persistent changes. Same final B grammar as prior checkpoint.')
if __name__=='__main__':audit()
