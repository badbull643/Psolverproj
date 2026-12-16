"""Sequential training; only current literal contract and previous definitions
enter solver. Record total training and promotion expense and every snapshot.
"""
import json,time,hashlib
from pathlib import Path
from psolve import open_growth as V,interface_search as I,growth as G
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,indent=1)+'\n')
if __name__=='__main__':
    cat=V.empty();total=0;summary=[]
    for j in read(ROOT/'training/jobs.json'):
        p=ROOT/j['input'];t=read(p);out=ROOT/'training/results'/j['id'];out.mkdir(parents=True,exist_ok=False)
        start=time.monotonic();before=G.digest(cat)
        r=V.solve(t,'v184-obligation-transfer',30000,6,cat)
        r['input_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        write(out/'answer.json',r)
        m=I.Meter(30000-r['paid'],start+6)
        try:new,added,stopped=V.promote(t,r,cat,m)
        except G.SearchStop:new,added,stopped=cat,[],True
        V.validate_catalogue(new)
        s=dict(id=j['id'],before=before,after=G.digest(new),added=added,stopped=stopped,
               solve_paid=r['paid'],promotion_paid=m.paid,promotion_counts=dict(m.count),status=r['status'],catalogue_size=len(new['entries']))
        assert r['paid']+m.paid<=30000
        write(out/'promotion.json',s);write(out/'catalogue.json',new)
        cat=new;summary.append(s);total+=r['paid']+m.paid
        print(j['id'],r['status'],r['paid'],m.paid,len(added),len(cat['entries']),flush=True)
    write(ROOT/'knowledge.json',cat);write(ROOT/'training/summary.json',dict(records=summary,total_paid=total,final_digest=G.digest(cat)))
