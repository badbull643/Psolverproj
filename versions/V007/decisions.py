"""Extract a predeclared diagnostic: first genuinely ambiguous viable state per exactly labelled test task.
Labels are generated only offline from the full affine solution set; not fed to Qwen.
"""
import json,hashlib,random,math
from pathlib import Path
from engine import *
ROOT=Path(__file__).parent

def build():
    pr=json.loads((ROOT/'protocol.json').read_text());results=json.loads((ROOT/'results.json').read_text());ts={t['id']:t for t in pr['tasks']};records=[]
    for x in results:
        if x['split']!='test':continue
        ds=[d for d in x.get('audit',[]) if len(d['viable'])<len(d['choices'])]
        if not ds:continue
        d=ds[0];t=ts[x['task']];S,A=d['selected'],d['available'];c=d['choices'];v=d['viable'];remaining=t['bound']-S.bit_count();r=t['target']^syndrome(t['columns'],S)
        # label positions shuffled independently of score and truth, then reversed.
        perm=sorted(c);random.Random(72100+len(records)).shuffle(perm)
        rec=dict(id=t['id'],family=t['family'],rows=t['rows'],columns=t['columns'],residual=r,available=A,selected=S,remaining=remaining,orders=[perm,perm[::-1]],viable=v,gain=c[0],index=min(c),uniform=len(v)/len(c),lookahead={})
        for cap in [3000,10000,30000]:
            look={}
            for i in c:
                sub=dict(rows=t['rows'],columns=[t['columns'][j] for j in bits(A&~(1<<i))],target=r^t['columns'][i],bound=remaining-1)
                z=search(sub,cap=cap)
                if z['status']=='solved':assert i in v
                if z['status']=='excluded-within-bound':assert i not in v
                look[str(i)]={k:z[k] for k in ('status','work_total','wall_ns')}
            scores={'solved':2,'unknown':1,'excluded-within-bound':0}
            best=max(c,key=lambda i:(scores[look[str(i)]['status']],-c.index(i)))
            rec['lookahead'][str(cap)]={'best':best,'branches':look}
        records.append(rec)
    return dict(version='v7-rank-1',expected_gguf='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730',records=records)
if __name__=='__main__':
    p=ROOT/'decision_protocol.json';d=build();p.write_text(json.dumps(d,indent=2)+'\n');(ROOT/'DECISIONS.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  decision_protocol.json\n');r=d['records'];print('records',len(r));print('gain',sum(x['gain'] in x['viable'] for x in r),'index',sum(x['index'] in x['viable'] for x in r),'uniform',sum(x['uniform'] for x in r))
    for cap in ['3000','10000','30000']:
        print(cap,sum(x['lookahead'][cap]['best'] in x['viable'] for x in r),sum(z['work_total'] for x in r for z in x['lookahead'][cap]['branches'].values()),sum(z['wall_ns'] for x in r for z in x['lookahead'][cap]['branches'].values())/1e9)
