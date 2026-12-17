"""Static source inventory only. Does not import or run the solver."""
import ast,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'strict_source/psolve'
allowed={'__init__','base_engine','base_objects','compositional_objects','grammar_budget',
         'mission','program_kernel','reasoning','residual_unified','structural_identity','terms','patterns',
         'elementary','proof_rules','syntax_growth','discovery','worker','programs',
         'contextual','curriculum','definition_growth','finite_map','induce_core','learned_dispatch','portfolio','program_learning','structural_runtime','structural_tasks',
         'task_runtime','proof_frontier','equivalence_graph','worklets','scoped_proof','context_space','support_tasks','alias_evidence','meta_policy','task_composition','curriculum_worker','acquisition_evidence','selective_activation','meta_portfolio','meta_economics','dependent_build','typed_repair','recursive_programs','information_tasks','representation_tasks','service_learning','class_matching','interface_reuse','construction','operation_algebra','reasoning_bridge','construction_policy','construction_economics','strategy_composition','strategy_episode','strategy_tasks','strategy_handoff','construction_learning','goal_construction','construction_composition','construction_revision','completion_tasks','completion_feedback','completion_population'}
std={'dataclasses','fractions','json','collections','time','ast','hashlib','operator','itertools',
     'argparse','os','resource','pathlib','heapq'}
deny={'scalar','evaluate_term','semantic_prepare','semantic_complete','finite','iterate','compile_term',
      'fast','factorize','polynomial','enumerate_domain','solve_legacy','legacy_verify','domain_values'}
seen={p.stem for p in root.glob('*.py')}
assert seen==allowed,(seen-allowed,allowed-seen)
rows=[]
for p in sorted(root.glob('*.py')):
    b=p.read_bytes();tree=ast.parse(b);imports=[];functions=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            for spec in n.names:
                base=spec.name.split('.')[0];assert base in std,(p.name,base)
                imports.append(spec.name)
        if isinstance(n,ast.ImportFrom):
            if n.level:
                for name in ([n.module] if n.module else [x.name for x in n.names]):
                    assert name in allowed,(p.name,name)
                imports.append('.'+(n.module or ','.join(x.name for x in n.names)))
            else:
                assert n.module.split('.')[0] in std,(p.name,n.module);imports.append(n.module)
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            assert n.name not in deny,(p.name,n.name)
            functions.append(n.name)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name):
            assert n.func.id not in {'eval','exec','compile','__import__','getattr','setattr','globals','locals','input'},(p.name,n.lineno,n.func.id)
    rows.append(dict(file=p.name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),imports=imports,functions=functions))
# Explicit, known mathematical admission surfaces; parse their tables without
# executing code. The rule names below are elementary only.
def lookup(file,n):
    tree=ast.parse((root/file).read_bytes())
    for s in tree.body:
        if isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id==n for t in s.targets):
            return ast.literal_eval(s.value)
    raise AssertionError(n)
signatures=lookup('elementary.py','SIGNATURES');heads=lookup('proof_rules.py','HEADS')
assert set(signatures)=={'add','sub','mul','div','eq','ne','lt','le','and','or','not'}
assert set(heads)=={'truth','and-intro','or-left','or-right','exists-intro','integer-member','elementary-replace'}
dispatch=(root/'learned_dispatch.py').read_text()
assert 'proof-local-prepare' in dispatch and 'self.primitives' not in dispatch and 'compile_rules' not in dispatch
assert not any((root/n).exists() for n in ('semantic.py','lean_engine.py','base_ring.py','compact.py','symbolic_fibre.py'))
# CP14: the repair producer may inspect syntax and call existing structural
# proof preparation, but may not even call the local elementary evaluator.
repair=ast.parse((root/'typed_repair.py').read_bytes())
repair_calls={n.func.attr for n in ast.walk(repair) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not repair_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),repair_calls

rec=ast.parse((root/'recursive_programs.py').read_bytes())
recursive_calls={n.func.attr for n in ast.walk(rec) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not recursive_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),recursive_calls
info=ast.parse((root/'information_tasks.py').read_bytes())
information_calls={n.func.attr for n in ast.walk(info) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not information_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),information_calls
rep=ast.parse((root/'representation_tasks.py').read_bytes())
representation_calls={n.func.attr for n in ast.walk(rep) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not representation_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),representation_calls
# CP20 structural service execution uses only B data and the existing
# scoped proof-request/return constructors; no mathematical helper surface.
service=ast.parse((root/'dependent_build.py').read_bytes())
service_imports={x.name for n in ast.walk(service) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert service_imports=={'base_objects','scoped_proof','service_learning','construction','operation_algebra','completion_tasks','completion_feedback','completion_population'},service_imports
service_scope_calls={n.func.attr for n in ast.walk(service) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}
assert service_scope_calls=={'task','validate_task','claim_task','goal_context','return_request','numeric_syntax'},service_scope_calls
service_calls={n.func.attr for n in ast.walk(service) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not service_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),service_calls
# CP24 structural naming may invoke only existing checked trace derivation.
assert {n.func.attr for n in ast.walk(service) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='SL'}=={'derive'}
# CP21 acquired service traces may only use structural dataflow induction,
# existing typed service contracts and the exact scoped return constructor.
trace=ast.parse((root/'service_learning.py').read_bytes())
trace_imports={x.name for n in ast.walk(trace) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert trace_imports=={'base_objects','dependent_build','scoped_proof','induce_core'},trace_imports
trace_scope_calls={n.func.attr for n in ast.walk(trace) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}
assert trace_scope_calls=={'return_request'},trace_scope_calls
trace_calls={n.func.attr for n in ast.walk(trace) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not trace_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),trace_calls
# CP22 class matching uses the existing equivalence graph and numeric-site
# scoped transport checker only. No new logical heads or host registry.
matching=ast.parse((root/'class_matching.py').read_bytes())
matching_imports={x.name for n in ast.walk(matching) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert matching_imports=={'base_objects','scoped_proof'},matching_imports
matching_scope_calls={n.func.attr for n in ast.walk(matching) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}
assert matching_scope_calls=={'empty','result_value','replay','task','numeric_syntax','checked_premises','proof'},matching_scope_calls
matching_calls={n.func.attr for n in ast.walk(matching) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not matching_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),matching_calls
# CP23 transfer is a coordinate map over checked proof-request graphs and
# checked reports only. No math statement evaluation, solver or new host.
interface=ast.parse((root/'interface_reuse.py').read_bytes())
interface_imports={x.name for n in ast.walk(interface) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert interface_imports=={'base_objects','information_tasks','representation_tasks','support_tasks'},interface_imports
interface_calls={n.func.attr for n in ast.walk(interface) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not interface_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),interface_calls
# Transfer implementation never calls the scenario closure or vector
# evaluator; direct source/target graph checking remains mandatory.
assert not interface_calls.intersection({'compute','vectors','plans','close_plan'}),interface_calls
# CP25 searches only structural program syntax; requests still use the
# existing typed executor and scoped proof-task validator.
construction=ast.parse((root/'construction.py').read_bytes())
construction_imports={x.name for n in ast.walk(construction) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert construction_imports=={'base_objects','dependent_build','scoped_proof','service_learning','operation_algebra','construction_policy','construction_economics'},construction_imports
construction_calls={n.func.attr for n in ast.walk(construction) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not construction_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),construction_calls
assert {n.func.attr for n in ast.walk(construction) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'validate_task','return_request'}
# CP26: only one-node B operations and data-defined checked service wiring.
algebra=ast.parse((root/'operation_algebra.py').read_bytes())
algebra_imports={x.name for n in ast.walk(algebra) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert algebra_imports=={'base_objects','dependent_build','service_learning','scoped_proof'},algebra_imports
algebra_calls={n.func.attr for n in ast.walk(algebra) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not algebra_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','value','to_term'}),algebra_calls
operation_specs=lookup('operation_algebra.py','SPECS')
assert set(operation_specs)=={'inspect','combine','collect','compare','separate','restrict','transform','reverse','abstract','group','cancel','count','reify','name','compose','repeat','checked-name','request','return-descriptor'}
# CP27 bridge may only consume checked structural evidence and construct
# typed goal demands. It cannot evaluate a term or add a proof head.
bridge=ast.parse((root/'reasoning_bridge.py').read_bytes())
bridge_imports={x.name for n in ast.walk(bridge) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert bridge_imports=={'base_objects','scoped_proof','information_tasks','representation_tasks','construction','dependent_build'}
bridge_calls={n.func.attr for n in ast.walk(bridge) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not bridge_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','value','to_term'}),bridge_calls
assert {n.func.attr for n in ast.walk(algebra) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'result_value','return_task','return_request'}
# CP28: structural planner self-application only; no term/value evaluator.
selfopt=ast.parse((root/'construction_policy.py').read_bytes())
selfopt_imports={x.name for n in ast.walk(selfopt) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert selfopt_imports=={'base_objects','construction','dependent_build','meta_policy','construction_economics','strategy_composition'},selfopt_imports
selfopt_calls={n.func.attr for n in ast.walk(selfopt) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not selfopt_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','value','to_term'}),selfopt_calls
# Compare exact inherited files (including V210 B objects) against F3.
old=root.parents[2]/'v211_full_structure'/'strict_source'/'psolve'
unchanged=[];modified=[]
for f in sorted(old.glob('*.py')):
    (unchanged if f.read_bytes()==(root/f.name).read_bytes() else modified).append(f.name)
assert modified==['curriculum.py','discovery.py','learned_dispatch.py','structural_runtime.py','syntax_growth.py','worker.py'],modified
econ=ast.parse((root/'construction_economics.py').read_bytes())
econ_imports={x.name for n in ast.walk(econ) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert econ_imports=={'base_objects','construction'},econ_imports
econ_calls={n.func.attr for n in ast.walk(econ) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not econ_calls.intersection({'fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term'}),econ_calls
# CP44 exact delta against CP43.
prior=json.loads((root.parents[1]/'audit'/'STATIC_SOURCE_REVIEW_TRANCHE43.json').read_text())
old={r['file']:r['sha256'] for r in prior['files']}
delta={r['file'] for r in rows if old.get(r['file'])!=r['sha256']}
assert delta=={'completion_population.py','dependent_build.py','discovery.py','service_learning.py','task_runtime.py','worker.py'},delta
completion=ast.parse((root/'completion_tasks.py').read_bytes())
assert {x.name for n in ast.walk(completion) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}=={'base_objects','dependent_build','scoped_proof'}
assert {n.func.attr for n in ast.walk(completion) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'checked_premises'}
completion_calls={n.func.attr for n in ast.walk(completion) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not completion_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),completion_calls
feedback=ast.parse((root/'completion_feedback.py').read_bytes())
assert {x.name for n in ast.walk(feedback) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}=={'base_objects','completion_tasks','dependent_build','scoped_proof','information_tasks','representation_tasks','construction','proof_rules'}
assert {n.func.attr for n in ast.walk(feedback) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'goal_context','parts','return_task','empty','claim_task','replay','proof'}
assert {n.attr for n in ast.walk(feedback) if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='Q'}=={'HEADS'}
feedback_calls={n.func.attr for n in ast.walk(feedback) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not feedback_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),feedback_calls
population=ast.parse((root/'completion_population.py').read_bytes())
assert {x.name for n in ast.walk(population) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}=={'base_objects','completion_tasks','completion_feedback','dependent_build','scoped_proof','information_tasks','representation_tasks'}
assert {n.func.attr for n in ast.walk(population) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'validate_task'}
population_calls={n.func.attr for n in ast.walk(population) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not population_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),population_calls
choice=ast.parse((root/'construction_learning.py').read_bytes())
choice_imports={n.module for n in ast.walk(choice) if isinstance(n,ast.ImportFrom) and n.level}
assert choice_imports=={'program_kernel',None},choice_imports
choice_calls={n.func.attr for n in ast.walk(choice) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not choice_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),choice_calls
assert {n.func.attr for n in ast.walk(choice) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='Q'}=={'replay'}

goal=ast.parse((root/'goal_construction.py').read_bytes())
goal_imports={n.module for n in ast.walk(goal) if isinstance(n,ast.ImportFrom) and n.level}
assert goal_imports=={'program_kernel',None},goal_imports
goal_calls={n.func.attr for n in ast.walk(goal) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not goal_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),goal_calls
# Elementary is accessed solely as an existing syntax signature table.
assert {n.attr for n in ast.walk(goal) if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='E'}=={'SIGNATURES'}
assert {n.func.attr for n in ast.walk(goal) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'empty','numeric_syntax','checked_premises','result_value','replay'}

composition=ast.parse((root/'construction_composition.py').read_bytes())
composition_imports={n.module for n in ast.walk(composition) if isinstance(n,ast.ImportFrom) and n.level}
assert composition_imports=={'program_kernel',None},composition_imports
composition_calls={n.func.attr for n in ast.walk(composition) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not composition_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),composition_calls
assert {n.func.attr for n in ast.walk(composition) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=='C'}=={'checked_premises','result_value','replay'}
revision=ast.parse((root/'construction_revision.py').read_bytes())
revision_calls={n.func.attr for n in ast.walk(revision) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not revision_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','value'}),revision_calls
assert {x.name for n in ast.walk(revision) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}=={'base_objects','dependent_build','goal_construction','information_tasks'}
strategy=ast.parse((root/'strategy_composition.py').read_bytes())
strategy_imports={n.module for n in ast.walk(strategy) if isinstance(n,ast.ImportFrom) and n.level}
assert strategy_imports=={'program_kernel',None},strategy_imports
strategy_calls={n.func.attr for n in ast.walk(strategy) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not strategy_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','replay'}),strategy_calls
episode=ast.parse((root/'strategy_episode.py').read_bytes())
episode_imports={n.module for n in ast.walk(episode) if isinstance(n,ast.ImportFrom) and n.level}
assert episode_imports=={'structural_runtime','program_kernel','residual_unified','discovery',None},episode_imports
episode_calls={n.func.attr for n in ast.walk(episode) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not episode_calls.intersection({'fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','replay'}),episode_calls
strategy_tasks=ast.parse((root/'strategy_tasks.py').read_bytes())
strategy_task_imports={n.module for n in ast.walk(strategy_tasks) if isinstance(n,ast.ImportFrom) and n.level}
assert strategy_task_imports=={'program_kernel',None},strategy_task_imports
strategy_task_calls={n.func.attr for n in ast.walk(strategy_tasks) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not strategy_task_calls.intersection({'fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','replay'}),strategy_task_calls
handoff=ast.parse((root/'strategy_handoff.py').read_bytes())
handoff_imports={x.name for n in ast.walk(handoff) if isinstance(n,ast.ImportFrom) and n.level and n.module is None for x in n.names}
assert handoff_imports=={'base_objects','construction','dependent_build','operation_algebra'},handoff_imports
handoff_calls={n.func.attr for n in ast.walk(handoff) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not handoff_calls.intersection({'fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','replay'}),handoff_calls
transport=ast.parse((root/'structural_runtime.py').read_bytes())
transport_imports={n.module for n in ast.walk(transport) if isinstance(n,ast.ImportFrom) and n.level}
assert transport_imports=={'base_objects','program_kernel'},transport_imports
transport_calls={n.func.attr for n in ast.walk(transport) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
assert not transport_calls.intersection({'step','fast','evaluate','scalar','vector','vector_eval','finite_bool','necessary_support','domain_values','solve','native','compile_term','to_term','replay'}),transport_calls
consumers={p.stem for p in root.glob('*.py') if p.stem!='structural_runtime' and '.pack_evidence(' in p.read_text()}
assert consumers=={'discovery','task_runtime','worklets','strategy_episode'},consumers
print(json.dumps(dict(cp30_transport_denied_evaluator_calls_absent=True,cp44_exact_changed_modules=sorted(delta),cp44_population_denied_evaluator_calls_absent=True,cp43_feedback_denied_evaluator_calls_absent=True,cp42_completion_denied_evaluator_calls_absent=True,cp41_revision_denied_evaluator_calls_absent=True,cp38_composition_denied_evaluator_calls_absent=True,cp37_goal_denied_evaluator_calls_absent=True,cp36_construction_denied_evaluator_calls_absent=True,cp34_handoff_denied_evaluator_calls_absent=True,cp33_strategy_tasks_denied_evaluator_calls_absent=True,cp32_strategy_episode_denied_evaluator_calls_absent=True,cp31_strategy_denied_evaluator_calls_absent=True,cp30_transport_consumers=sorted(consumers),construction_economics_denied_evaluator_calls_absent=True,inherited_byte_identical=unchanged,inherited_modified=modified,files=rows,host_registry=['proof-local-prepare'],mathematical_step_signatures=signatures,logical_heads=heads,typed_repair_denied_evaluator_calls_absent=True,recursive_programs_denied_evaluator_calls_absent=True,information_tasks_denied_evaluator_calls_absent=True,representation_tasks_denied_evaluator_calls_absent=True,service_learning_denied_evaluator_calls_absent=True,typed_service_denied_evaluator_calls_absent=True,class_matching_denied_evaluator_calls_absent=True,interface_reuse_denied_evaluator_calls_absent=True,construction_denied_evaluator_calls_absent=True,operation_algebra_denied_evaluator_calls_absent=True,reasoning_bridge_denied_evaluator_calls_absent=True,construction_policy_denied_evaluator_calls_absent=True,core_structural_operation_specs=operation_specs,
    limitations='Static inventory and denied-import/name checks only, not an independently proved semantic or OS isolation guarantee.'),indent=2))
