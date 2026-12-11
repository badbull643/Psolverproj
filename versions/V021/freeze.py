"""Extract all unique QQ(x) rational inputs in named ratint test functions; no integration calls."""
import ast, hashlib, json, pathlib, warnings
import sympy as s
from sympy.abc import x
from sympy.integrals.tests import test_rationaltools as rt
from sympy.polys.numberfields.tests import test_galoisgroups as gt
base=pathlib.Path(s.__file__).parent
p=pathlib.Path(rt.__file__)
source=ast.parse(p.read_text()); cases={}
for fn in source.body:
    if not isinstance(fn,ast.FunctionDef) or fn.name not in ('test_ratint','test_issue_5414','test_issue_25896'): continue
    env=dict(vars(rt))
    for st in fn.body:
        if isinstance(st,ast.Assign):
            assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('ratint','integrate') for n in ast.walk(st))
            exec(compile(ast.Module(body=[st],type_ignores=[]),str(p),'exec'),env)
        if not isinstance(st,ast.Assert):continue
        for n in ast.walk(st):
            if not isinstance(n,ast.Call) or not isinstance(n.func,ast.Name) or n.func.id!='ratint':continue
            if len(n.args)<2:continue
            arg=eval(compile(ast.Expression(n.args[0]),str(p),'eval'),env)
            var=eval(compile(ast.Expression(n.args[1]),str(p),'eval'),env)
            if var!=x:continue
            if isinstance(arg,tuple):arg=arg[0]/arg[1]
            expr=s.cancel(arg)
            if expr.free_symbols-{x} or not expr.is_rational_function(x):continue
            num,den=map(lambda z:s.Poly(z,x,domain='QQ'),expr.as_numer_denom())
            key=str(expr)
            cases.setdefault(key,[]).append(f'{fn.name}:{n.lineno}')
ints=[{'id':f'I{i+1:02}','expr':k,'source':v} for i,(k,v) in enumerate(cases.items())]
polys=[]; refs={}
for n in (5,6):
    for j,(f,G,alt) in enumerate(gt.test_polys_by_deg[n]):
        key=f'G{n}_{j+1:02}'
        polys.append({'id':key,'coeffs':[int(c) for c in s.Poly(f,x).all_coeffs()], 'source':f'Cohen fixtures, degree {n}, index {j}'})
        refs[key]={'group':G.name,'even':alt,'solvable':bool(G.get_perm_group().is_solvable)}
for key,f,solv in [('V20_N',x**5-x-1,False),('V20_Y',x**5-2,True)]:
    polys.append({'id':key,'coeffs':[int(c) for c in s.Poly(f,x).all_coeffs()],'source':'V20 historical control'})
    refs[key]={'group':'S5' if not solv else 'M20','even':False,'solvable':solv}
protocol={'sympy':s.__version__,'source_sha256':{str(q.relative_to(base)):hashlib.sha256(q.read_bytes()).hexdigest() for q in (p,pathlib.Path(gt.__file__))},'integrals':ints,'galois':polys,'prime_menu':[2,3,5,7,11,13,17,19,23,29,31],'repetitions':3,'seed':21001,'methods':{'integrals':['direct','preflight','reuse'],'galois':['direct','modular','modular_discriminant']},'goals':{'integrals':'return elementary local primitive and rational-primitive status; exact derivative validation after timing','galois':'decide solvability by radicals, with supplied monic irreducible polynomial fixtures; verify irreducibility inside every method'},'notes':'Fixed fixtures; no blind holdout. Expected group labels separate; methods do not read them. Cache clearing before each timed method; catalogue setup charged once per routed batch; separate audit. No solver tuning on results.'}
for path,obj in [('protocol.json',protocol),('references.json',refs)]:pathlib.Path(path).write_text(json.dumps(obj,indent=2)+'\n')
print('integrals',len(ints),'galois',len(polys))
