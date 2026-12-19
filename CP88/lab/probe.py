from primitive import run,convert,verify,require,Arena,licensed,execute
from pathlib import Path
from copy import deepcopy
import json

def problem(r='D',op='*',reverse=False):
    sides=[[r,'?x','?y'],['exists',['=','?y',[op,'?x','#']]]]
    return dict(facts=[[r,'a','b'],[r,'b','c']],goal=[r,'a','c'],
        laws=[['iff',*(sides[::-1] if reverse else sides)]],
        eq=[[[op,[op,'?x','?y'],'?z'],[op,'?x',[op,'?y','?z']]]])

def main():
    rows=[]
    def test(label,p,expected=True,**kw):
        c,n=run(p,**kw)
        rows.append([label,p,kw,c,n])
        require((c is not None)==expected)
        print(label,n,'proved' if c else 'no proof')
        return c
    p=problem()
    c=test('divisibility',p)
    print(c)
    a=Arena()
    b=a.datum(c['routes'][0]['code'])
    seed=a.value(b)
    for d in ['extract','copy','replace']:
        test('without '+d,p,False,disable=d)
    for key in ('laws','eq'):
        q=problem()
        q[key]=[]
        test('without '+key,q,False)
    q=problem()
    q['goal']=['D','c','a']
    test('false goal',q,False)
    q=problem()
    q['laws'][0][0]='implies'
    test('one way',q,False)
    q=problem()
    q['laws'].insert(0,problem('K','+')['laws'][0])
    test('irrelevant equivalence',q)
    q=problem('R','join',True)
    test('reversed iff',q)
    test('reversed replay',q,False,seed=seed)
    for i in range(6):
        q=problem('rel'+str(i),'op'+str(i))
        q['facts'][0][1]=q['goal'][1]=['g'+str(i),'u']
        test('renamed nested',q)
        test('renamed replay',q,seed=seed)
    q=problem()
    q['facts'].append(['D','c','d'])
    q['goal']=['D','a','d']
    test('three links',q)
    for k in range(4):
        bad=deepcopy(c)
        r=bad['routes'][0]
        if k==0: r['code'][1][1]=[0]
        if k==1: r['out'][1][1]='a'
        if k==2: bad['proof']['witness']['?answer']=['*','@0','@0']
        if k==3: bad['proof']['steps'][0][3][2]='@0'
        try:
            verify(p,bad)
        except ValueError:
            continue
        raise AssertionError(k)
    for label,law,s,expected in [
        ('unary',['iff',['P','?x'],['Q',['g','?x'],'?x']],['P','h'],['Q',['g','h'],'h']),
        ('ternary',['iff',['R','?x','?y','?z'],['S','?z','?x','?y']],['R','u','v','w'],['S','w','u','v']),
        ('backwards',['iff',['P','?x'],['Q',['g','?x'],'?x']],['Q',['g','h'],'h'],['P','h']),
        ('repeated clash',['iff',['P','?x','?x'],['Q','?x']],['P','a','b'],None),
        ('no license',['pair',['P','?x'],['Q','?x']],['P','a'],None)]:
        r,n=convert([law],s)
        require((r and r['out'])==expected)
        rows.append([label,law,s,r,n])
        print(label,n,r)
    path=Path(__file__).with_name('primitive.jsonl')
    data=''.join(json.dumps(row,sort_keys=True)+'\n' for row in rows)
    if path.exists():
        require(path.read_text()==data)
    else:
        path.write_text(data)
if __name__=='__main__':
    main()
