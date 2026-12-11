import json, pathlib, sympy
from sympy.combinatorics.galois import S5TransitiveSubgroups,S6TransitiveSubgroups
from sympy.combinatorics import AlternatingGroup, SymmetricGroup, CyclicGroup, DihedralGroup
P=pathlib.Path(__file__).parent
old=json.loads((P/'inherited_V21_protocol.json').read_text())
ref=json.loads((P/'inherited_V21_references.json').read_text())
groups=[]
for n,es in [(5,S5TransitiveSubgroups),(6,S6TransitiveSubgroups)]:
 for e in es:
  g=e.get_perm_group()
  groups.append(dict(id=f'{n}_{e.name}',n=n,generators=[p.array_form for p in g.generators],source='SymPy 1.14.0 transitive subgroup catalogue'))
for n in [3,4]:
 for name, g in [('C',CyclicGroup(n)),('D',DihedralGroup(n)),('A',AlternatingGroup(n)),('S',SymmetricGroup(n))]:
  groups.append(dict(id=f'{n}_{name}{n}',n=n,generators=[p.array_form for p in g.generators],source='standard group constructors'))
p=dict(sympy=sympy.__version__,groups=groups,quintics=[x for x in old['galois'] if len(x['coeffs'])==6],degree_cap='n(n-1)/2',orbit_search='All H-orbits in monomials, by degree; stop at first degree where common stabilizer is H. Select first single orbit with exact H if available.',resolvent='Discover degree and orbit of normalizer of a 5-cycle, construct exact universal resolvent by symmetry, evaluate seven inherited quintics; squarefree guard, exact rational root test, full group fallback if collision. Compare direct library and library lookup resolvent, including construction.',repetitions=3,seed=22022,notes='All groups and previous quintics are preselected; no blind evaluation; group classification imported. Geometry transfer analytic, separate. Timing setup separated, no human formalisation charged.')
(P/'protocol.json').write_text(json.dumps(p,indent=2)+'\n');(P/'references.json').write_text(json.dumps({x['id']:ref[x['id']] for x in p['quintics']},indent=2)+'\n')
