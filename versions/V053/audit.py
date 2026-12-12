"""Extra controls and independent certificates, deterministic."""
from study import *
from itertools import product
def load(p):return json.load(open(p+'.json'))
def scalar(T,V):
    saved={}
    def visit(t,x,y):
        if t<3:return bool(V[t][x]&(1<<y))
        key=(t,x,y)
        if key not in saved:
            op,*args=nodes[t]
            if op=='~':v=visit(args[0],y,x)
            elif op=='&':v=all(visit(a,x,y) for a in args)
            else:v=any(visit(args[0],x,z) and visit(args[1],z,y) for z in range(16))
            saved[key]=v
        return saved[key]
    return [visit(T,x,x) for x in range(16)]
byname={name(t):t for t in order}
base='~R ~S (R*R) (R*S) (S*R) (S*S) (~R*R) (~S*S) (R*~S) (~R*S)'.split()
paths=['('+a+'*('+b+'*'+c+'))' for a,b,c in product('RS',repeat=3)]
schemes=[[byname[t] for t in base+tail] for tail in [paths[:6],paths[1:7]]]
R=load('test');M=load('orders')
audit=[];start=now();count=0
for (f,i,V,spec),x in zip(inputs(True),R,strict=True):
    assert list(map(list,V))==x['V'] and x['i']==i and x['family']==f
    tests=set([1,2]+M[x['kind']]['seq'][:64]+[t for t,v in x['certificate']])
    answers={t:scalar(t,V) for t in tests}
    tied=[(a,b) for a,b in pairs if all(answers[t][a]==answers[t][b] for t in (1,2))]
    assert len(tied)==x['ties']
    for t,v in x['certificate']:
        assert all(pairs[j] in tied and answers[t][pairs[j][0]]!=answers[t][pairs[j][1]] for j in ones(v))
        count+=v.bit_count()
    for b,k in zip(budgets,x['scores']['type']):
        assert sum(any(answers[t][p]!=answers[t][q] for t in M[x['kind']]['seq'][:b]) for p,q in tied)==k
    if f=='hom' and i==3:
        assert V[1]==tuple(((1<<((j&5)*2+(j&10)//2))) for j in range(16))
        assert V[2]==tuple(1<<((j&3)*4+(j>>2)) for j in range(16))
        assert scalar(byname['(R*S)'],V)==[j in [0,6,9,15] for j in range(16)]
    audit.append([score(V,s)[-1] for s in schemes])
print('certified',count,'pairs')
for f in families:
    ix=[i for i,r in enumerate(R) if r['family']==f]
    seen=set();D=[]
    for i in ix:
        key=str(R[i]['V'])
        if key not in seen:D.append(R[i]);seen.add(key)
    print(f,'path scores',[sum(audit[i][j] for i in ix) for j in range(2)],
          'distinct',len(D),[sum(x['scores'][k][1] for x in D) for k in ['type','pooled']],sum(x['possible'] for x in D))
print('transfer')
for k in R[0]['scores']:
    print(k,[sum(r['scores'][k][i] for r in R[72:]) for i in range(3)])
print('transfer raw, attainable, colour',[sum(r[k] for r in R[72:]) for k in ['ties','possible','colour']])
for x in load('compact').values():
    a,b,c=(row[0] for row in x['summary'])
    print('compact fraction', (a-b)/a,(a-c)/a,'bounds',max(len(e) for e,_,_ in x['equations']),max(k for _,k,_ in x['equations']),max(k for _,_,k in x['equations']))
write('paths.json',audit)
