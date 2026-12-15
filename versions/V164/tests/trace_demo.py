"""Replay saved scheduler symbolic and arithmetic certificates."""
import json, sys
from psolve.reasoning import Derivation
from psolve.obligations import BoundCertificate

if __name__ == '__main__':
    report=json.load(open(sys.argv[1]))
    direct=report['stages']['direct']
    old=direct.get('symbolic_derivations',[])
    bounds=[r['certificate'] for r in direct.get('symbolic_obligations',[]) if r['certificate']]
    assert old or bounds
    assert all(Derivation.from_data(p).verify() for p in old)
    assert all(BoundCertificate.from_data(c).verify() for c in bounds)
    print(f'{len(old)} conditional instances and {len(bounds)} bound certificates replayed; answer {report["answer"]}')
