"""Revalidate persisted complete proof chain from original symbolic source."""
import json,sys,time
from pathlib import Path
from psolve import reasoning as R
from v161_end_to_end_challenge import independently_check
ROOT=Path('runs/end_to_end_challenge')
def run(label):
    start=time.monotonic();z=json.loads((ROOT/(label+'_result.json')).read_text());d=json.loads((ROOT/(label+'_dag.json')).read_text())
    rep=json.loads((ROOT/(label+'_representation_certificate.json')).read_text())
    extended=ROOT/(label+'_extended_incumbent.json')
    w=json.loads(extended.read_text()) if extended.exists() else z
    t=R.decode(z['source']['term']);p=z['source']['parameters']
    check,_=independently_check(t,p,z['route'],rep,d['root'],d['nodes'],R.decode(w['witness']),w['result'])
    assert check['exact']==w['verified']['exact']
    print(label,check,'seconds',round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':
    for label in sys.argv[1:] or ['grid6','interval29','cap3','grid7']:run(label)
