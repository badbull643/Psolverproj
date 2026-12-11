"""Replay the saved synthetic certificates; brute check every cheaper hitting set.
Independent of the optimisation routine. Shares Boolean polynomial primitives.
"""
from test_refine import triangular
from conservation_base import *
from itertools import combinations
import json

def replay_cost(out,p):
    assert out['cost']==out['mask'].bit_count()
    assert all(out['mask']&c for c in out['cuts'])
    count=0
    for k in range(out['cost']):
        for comb in combinations(range(p),k):
            mask=sum(1<<i for i in comb)
            assert any(not mask&cut for cut in out['cuts']);count+=1
    return count

def conservation_replay(row):
    n,d,terms=row['n'],row['degree'],row['terms'];rules=triangular(n,terms)
    base=features(n,1);pool=tuple(m for m in features(n,d) if m.bit_count()>=2);ms=base+pool;b=len(base)
    out=row['certificate'];cuts=[]
    for record in out['trace']:
        chosen=(1<<b)-1 | (record['mask']<<b)
        if record['ok']:
            poly=frozenset(record['polynomial'])
            assert all(m in {ms[i] for i in bits(chosen)} for m in poly)
            assert verify_separator(rules,0,1,poly)
        else:
            res=lift(ms,0)^lift(ms,1)
            for j,x,y in record['transitions']:
                assert rules[j].enabled(x) and rules[j].apply(x)==y
                res^=lift(ms,x)^lift(ms,y)
            assert not res&chosen and record['cut']==res>>b
            cuts.append(record['cut'])
    assert cuts==out['cuts'] and out['trace'][-1]['mask']==out['mask'] and out['trace'][-1]['ok']
    return replay_cost(out,len(pool))

def direction_replay(row):
    n,terms=row['n'],row['terms'];rules=triangular(n,terms,True)
    pool=tuple(m for m in features(n,max(m.bit_count() for m in terms)) if m!=1);ms=(1,)+pool
    out=row['certificate'];cuts=[]
    for record in out['trace']:
        chosen=1|(record['mask']<<1)
        if record['ok']:
            # Reconstruct ANF using inclusion/exclusion on each signature cube.
            pred=ZERO
            for sig in record['reachable_signatures']:
                assert sig&~chosen==0
                positives=[ms[i] for i in bits(chosen) if sig&(1<<i)]
                negatives=[ms[i] for i in bits(chosen) if not sig&(1<<i)]
                for j in range(1<<len(negatives)):
                    m=0
                    for z in positives:m|=z
                    for k in bits(j):m|=negatives[k]
                    pred^=frozenset({m})
            # In this family the unique separating inductive set is the phase-1 fibre.
            assert pred==frozenset([1]+terms)
            assert ev(pred,1) and not ev(pred,0)
            for rule in rules:
                image=ZERO
                for m in pred:
                    term=ONE
                    for i in bits(m):term=mul(term,rule.outputs[i])
                    image^=term
                assert not mul(rule.guard,mul(pred,ONE^image))
        else:
            prev=1;diff=0
            for j,x,y in record['path']:
                assert rules[j].enabled(x) and rules[j].apply(x)==y
                diff|=lift(ms,prev)^lift(ms,x);prev=y
            diff|=lift(ms,prev)^lift(ms,0)
            assert not diff&chosen and record['cut']==diff>>1
            cuts.append(record['cut'])
    assert cuts==out['cuts'] and out['trace'][-1]['mask']==out['mask'] and out['trace'][-1]['ok']
    return replay_cost(out,len(pool))

if __name__=='__main__':
    c=json.load(open('results.json'))['sparse'];d=json.load(open('symbolic_results.json'))['large']
    counts=[conservation_replay(r) for r in c]+[direction_replay(r) for r in d]
    print('PASS',len(counts),'saved certificate replays;',sum(counts),'strictly cheaper feature subsets independently excluded by cuts')
