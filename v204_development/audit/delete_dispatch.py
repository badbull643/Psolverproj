"""Physically remove superseded routines and native registrations from a copied worker."""
import ast,hashlib
from pathlib import Path
def modify(path,klass,names,remove_registration=False):
    raw=path.read_text();lines=raw.splitlines(keepends=True);tree=ast.parse(raw)
    spans=[]
    for node in tree.body:
        if isinstance(node,ast.ClassDef) and node.name==klass:
            for method in node.body:
                if isinstance(method,ast.FunctionDef):
                    if method.name in names:
                        spans.append((method.lineno,method.end_lineno,method.name))
                    elif method.name=='__init__' and remove_registration:
                        for stmt in method.body:
                            # Exactly old self.ops assignment or self.ops.extend
                            val=stmt.value if isinstance(stmt,(ast.Assign,ast.Expr)) else None
                            if isinstance(stmt,ast.Assign) and any(isinstance(t,ast.Attribute) and isinstance(t.value,ast.Name) and t.value.id=='self' and t.attr=='ops' for t in stmt.targets):
                                spans.append((stmt.lineno,stmt.end_lineno,'registration'))
                            elif isinstance(val,ast.Call) and isinstance(val.func,ast.Attribute) and isinstance(val.func.value,ast.Attribute) and isinstance(val.func.value.value,ast.Name) and val.func.value.value.id=='self' and val.func.value.attr=='ops':
                                spans.append((stmt.lineno,stmt.end_lineno,'registration'))
    assert {n for _,_,n in spans if n!='registration'}==set(names)
    assert sum(n=='registration' for _,_,n in spans)==int(remove_registration)
    for lo,hi,_ in sorted(spans,reverse=True):del lines[lo-1:hi]
    result=''.join(lines);ast.parse(result);path.write_text(result)
    return dict(file=path.name,removed=[n for _,_,n in spans],original=hashlib.sha256(raw.encode()).hexdigest(),remaining=hashlib.sha256(result.encode()).hexdigest())
def delete(psolve):
    p=Path(psolve);r=[]
    for fn in ('recursive_engine.py','support_engine.py','support_program.py','ordered_engine.py','ordered_polynomial.py'):
        f=p/fn;digest=hashlib.sha256(f.read_bytes()).hexdigest();f.unlink();assert not f.exists();r.append(dict(file=fn,removed=['entire-file'],original=digest))
    r.append(modify(p/'base_engine.py','Engine',{'solve','equal','name','delegate'},True))
    r.append(modify(p/'strategy_engine.py','Engine',set(),True))
    r.append(modify(p/'obligation_engine.py','Engine',set(),True))
    return r
