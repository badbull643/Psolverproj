"""Compare unchanged exposed encodings; execute in either V115 or V116 directory.
Not a benchmark of generality; fixed 3,4 parameter cap; 2s per evaluation.
"""
import json
import pathlib
import sys
from psolve.spec import Spec
from psolve.evaluate import answer, shutdown


def main():
    results=[]
    for p in sorted(pathlib.Path('encodings_T').glob('*.py')):
        spec=Spec(str(p.resolve()))
        if spec.outside:
            results.append(dict(id=p.stem, status='outside')); continue
        for cap in (3,4):
            Q={k:min(v,cap) if type(v) is int and v>0 else v for k,v in spec.params.items()}
            if spec.kind=='value': Q=spec.params
            r=answer(spec,Q,2)
            results.append(dict(id=p.stem, cap=cap, parameters=Q, status=r['status'],
                                value=str(r.get('value')), error=r.get('error'), seconds=r.get('seconds')))
            if spec.kind=='value': break
        shutdown()
    print(json.dumps(results,indent=2,default=str))

if __name__=='__main__': main()
