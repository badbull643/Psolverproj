"""Standalone, prospective correction. The frozen V4 runner/results are untouched."""
from v4_reference import State,construct,verify_witness,check_fact

def witness_stop(st):
    if any(not d for d in st.dom):return {'status':'impossible','empty':next(i for i,d in enumerate(st.dom) if not d)}
    if all(c is not None and check_fact(s,c) for s,c in zip(st.t['stations'],st.exact)):
        d,e=(l[2] for l in st.t['links'])
        for x in sorted(st.dom[0]):
            if x+d not in st.dom[1] or x+d+e not in st.dom[2]:continue
            w=[construct(s,c,v) for s,c,v in zip(st.t['stations'],st.exact,[x,x+d,x+d+e])]
            if not verify_witness(st.t,w):raise RuntimeError('Witness rejected')
            return {'status':'possible','witness':w}
    return {'status':'unknown'}

def closure(st):
    while True:
        v=witness_stop(st)
        if v['status']!='unknown':return v
        pending=[a for a in st.eligible()[0] if a>=6]
        if not pending:return v
        st.step(pending[0])

def solve(t):
    st=State(t)
    for a in (3,4,5):
        v=closure(st)
        if v['status']!='unknown':return v
        st.step(a)
    return closure(st)
