from run import *
D=json.load(open('inputs.json'))
with open('raw.jsonl','w') as f:
    for j,(s,(n,G)) in enumerate(D.items()):
        if s=='large_identical':continue
        t=clock();r={'name':s,'fixed':fixed(G)};r['fixed_t']=clock()-t
        for flag in ([True] if n>6 else [bool(j%2),not bool(j%2)]):
            r['filter' if flag else 'plain']=solve(n,G,flag,4 if n>6 else None)
        print(json.dumps(r),file=f,flush=True)
