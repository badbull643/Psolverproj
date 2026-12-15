from pathlib import Path
import json
R=Path('runs/v152_development');P=Path('runs/v151_development')
def load(p):return json.loads(p.read_text())
def row(z):
    o=z.get('objects') or {};a=o.get('objects') or {};c=o.get('counts') or {};ac=a.get('counts') or {}
    return dict(graph_s=z['graph_cpu_ns']/1e9,events=len(z['events']),tasks=z['task_count'],trials=z['phases'][-1]['spent'],
                stop=z['phases'][-1]['stop'],unique_proofs=z['unique_proofs'],reused_proofs=z['reused_proofs'],
                row_hits=c.get('row_hits'),row_builds=c.get('row_builds'),static_validations=c.get('static_validations'),
                static_hits=c.get('static_validation_hits',0),template_bindings=c.get('template_bindings',0),
                templates=c.get('templates',0),arena_visits=ac.get('visits'),wire_visits=ac.get('wire_visits'),
                wire_builds=ac.get('wire_builds'),digest_builds=ac.get('digest_builds'),digest_hits=ac.get('digest_hits'),
                retained=a.get('retained'),wire_bytes=a.get('wire_bytes'),arena_s=a.get('cpu_ns',0)/1e9,
                wire_s=a.get('wire_cpu_ns',0)/1e9,results=z['results'])
def main():
    f=load(Path('tests/fixtures/v152_objects.json'));out={}
    for g in f['groups']:
        t=g['tag'];z={}
        if 'prior' in g:z['historical_v151']=row(load(P/(g['prior']+'_carry.json')))
        for mode in ('wire','refs','templates','no_rows','no_static','fallback','no_wire_cache'):
            p=R/(t+'_'+mode+'.json')
            if p.exists():z[mode]=row(load(p))
        out[t]=z
    out['generic']=[{k:v for k,v in z.items() if k in ('cpu_ns','duplicates','consumer','objects')} for z in load(R/'generic.json')]
    (R/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
    for tag,z in out.items():
        if isinstance(z,dict):print(tag,[(k,round(v['graph_s'],3),v['events'],v['arena_visits'],v['wire_visits']) for k,v in z.items()])
if __name__=='__main__':main()
