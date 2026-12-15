"""Supplementary diagnostic only, not used in policy fit or selection."""
import hashlib,json
from pathlib import Path
from psolve import decision as E,agenda as A
from decision_experiment import load,make,pair_metrics,ROOT
FIXTURE=Path('tests/fixtures/v136_later_decisions.json')
def main():
    f,g,p,_=load();q=E.Quota(**f['quota']);lim=A.Limits(**f['limits'])
    x=json.loads(FIXTURE.read_text());h=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    assert h==(ROOT/'later_freeze.txt').read_text().split()[0]
    rows=[]
    for threshold in x['thresholds']:
        for n in x['families']:
            t=make(n,x['partition']);d=E.probe_descriptor(t,g,p,lim)
            r=E.pair(d,q,threshold);E.verify_pair(d,q,r,min_pop=threshold)
            rows.append(dict(task=t.to_data(),threshold=threshold,pair=r))
            print(t.name,threshold,r['effect'],flush=True)
    m=pair_metrics([r['pair'] for r in rows]);print('later diagnostic',m,flush=True)
    (ROOT/'later_experiment.json').write_text(json.dumps(dict(fixture_sha256=h,rows=rows,metrics=m),separators=(',',':')))
if __name__=='__main__':main()
