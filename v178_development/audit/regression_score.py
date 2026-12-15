"""Compare with published V177 baseline in sibling checkout; preserve initial score."""
import json,collections
from pathlib import Path
from fractions import Fraction
P=Path(__file__).resolve().parents[1];root=P/'regression'
def match(v,r):
    if type(r) is bool:return type(v) is bool and v==r
    if v is None or type(v) is bool:return False
    if type(r) is int:
        try:return Fraction(str(v))==r
        except Exception:return False
    return str(v).replace(' ','')==str(r).replace(' ','')
ref=json.loads((root/'references.json').read_text());tot=collections.Counter();rows=[]
for co,i,m,b,f in json.loads((root/'jobs.json').read_text()):
    old=P.parent/'v177/results'/co/i/m/'answer.json';new=root/'results'/co/i/m/'answer.json'
    a=json.loads(old.read_text()) if old.exists() else {};z=json.loads(new.read_text()) if new.exists() else {}
    truth=ref[co.split('_')[1]][i]['answer'];s=a.get('evidence_status');t=z.get('evidence_status')
    aa=match(a.get('answer'),truth) and s in ('certified_exact','legacy_exact_claim');zz=match(z.get('answer'),truth) and t in ('certified_exact','legacy_exact_claim')
    tot['old_exact']+=aa;tot['new_exact']+=zz;tot['old_certified']+=aa and s=='certified_exact';tot['new_certified']+=zz and t=='certified_exact';tot['wrong_new']+=t in ('certified_exact','legacy_exact_claim') and not zz;tot['gained']+=zz and not aa;tot['lost']+=aa and not zz
    rows.append(dict(cohort=co,id=i,reference=truth,old_answer=a.get('answer'),new_answer=z.get('answer'),old_status=s,new_status=t,old_exact=aa,new_exact=zz))
(root/'summary.json').write_text(json.dumps(dict(aggregates=dict(tot),rows=rows),indent=1)+'\n');print(dict(tot))
