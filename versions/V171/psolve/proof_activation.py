"""V145: checked row-family slack as an opt-in name-acquisition signal.

The extremal family is an ordinary comprehension, not an agenda rule.
Equality is a certificate about the admitted transport family only, not
a lower bound on syntactic cost or all possible representations.
"""
from . import compose_agenda as A, reasoning as R, terms as T, symbolic_control as M

def extremal(cert):
    """Verify input independently, then both directions of the frontier."""
    A.verify(cert)
    rows=R.decode(cert['source_rows']);candidate=R.decode(cert['candidate_rows'])
    outer,inner,_=cert['signature'];minimize=(outer=='forall')==(inner=='exists')
    r,s,x=map(T.var,('_candidate_row','_other_row','_element'))
    d=T.wrap(rows);small,large=(s,r) if minimize else (r,s)
    proper=(T.card(small)<T.card(large))&T.forall(x,small,T.member(x,large))
    q=T.setof(r,d,~T.exists(s,d,proper));front=T.fast(q)({})
    forward=A.check_transport(rows,front,outer,inner)
    backward=A.check_transport(front,rows,outer,inner)
    return dict(query=R.encode(q),frontier=R.encode(front),forward=forward,backward=backward,
                sense='minimal' if minimize else 'maximal',exact_family=candidate==front,
                candidate_rows=len(candidate),frontier_rows=len(front),
                candidate_elements=sum(map(len,candidate)),frontier_elements=sum(map(len,front)))

def assess(cs,best,checked):
    """No certificate means unknown, never evidence of zero slack."""
    if best is None:return dict(state='unknown',diagnostics=[])
    p=A.distill(cs[0],R.decode(best['expanded']))
    checks=checked[p['name']]['checks']
    if len(checks)!=len(cs):raise ValueError('incomplete checked cohort')
    ds=[]
    for c,x in zip(cs,checks):
        cert=x['certificate']
        if A.canonical(cert['source'])!=A.canonical(R.encode(c.source)) or A.canonical(cert['parameters'])!=A.canonical(c.parameters):
            raise ValueError('context mismatch')
        ds.append(extremal(cert))
    return dict(state='exact_family' if all(d['exact_family'] for d in ds) else 'family_slack',diagnostics=ds)

class DelayedPortfolio(M.LivePortfolio):
    """Lazy arms can be activated once, without rebuilding primitive state."""
    def __init__(self,cs,factories,limits,policy):
        if 'primitive' not in factories:raise ValueError('missing primitive lane')
        super().__init__(cs,{'primitive':factories['primitive']},limits,policy)
        self.pending={k:v for k,v in factories.items() if k!='primitive'}
        self.alloc=M.RoundRobinAllocation(policy,self.arms,limits['quantum'])
        self.activation=None
    def decide(self,control=False):
        if self.activation is not None:raise ValueError('already decided')
        evidence=dict(state='unknown',diagnostics=[]) if control else assess(self.cs,self.alloc.best,self.checked)
        state=evidence['state']
        if state not in ('unknown','exact_family','family_slack'):raise ValueError('unknown proof disposition')
        activate=control or state!='exact_family'
        # Encode the explicit policy as a finite selection over admissible actions.
        # Action 0 = continue primitive, action 1 = activate named lanes.
        a=T.var('_activation');choices=T.wrap(frozenset((int(activate),)))
        q=T.minimum(a,choices,a,T.wrap(True))
        choice=T.fast(q)({})
        if choice!=int(activate):raise ValueError('invalid activation')
        self.activation=dict(state=state,control=control,at=self.alloc.spent,activate=bool(choice),
                             query=R.encode(q),diagnostics=evidence['diagnostics'])
        if choice:
            self.factories.update(self.pending);self.arms=tuple(self.factories)
            self.alloc.state.extend(M.Allocation(self.alloc.policy,self.pending,self.alloc.quantum).state)
        self.pending={}
        return self.activation
