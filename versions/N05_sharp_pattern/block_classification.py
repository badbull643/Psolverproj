"""Verify T27 against the six-message exact checker on the reference suite."""
import six_reference as s
cs=list(s.cases());actual=s.batch(cs)
assert len(actual)==len(cs)
for ss,m in zip(cs,actual):
    U=set().union(*(set.intersection(*(set(e) for e in a)) for a in ss[1:]))
    predicted=all(set(e)<=U for e in ss[0]) and any(not(set(ss[0])&set(a)) for a in ss[1:])
    assert predicted==bool(m & (1<<7)),(ss,m,U,predicted)
print('Block classification comparisons:',len(cs),'disagreements: 0')
