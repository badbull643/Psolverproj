"""Produce an obstruction for entire fragments, without inspecting the winner."""
from itertools import product
from verdicts import small,allsets,missing
from lab import Arena
from grow import load_c1
from concept import evaluate
from learn_concept import save,insist

def subprofiles(f):
    # Every pair generates a closed substructure here. Include ordered copies.
    if any(f[i][j] not in (i,j) for i,j in product(range(len(f)),repeat=2)):
        return None
    return tuple(sorted({tuple((i,j).index(f[x][y]) for x,y in product((i,j),repeat=2))
                         for i,j in product(range(len(f)),repeat=2) if i!=j}))

def flat(f):
    # A single flat equation has at most 4 variables, even with more names.
    signature=(1<<20)-1
    masks=[signature for _ in range(20)]
    for vs in product(range(len(f)),repeat=4):
        values=vs+tuple(f[x][y] for x,y in product(vs,repeat=2))
        for i,v in enumerate(values):
            masks[i]&=sum(1<<k for k,w in enumerate(values) if v==w)
    return masks

def diagnose():
    a=Arena()
    c1=load_c1(a)
    buckets={}
    for f in small():
        group=subprofiles(f)
        if group is None:continue
        failures=[(s,missing((f,s))) for _,s in allsets(f)
                  if evaluate(c1,(f,s)) and missing((f,s)) is not None]
        buckets.setdefault(group,{True:[],False:[]})[not failures].append((f,failures))
    pairs=[]
    for profile,group in buckets.items():
        if group[True] and group[False]:
            pos=group[True][0][0]
            neg,bad=group[False][0]
            insist(flat(pos)==flat(neg))
            pairs.append(dict(good=pos,bad=neg,profiles=profile,missing=bad[0],
                              safe_count=len(group[True]),unsafe_count=len(group[False])))
    insist(pairs)
    print(pairs)
    save('blindspots.json',pairs)

if __name__=='__main__':
    diagnose()
