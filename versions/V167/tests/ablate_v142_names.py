"""Exploratory, post-freeze isolation of intermediate vs terminal names."""
from budget_naming_experiment import *
def main():
    f=frozen();lib=learn(f);results={}
    for tag in ('universal','fiber'):
        for mode,cap in [('intermediate_only',8),('terminal_only',6)]:
            selected=[x['fragment'] for x in lib if (x['fragment']['body']['output']=='goal')==(mode=='terminal_only')]
            cs=[ctx(row,f) for row in f[tag+'_search']];r=B.Registry(selected);a=B.Agenda(cs,r,max_cost=cap)
            s=a.advance(cap,5000,a.started+30_000_000_000)
            if s['selected'] is not None:
                p=r.program(cs[0],R.decode(s['selected']['surface']))
                assert all(A.verify(A.certificate(c,p)) for c in cs)
            results[tag+'_'+mode]=s
            print(tag,mode,'depth',cap,'trials',s['trials'],'selected',None if not s['selected'] else {k:s['selected'][k] for k in ('rows','elements','surface_cost','primitive_cost','trial')},'reason',s['reason'],flush=True)
    (ROOT/'exploratory_ablation.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
