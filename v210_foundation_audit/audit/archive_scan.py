"""Full local cumulative archive source census and targeted remote historical cross-check.
No old solver is imported or executed by this census.
"""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];A=ROOT.parent
origins={'v205-cumulative':A/'v205_development/psolve','v205-lean':A/'v205_development/lean_source/psolve','v206-lean':A/'v206_development/lean_source/psolve','v207-lean':A/'v207_development/lean_source/psolve','v208-lean':A/'v208_development/lean_source/psolve','v209-strict':A/'v209_zero_primitives/strict_source/psolve','v209-host-off':A/'v209_zero_primitives/host_off_source/psolve','remote-samples':ROOT/'history/source_samples'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out={}
unique=set()
for label,d in origins.items():
    rows=[]
    for f in sorted(d.rglob('*.py')):
        if '__pycache__' in f.parts:continue
        txt=f.read_text()
        try:
            t=ast.parse(txt)
            defs=[x.name for x in t.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
            imports=[ast.unparse(x) for x in t.body if isinstance(x,(ast.Import,ast.ImportFrom))]
            err=None
        except SyntaxError as e:defs=[];imports=[];err=str(e)
        h=sha(f);unique.add(h);rows.append(dict(path=str(f.relative_to(d)),sha256=h,definitions=defs,imports=imports,parse_error=err))
    out[label]=rows
(ROOT/'history/source_census.json').write_text(json.dumps(dict(scanned=out,unique_file_contents=len(unique)),indent=1,sort_keys=True)+'\n')
print({k:len(v) for k,v in out.items()},'unique sources',len(unique),'parse errors',sum(r['parse_error'] is not None for rows in out.values() for r in rows))
