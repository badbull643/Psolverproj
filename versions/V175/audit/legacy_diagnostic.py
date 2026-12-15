"""Exposed, post-run only: exercise the fixed legacy route without the native controller."""
import json
from pathlib import Path
from psolve.run import _legacy_solve
def main():
    p=Path(__file__).resolve().parents[1];d=p/'diagnostics'
    r,text=_legacy_solve(str(p/'cases/exposed/C4.py'),6,str(d/'legacy_C4_library.json'),17501)
    (d/'legacy_C4.json').write_text(json.dumps(r,indent=1,default=str)+'\n')
    (d/'legacy_C4.txt').write_text(text+'\n')
    print(r.get('answer'),r.get('strength'),flush=True)
if __name__=='__main__':main()
