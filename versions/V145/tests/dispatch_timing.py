"""Exploratory cold-agenda timings; not a ranking criterion or guarantee."""
import json,time,statistics
from pathlib import Path
from psolve import agenda as A
ROOT=Path('runs/v132_development')
def main():
    x=json.loads((ROOT/'dispatch_experiment.json').read_text())
    pairs=[(r['name'],r['learned']['modes']) for row in x['rounds'] for r in row['transfer']]
    pairs.extend((r['task']['name'],r['modes']) for r in x['stress'] if r['distractors']==24)
    rows=[]
    for name,modes in pairs:
        samples=[[],[]]
        for repeat in range(5):
            for j in ((0,1) if repeat%2==0 else (1,0)):
                data=modes[j]['descriptor'];A.agenda_space.cache_clear()
                start=time.perf_counter();r=A.select(data);samples[j].append(time.perf_counter()-start)
                assert r['score']==modes[j]['report']['score'] and r['status']==modes[j]['report']['status']
        rows.append(dict(name=name,samples_seconds=samples,medians_seconds=[statistics.median(s) for s in samples]))
    (ROOT/'timing.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
