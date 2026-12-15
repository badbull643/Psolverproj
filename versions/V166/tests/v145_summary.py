"""Deterministic summaries of recorded runs; no new search or tuning."""
from v145_experiment import *
def main():
    f=frozen();summary={'gate':[],'totals':{},'optimization':[],'forced_continuation':[]}
    for g in f['groups']:
        row=dict(group=g['id'],modes={})
        control=None
        for m in f['modes']:
            z=read(ROOT/(g['id']+'_'+m+'.json'))
            score=M.score(z['best']);assert score is not None
            if m=='round_robin':control=score
            if m in ('proof_gate','probe_then_all'):assert score==control
            a=z['activation']
            row['modes'][m]=dict(score=score,spent=z['spent'],setup_rows=z['setup_rows'],cpu_ns=z['search_cpu_ns'],
                                gate_cpu_ns=z['gate_cpu_ns'],opened=z['opened'],stop=z['stop'],
                                activation=None if not a else {k:a[k] for k in ('at','state','activate')})
            tot=summary['totals'].setdefault(m,dict(spent=0,setup_rows=0,cpu_ns=0,gate_cpu_ns=0))
            for k,key in [('spent','spent'),('setup_rows','setup_rows'),('cpu_ns','search_cpu_ns'),('gate_cpu_ns','gate_cpu_ns')]:tot[k]+=z[key]
        summary['gate'].append(row)
    for file in ('optimization.json','optimization_extension.json'):
        for r in read(ROOT/file):
            rows=r['rows'];final=rows[-1]['result']
            summary['optimization'].append(dict(name=r['name'],source=file,parameters=r['certificate']['parameters'],
                prefix_caps=[x['cap'] for x in rows],bounds=[[x['result']['lower'],x['result']['upper']] for x in rows],
                nodes_fresh=sum(x['result']['search']['expanded'] for x in rows),
                nodes_retained=sum(x['incremental_nodes'] for x in rows),fresh_cpu_ns=sum(x['fresh_cpu_ns'] for x in rows),
                retained_cpu_ns=sum(x['retained_cpu_ns'] for x in rows),setup_cpu_ns=r['setup_cpu_ns'],final_status=final['status']))
    for g in ('mixed_triple','mixed_quad_gap'):
        for m in ('primitive_pause','proof_gate'):
            z=read(ROOT/(g+'_'+m+'_extended.json'))
            target=M.score(z['phases'][-1]['best'])
            hit=next(s for s in z['steps'] if M.score(s['state']['best']) is not None and M.score(s['state']['best'])<=target)
            summary['forced_continuation'].append(dict(group=g,mode=m,first_final_score_at=hit['total'],first_final_score_lane=hit['arm'],phases=[dict(cap=x['cap'],spent=x['spent'],score=M.score(x['best']),stop=x['stop'],cpu_ns=x['cpu_ns']) for x in z['phases']]))
    save(ROOT/'summary.json',summary)
    print(A.canonical(summary))
if __name__=='__main__':main()
