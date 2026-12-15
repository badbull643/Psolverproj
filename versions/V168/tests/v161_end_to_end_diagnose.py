"""Post-hoc cost diagnosis, NOT part of autonomous solve.
Use existing cover-only proof form to check whether root branch search
actually improved the bound already obtained from acquired local evidence.
"""
import json,sys
from pathlib import Path
from psolve import recursive_bounds as D,bound_composition as B,reasoning as R
from v161_end_to_end_challenge import independently_check,save
ROOT=Path('runs/end_to_end_challenge')
def run(label):
    z=json.loads((ROOT/(label+'_result.json')).read_text());d=json.loads((ROOT/(label+'_dag.json')).read_text())
    old=d['nodes'][d['root']];n=old['size'];es=tuple(old['edges']);v=D.Verifier()
    cover=v.compile(n,lambda vs:B.induced(vs,es),D.binding(n,es),old.get('covers',[]),d['nodes'],True)
    if cover is None:return
    u=cover.root_upper
    out=dict(cover_only_upper=u,search_upper=z['result']['upper'],root_search_nodes=old['result'].get('expanded',0),
             root_search_improved_upper=u>z['result']['upper'])
    extended=ROOT/(label+'_extended_incumbent.json');w=json.loads(extended.read_text()) if extended.exists() else z
    if u==w['result']['upper']:
        # Use the SAME checked local dependencies, not an externally supplied rule.
        p=D.named(dict(kind='recursive_local_v1',size=n,edges=list(es),covers=old['covers'],limit=0,result={'upper':u}))
        nodes={k:d['nodes'][k] for k in D.reachable(p['covers'],d['nodes'])};nodes[p['name']]=p
        rep=json.loads((ROOT/(label+'_representation_certificate.json')).read_text())
        checked,_=independently_check(R.decode(z['source']['term']),z['source']['parameters'],z['route'],rep,p['name'],nodes,R.decode(w['witness']),w['result'])
        out['posthoc_cover_only_verification']=checked
        save(label+'_cover_only_dag',dict(root=p['name'],nodes=nodes))
    save(label+'_cost_diagnosis',out);print(label,out,flush=True)
if __name__=='__main__':
    for label in sys.argv[1:]:run(label)
