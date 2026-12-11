import itertools
import json

rows = json.load(open('raw.json'))
assert len(rows) == 84
atoms = list(itertools.product(range(2), range(2), [1,-1], ['eq','le','ge',2,3,5,7]))

def evaluate(atom, point):
    i,j,s,kind = atom
    a,b = point[0][i],s*point[1][j]
    if isinstance(kind,int):
        return a%kind == b%kind
    return {'eq':a==b, 'le':a<=b, 'ge':a>=b}[kind]

for name,source,bad,results in rows:
    retained = [a for a in atoms if all(evaluate(a,x) for x in source)]
    assert bool(set(map(str,source)) & set(map(str,bad))) == name.startswith('overlap')
    for mode,(result,times) in results.items():
        assert len(times)==3
        if 'witness' in result:
            point=bad[result['witness']]
            assert all(evaluate(a,point) for a in retained)
        else:
            used=result['proof']
            assert all(tuple(a) in retained for a in used)
            assert all(any(not evaluate(a,x) for a in used) for x in bad)
            if mode!='greedy':
                for size in range(len(used)):
                    assert all(any(all(evaluate(a,x) for a in candidate) for x in bad)
                               for candidate in itertools.combinations(retained,size))
    assert ('proof' in results['lazy'][0]) == (not name.startswith(('overlap','disjunction')))
print('Verified 252 certificates, including 120 minimum conjunctions.')

repairs=dict((n,r) for n,r,_ in json.load(open('repair.json')))
assert len(repairs)==24
for name,source,bad,results in rows:
    if name not in repairs:
        continue
    def signature(x):
        return sum(2**i for i,a in enumerate(atoms) if evaluate(a,x))
    positive=set(map(signature,source))
    negative=set(map(signature,bad))
    result=repairs[name]
    if 'collision' in result:
        assert result['collision'] in positive & negative
    else:
        assert all(all(x&m!=v for m,v in result['clauses']) for x in positive)
        assert all(any(x&m==v for m,v in result['clauses']) for x in negative)
print('Verified 24 Boolean repair certificates.')
