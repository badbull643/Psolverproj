"""Post-fit diagnostic: check early primitive certificate against extremal
source-row family in the admitted two-quantifier transport order.
No policy change and no assumption about arbitrary compressed formulas."""
from acquisition_experiment import *
def extremal(cert):
    rows=R.decode(cert['source_rows']);candidate=R.decode(cert['candidate_rows'])
    outer,inner,polarity=cert['signature']
    # Universal outer needs hardest row, existential outer easiest.
    minimize=(outer=='forall')==(inner=='exists')
    r,s,x=map(T.var,('_candidate_row','_other_row','_element'));d=T.wrap(rows)
    small,large=(s,r) if minimize else (r,s)
    proper=(T.card(small)<T.card(large))&T.forall(x,small,T.member(x,large))
    q=T.setof(r,d,~T.exists(s,d,proper));front=T.fast(q)({})
    # Existing local proof transport verifies that this extremal family
    # is an equivalent representation. This is diagnostic, not a search
    # action or a new inference primitive.
    f=A.check_transport(rows,front,outer,inner);b=A.check_transport(front,rows,outer,inner)
    return dict(query=R.encode(q),frontier=R.encode(front),forward=f,backward=b,
                sense='minimal' if minimize else 'maximal',exact_family=candidate==front,
                candidate_rows=len(candidate),frontier_rows=len(front))
def main():
    f=frozen();out={}
    groups=[g['id'] for g in f['heldout_groups']]+['mixed_quad','cover_nested']
    for tag in groups:
        z=read(ROOT/(tag+'_primitive_pause.json'))
        first=next(s for s in z['steps'] if s['state']['best'] is not None)
        e=R.decode(first['state']['best']['expanded']);c=ctx(z['group']['rows'][0],f);p=A.distill(c,e)
        checks=z['checked'][p['name']]['checks'];assert all(A.verify(x['certificate']) for x in checks)
        diag=[extremal(x['certificate']) for x in checks]
        out[tag]=dict(first_checkpoint=first['total'],checks=diag)
        print(tag,'first',first['total'],[(d['candidate_rows'],d['frontier_rows'],d['exact_family']) for d in diag],flush=True)
    if '--replay' in sys.argv:assert A.canonical(out)==A.canonical(read(ROOT/'frontier_diagnostic.json'));print('exact frontier replay passed')
    else:save(ROOT/'frontier_diagnostic.json',out)
if __name__=='__main__':main()
