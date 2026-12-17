"""CP48 exact source delta and static admission review versus published CP47."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'strict_source'/'psolve'
prior=json.loads((ROOT/'audit'/'STATIC_SOURCE_REVIEW_TRANCHE47.json').read_text())
old={r['file']:r['sha256'] for r in prior['files']}
rows={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(src.glob('*.py'))}
delta={k for k,v in rows.items() if old.get(k)!=v}
assert not set(old)-set(rows)
assert delta=={'durable_fragments.py','discovery.py','worker.py','construction_learning.py','curriculum.py'},delta
# Existing declared math and structural foundation byte-identical.
for key in ('elementary.py','proof_rules.py','scoped_proof.py','base_objects.py','operation_algebra.py','learned_dispatch.py','proof_transfer.py','body_feedback.py','task_runtime.py','completion_population.py'):
    assert rows[key]==old[key],key
allowed={Path(f).stem for f in rows}
std={'dataclasses','fractions','json','collections','time','ast','hashlib','operator','itertools','argparse','os','resource','pathlib','heapq'}
for f in src.glob('*.py'):
    tree=ast.parse(f.read_bytes())
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            assert all(x.name.split('.')[0] in std for x in n.names),f.name
        if isinstance(n,ast.ImportFrom):
            if n.level:
                assert set([n.module] if n.module else [x.name for x in n.names])<=allowed,f.name
            else:assert n.module.split('.')[0] in std,f.name
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
            assert n.func.id not in {'eval','exec','compile','__import__','getattr','setattr','globals','locals','input'},f.name
tree=ast.parse((src/'durable_fragments.py').read_bytes())
imports={x.name for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert imports=={'base_objects','proof_rules','goal_construction','proof_transfer','scoped_proof'},imports
calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term'}),calls
# Only existing explicit local proof interfaces and typed constructors touched.
ccalls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='Q'}
assert ccalls=={'at'},ccalls
assert {n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='PT'}=={'chain','peel','instantiate_chain'}
assert not any(isinstance(n,ast.Constant) and n.value=='term/eq' for n in ast.walk(tree))
print(json.dumps({'base_commit':'17a4be6d80493e107b8a238a6ad3238b2066e924','cp47_unchanged_modules':len(rows)-len(delta),'cp48_changed_modules':sorted(delta),'strict_delta':{k:{'sha256':rows[k],'cp47_sha256':old.get(k)} for k in sorted(delta)},'new_module_imports':sorted(imports),'explicit_local_proof_calls':sorted(ccalls),'denied_evaluator_calls_absent':True,'source_sha256':hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'files':[dict(file=k,sha256=v) for k,v in sorted(rows.items())],'limitations':'Static import/call/name and exact byte delta review, not a semantic or independent OS proof. Historical archive verification not run.'},indent=2))
