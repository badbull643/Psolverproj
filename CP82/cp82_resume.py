"""Start or resume an inquiry on integer data using a saved B state."""
import argparse
import json
from pathlib import Path
from cp82_experiment import U,O,attempt,forecast,solved
from psolve.b_relations import Relations,symbols


def resume(state,table):
    m=U.Meter(10000000)
    a=O.Arena(m)
    s=Relations.restore(a,m,state) if state else Relations(a,m,'full')
    if state:
        s.generation+=1
    result=attempt(s,table,True)
    out=dict(result=result,state=s.snapshot(),generation=s.generation,paid=m.paid)
    if 'program' in result:
        out['formula']=symbols(m,a.unpack(result['program']))
        out['predictions']=forecast(s,result,table)
        out['passed']=solved(out)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('table',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--state',type=Path,help='trusted prior result or cp82_theory_results.json')
    p.add_argument('--lineage',type=int,default=0)
    args=p.parse_args()
    state=None
    if args.state:
        z=json.loads(args.state.read_text())
        state=z[args.lineage]['logs'][-1]['state'] if isinstance(z,list) else z['state']
    obs=json.loads(args.table.read_text())
    rows=obs['train']+obs['test']
    if len(obs['train'])<2 or not obs['test'] or not all(
            len(r)==len(rows[0]) and len(r) in (2,3) and all(type(v) is int for v in r)
            for r in rows):
        p.error('supply at least two train rows and one test row of two or three integers')
    if len({tuple(r[:-1]) for r in rows})!=len(rows):
        p.error('duplicate input')
    z=resume(state,obs)
    with args.output.open('x') as f:
        json.dump(z,f)
    print(z['generation'],z.get('formula','bounded'),z.get('passed','unresolved'),z['paid'])


if __name__=='__main__':
    main()
