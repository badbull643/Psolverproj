"""Build a physically minimal cold solver image from exact retained B primitives.
No specialist solver, legacy agenda, old dispatch, or supplied strategy library.
The parent package remains only in the research archive/teacher and scorer.
"""
from pathlib import Path
import ast,hashlib,json,shutil
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'psolve'
DST=ROOT/'lean_source'/'psolve'
def text(name):return (SRC/name).read_text()
def nodes(name,names):
    s=text(name);ls=s.splitlines(keepends=True);tree=ast.parse(s);out=[]
    for q in tree.body:
        if getattr(q,'name',None) in names:
            lo=min([q.lineno]+[x.lineno for x in getattr(q,'decorator_list',[])])
            out.append(''.join(ls[lo-1:q.end_lineno]))
    assert len(out)==len(names),(name,names)
    return '\n\n'.join(out)+'\n'
def methods(name,cls,names):
    s=text(name);ls=s.splitlines(keepends=True);tree=ast.parse(s);q=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==cls)
    p=[x for x in q.body if getattr(x,'name',None) in names];assert len(p)==len(names)
    return '\n'.join(''.join(ls[x.lineno-1:x.end_lineno]) for x in p)+'\n'
def main():
    DST.mkdir(parents=True,exist_ok=True)
    files={}
    for n in ('base_objects.py','structural_identity.py','base_ring.py','recursive_polynomial.py','square_objects.py','mission.py'):
        files[n]=text(n)
    files['base_ring.py']=text('base_ring.py')[:text('base_ring.py').index('def lift(')]+text('base_ring.py')[text('base_ring.py').index('def scope('):]
    files['compositional_objects.py']='from fractions import Fraction\nimport time\nfrom . import structural_identity as I\nclass Objects(I.Arena):\n'+methods('compositional_objects.py','Objects',{'__init__','_remember','_add','_intern','_compose','compose','children'})
    files['terms.py']=text('terms.py').split('# ---------------------------------------------------------------- compilation to closures')[0].replace('from . import spaces as SP','')
    codec=nodes('reasoning.py',{'encode','decode','same'})
    codec='\n'.join(l for l in codec.splitlines() if not any(x in l for x in ('isinstance(value, Operation)','isinstance(value, Derivation)','isinstance(value, Procedure)',"if kind == 'operation':","op = p[0]; return Operation","if kind == 'derivation':","if kind == 'procedure':")))+'\n'
    files['reasoning.py']='from fractions import Fraction\nimport json\nfrom . import terms as TM\n'+codec
    files['residual_unified.py']='import collections,time\n'+nodes('residual_unified.py',{'Stop','Unsupported','Meter'})
    files['program_kernel.py']=nodes('program_kernel.py',{'Invalid'})
    files['quadratic_transform.py']='import sympy as sp\nfrom . import residual_unified as U\nclass RealProgram:\n'+methods('quadratic_transform.py','RealProgram',{'term','poly'})
    helpers=nodes('base_engine.py',{'req','proof','declare','freeze_params','mission_task','mission','total_parts','family','potential_parts','name_task','value_of_name','bound_result'})
    checker=nodes('base_engine.py',{'Checker'})
    a=checker.index("        if r=='proof/inherited':");b=checker.index("        elif r=='proof/equal-ring':",a)
    checker=checker[:a]+checker[b:].replace("        elif r=='proof/equal-ring':","        if r=='proof/equal-ring':",1)
    files['base_engine.py']='from fractions import Fraction as F\nfrom . import base_objects as B,base_ring as P,mission as M,reasoning as R,residual_unified as U,program_kernel as K\nInvalid=K.Invalid\nREJECT=(Invalid,U.Unsupported,ValueError,TypeError,KeyError,IndexError,ArithmeticError,RecursionError)\n'+helpers+checker
    files['recursive_checker.py']='from . import base_engine as B,base_objects as O,base_ring as P,recursive_polynomial as G,square_objects as X\nInvalid=B.Invalid\n'+nodes('recursive_checker.py',{'attainment','inequality','plan_obj','plan_value','Checker'}).replace('class Checker(Parent.Checker):','class Checker(B.Checker):')
    for n in ('learned_dispatch.py','lean_engine.py'):
        files[n]=text(n)
    files['__init__.py']='"""V205 isolated B kernel; no specialist solver modules."""\n'
    for n,v in files.items():
        ast.parse(v);(DST/n).write_text(v)
    assert sorted(x.name for x in DST.glob('*.py'))==sorted(files)
    manifest={n:hashlib.sha256((DST/n).read_bytes()).hexdigest() for n in sorted(files)}
    (ROOT/'lean_image_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('lean modules',len(manifest),'parent modules',len(list(SRC.glob('*.py'))))
if __name__=='__main__':main()
