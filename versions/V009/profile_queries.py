"""Post-primary analysis: query-relative projections of exact residuals.
A layer's full states already discovered by the quotient compiler; profile is not a cheap discovery algorithm.
"""
import json,time
rows=[]
for line in open('results.jsonl'):
    r=json.loads(line)
    if r['arm']!='quotient-discovered' or r['status']!='exact':continue
    t=time.perf_counter(); dia=r['diagram']; layers=dia['rows']; n=len(layers); d=len(layers[0][0]); full=r['residual_widths']; countw=[0]*(n+1); unaryw=[0]*(n+1); countw[-1]=unaryw[-1]=full[-1]; vectors=[(0,),(1,)]; adds=0; maxslots=2
    for i in range(n-1,-1,-1):
        out=[]
        for edges in layers[i]:
            kids=[vectors[q] for q in edges]; c=sum(v[0] for v in kids); tail=tuple(sum(a) for a in zip(*(v[1:] for v in kids))); out.append((c,)+tuple(v[0] for v in kids)+tail); adds+=d*len(kids[0]);
        # false sentinel is not always reached by a prefix
        actual=out if len(out)==full[i] else out[1:]; assert len(actual)==full[i]
        countw[i]=len({v[0] for v in actual});unaryw[i]=len(set(actual));assert countw[i]<=unaryw[i]<=full[i]
        vectors=out;maxslots=max(maxslots,sum(map(len,out)))
    rows.append(dict(id=r['id'],full_widths=full,count_widths=countw,unary_widths=unaryw,addition_inputs=adds,max_vector_slots=maxslots,ms=(time.perf_counter()-t)*1000))
json.dump(rows,open('query_profiles.json','w'),indent=2)
for r in rows:print(r['id'],sum(r['full_widths']),sum(r['unary_widths']),sum(r['count_widths']),round(r['ms'],2))
