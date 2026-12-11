"""Independent concrete evaluation of encoded rules and certificate expressions.
Uses Python set traversal and explicit monomial products, not the synthesis primitives.
"""
import json,hashlib
from pathlib import Path
from collections import deque
ROOT=Path(__file__).resolve().parent

def eval_poly(p,x,n):
    return sum(all((x>>i)&1 for i in range(n) if (m>>i)&1) for m in p)%2

def table(sys):
    n=sys['n'];rules=sys['rules'];out=[]
    for x in range(1<<n):
        row=[]
        for r in rules:
            if eval_poly(r['guard'],x,n):row.append(sum(eval_poly(f,x,n)<<i for i,f in enumerate(r['outputs'])))
        out.append(row)
    return out

def reachable(adj,s):
    S={s};q=[s]
    for x in q:
        for y in adj[x]:
            if y not in S:S.add(y);q.append(y)
    return S

def main():
    for m in ('PROTOCOL.sha256','LIBRARY.sha256'):
        for line in (ROOT/m).read_text().splitlines():
            digest,f=line.split();assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==digest
    data=json.loads((ROOT/'split.json').read_text());res=json.loads((ROOT/'results.json').read_text());post=json.loads((ROOT/'posthoc_results.json').read_text());ledger=json.loads((ROOT/'promotion_ledger.json').read_text());candidates=json.loads((ROOT/'candidates.json').read_text())
    byid={d['id']:d for d in data};labels=certs=neg=0
    for d in data:
        adj=table(d);n=d['n'];checks=[]
        for q in d['queries']:
            assert (q['t'] in reachable(adj,q['s']))==q['reachable'];labels+=1
        for item in candidates:
            if item['id']!=d['id']:continue
            q=d['queries'][0]
            for r in item['records']:
                if r['status']=='PROVED_UNREACHABLE':checks.append((q,r['polynomial']))
                else:
                    ends=[q['s'],q['t']]
                    for j,x,y in r['witnesses']:
                        rr=d['rules'][j];assert eval_poly(rr['guard'],x,n) and sum(eval_poly(f,x,n)<<i for i,f in enumerate(rr['outputs']))==y
                        ends.extend([x,y])
                    assert all(sum(eval_poly([m],x,n) for x in ends)%2==0 for m in range(1,1<<n) if m.bit_count()<=r['degree']);neg+=1
        for item in ledger:
            for hit in item['validation_transfers']:
                if hit['system']==d['id']:checks.append((hit['query'],hit['certificate']['poly']))
        for result,methods in ((res,('base','learned','cold_degree3')),(post,('filtered_library','filtered_fresh','archive_retained'))):
            for row in result['rows']:
                if row['system']!=d['id']:continue
                for method in methods:
                    cert=row[method]['certificate']
                    if cert['kind']=='conservation':checks.append((row['q'],cert['poly']))
        for q,p in checks:
            val=[eval_poly(p,x,n) for x in range(1<<n)]
            assert val[q['s']]!=val[q['t']] and all(val[x]==val[y] for x,row in enumerate(adj) for y in row);certs+=1
    print(json.dumps(dict(locked_input_hashes='verified',concrete_label_rechecks=labels,conservation_certificate_replays=certs,negative_span_certificate_replays=neg,disagreements=0),indent=2))
if __name__=='__main__':main()
