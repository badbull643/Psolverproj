from engine import *
from pathlib import Path
import json,hashlib
P=Path(__file__).parent

def main():
    p=P/'protocol.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==(P/'PROTOCOL.sha256').read_text().split()[0];pr=json.loads(p.read_text());out=[]
    for t in pr['tasks']:
        fam=t['family'];lim=pr['limits'][fam]
        for form,mode in [('original','raw-factor'),('mixed','raw'),('mixed','raw-factor'),('mixed','span' if fam=='reach' else 'canonical'),('mixed','factored')]:
            z=solve(t,mode,form,lim);assert z['status'] in ('unknown',t['truth']),(t['id'],z);out.append(z)
        print(t['id'],[(z['mode'],z['status'],z['work'],round(z['wall_ns']/1e6,1),z['components']) for z in out[-5:]],flush=True)
    (P/'results.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
