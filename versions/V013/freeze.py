import json,hashlib
from pathlib import Path
import sympy as s, networkx as nx
P=json.loads(Path('inherited/protocol.json').read_text())
x,y,z=s.symbols('x y z')
new=[('shifted-square-3',(x-3*y)**2,True),('shifted-square-half',(2*x-y)**2,True),('two-shifts',(x-2*y)**2*(x-3*y)**2,True),('strict-unbalanced',x*x-3*x*y+3*y*y,True),('strict-mixed',x**4-x**3*y-x*y**3+y**4+x*x*y*y,True),('flat-with-positive-factor',(x-y)**4*(x+y),True),('weighted-schur',sum(a*(a-b)*(a-c) for a,b,c in [(2*x,y,z),(y,z,2*x),(z,2*x,y)]),True),('mixed-gap',(x-y)**2*(x*x-x*y+y*y),True),('strict-positive-multiplier-test',(x-y)**2*(x*x-2*x*y+2*y*y),True),('false-shifted',(x-2*y)**2-y*y,False)]
for name,f,valid in new:
    vs=sorted(f.free_symbols,key=str);P['cases'].append(dict(name=name,n=len(vs),group='V13-diagnostic',known_nonnegative=valid,terms=[[list(m),str(c)] for m,c in s.Poly(f,*vs).terms()]))
# Published named graph families, generated from networkx definitions, not blind tasks.
graphs=[('cycle5',nx.cycle_graph(5),2),('cycle7',nx.cycle_graph(7),3),('cycle9',nx.cycle_graph(9),4),('complete5',nx.complete_graph(5),1),('bipartite3_4',nx.complete_bipartite_graph(3,4),4),('grid3_3',nx.grid_2d_graph(3,3),5),('wheel6',nx.wheel_graph(6),2),('wheel8',nx.wheel_graph(8),3),('Petersen',nx.petersen_graph(),4),('icosahedral',nx.icosahedral_graph(),3),('dodecahedral',nx.dodecahedral_graph(),8),('Chvatal',nx.chvatal_graph(),4),('house',nx.house_graph(),2),('bull',nx.bull_graph(),3),('cycle7-false',nx.cycle_graph(7),2),('Petersen-false',nx.petersen_graph(),3),('cycle9-loose',nx.cycle_graph(9),5)]
G=[]
for name,g,k in graphs:
    g=nx.convert_node_labels_to_integers(g);G.append(dict(name=name,n=len(g),edges=sorted([sorted(e) for e in g.edges]),bound=k))
protocol=dict(version='V13',reps=3,denominator_cap=100000,polynomials=P['cases'],graphs=G,scale_factors=['2','1/2','3','1/3'],multipliers=['sum^1','sum^2','sum^3','pairs','1+sum'],poly_methods=['direct','unguided','guided'],graph_methods=['all-cuts','guided','direct-branch'],cycle_max=9,graph_cut_selection='largest exact positive violation, stable ties',description='All V12 cases retained (retrospective) plus ten designed diagnostic polynomials; named graph families with fixed conjectured bounds; candidate menu shared; no blind claims. All 3 repetitions rotate method order. No time cap; degree and cycle caps as stated. LP numerical proposals only; exact verification. No changes after freezing.')
p=Path('protocol.json');p.write_text(json.dumps(protocol,indent=2)+'\n');Path('PROTOCOL.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  protocol.json\n');print(len(P['cases']),len(G))
