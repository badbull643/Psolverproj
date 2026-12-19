"""Explore all subsets of six evidence items for two proofs of integer <=."""
from transfer import *
from cp86_support import supports
from pathlib import Path
import json

def main():
    a=Arena()
    first=json.loads(Path(__file__).with_name('transfer.jsonl').read_text().splitlines()[0])
    recipe=a.unpack(first['recipe'])
    p=task('le','plus')
    program=apply_transform(a,recipe,p)
    # Train a second path on inclusion. Only pass its script, not target equations.
    source=task('subset','intersection')
    script,_=find_plain(plain_case(source,'intersection'))
    features=['increment definition','addition associative','nonnegative closure',
              'minimum definition','minimum associative','irrelevant']
    table=[]
    for mask in range(1<<len(features)):
        avail={s for k,s in enumerate(features) if mask>>k&1}
        add=meet=None
        if features[0] in avail:
            q=deepcopy(p)
            if features[1] not in avail:
                q['eq']=[]
                # An absent rule means the script is not executable.
            if len(q['eq'])>0:
                cs=[['nonnegative','plus']] if features[2] in avail else []
                add=test_program(q,program,(0,1),'nonnegative',cs)
        if features[3] in avail:
            q=deepcopy(p)
            q['eq']=[associative('minimum')] if features[4] in avail else []
            meet=plain_replay(plain_case(q,'minimum'),script)
        table.append(dict(available=sorted(avail),increment=bool(add and add['proved']),
                          minimum=bool(meet)))
        if mask==63:
            proofs=[add,meet]
    def profile(routes):
        wins=[row['available'] for row in table if any(row[r] for r in routes)]
        mins,cuts=supports(wins)
        return dict(minimal=sorted(sorted(s) for s in mins),blockers=sorted(sorted(s) for s in cuts))
    one=profile(['increment'])
    both=profile(['increment','minimum'])
    require(len(one['minimal'])==1 and len(one['blockers'])==3)
    require(len(both['minimal'])==2 and len(both['blockers'])==6)
    require(all(len(c)==2 for c in both['blockers']))
    print(one,both)
    out=Path(__file__).with_name('routes.json')
    data=json.dumps(dict(only_increment=one,either=both,table=table,proofs=proofs),sort_keys=True,indent=2)+'\n'
    if out.exists():
        require(out.read_text()==data)
    else:
        out.write_text(data)
if __name__=='__main__':
    main()
