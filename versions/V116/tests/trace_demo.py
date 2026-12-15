"""Read a saved solver report and independently replay the symbolic derivations."""
import json, sys
from psolve.reasoning import Derivation
if __name__ == '__main__':
    report=json.load(open(sys.argv[1]))
    proofs=report['stages']['direct']['symbolic_derivations']
    assert proofs and all(Derivation.from_data(p).verify() for p in proofs)
    print(f'{len(proofs)} conditional symbolic derivations replayed; answer {report["answer"]}')
