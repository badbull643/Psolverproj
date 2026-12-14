"""Classify every zip node of the archive tree and produce plan.json: one group per save point, in date order.

Roles
  SP       save point content (a checkpoint): kept complete in versions/<label>/
  SPM      a master from V77 on: its V<n>/ folder is the content; other files are handover files
  W        wrapper (continuation, bundle, V64-V76 master): adds only files not already present, in versions/<label>/handover/
  WOWN     stand-alone handover save point (V25 master handover, V63 updated master): new files in versions/<label>/
  FINAL    the new-chat master: docs/, engines/, olympiad/, versions/V103_handover/
  PKG      any other nested zip (Qwen kits, blind-grading packs, result packs): unpacked in place, at its earliest parent
"""
import json, re

T = json.load(open('tree.json')); N = T['nodes']
name_of = {k: n['name'] for k, n in N.items()}
maxt = {k: max([m['mtime'] for m in n['members']] or ['']) for k, n in N.items()}

EARLY = [  # name fragment -> label, in date order (before the main V series)
    ('Quantitative_Interface_Research_Savepoint', 'N01_quantitative_interface_research'),
    ('Quantitative_Interface_Proof_Audit', 'N02_proof_audit'),
    ('Quantitative_Interface_Quadratic_Deficit', 'N03_quadratic_deficit'),
    ('Quantitative_Interface_Exact_Five_Message', 'N04_exact_five_message'),
    ('Quantitative_Interface_Sharp_Pattern', 'N05_sharp_pattern'),
    ('Quantitative_Interface_Structural_Obstruction', 'N06_structural_obstruction'),
    ('Obstruction_to_Definition', 'N07_obstruction_to_definition'),
    ('Obstruction_Guided_Vocabulary', 'N08_obstruction_guided_vocabulary'),
    ('Integer_Discovery', 'N09_integer_discovery'),
    ('Directed_Schema', 'N10_directed_schema'),
    ('Unified_Reasoning_Pilot', 'N11_unified_reasoning_pilot'),
    ('Loop_B_Checkpoint', 'N12_loop_b'),
    ('Constructive_Feedback_V2', 'V002'), ('V2_Results_Checkpoint', 'V002_results'),
    ('Decoding_V3_Checkpoint', 'V003'), ('V3_Results_Checkpoint', 'V003_results'),
    ('Argument_V4_Checkpoint', 'V004'), ('V4_Results_Checkpoint', 'V004_results'),
    ('Concept_V5_Checkpoint', 'V005'), ('V5_Results_Checkpoint', 'V005_results'),
    ('Lazy_V6_Checkpoint', 'V006'), ('Ambiguity_V7_Checkpoint', 'V007'), ('V7_Results_Checkpoint', 'V007_results'),
]

def lab(v, suffix=''):
    m = re.match(r'(\d+)([ab]?)$', v); return f"V{int(m.group(1)):03d}{m.group(2)}{suffix}"

def classify(nm):
    if nm == 'NewChat_Master': return 'FINAL', 'V103_handover'
    if nm == 'original_master': return 'WOWN', 'V025_master_handover'
    if nm == 'V7_original': return 'SP', 'V007_results'   # first shipped as checkpoints/..._V7_Results_Checkpoint.zip in the V8 bundle
    if nm == 'Shape_of_a_Problem_V63_Updated_Master': return 'WOWN', 'V063_master'
    for frag, l in EARLY:
        if frag in nm: return 'SP', l
    if nm == 'Shape_of_a_Problem_V25_Human_Pilot_Facilitator_Kit': return 'SP', 'V025_human_pilot_kit'
    if nm == 'Shape_of_a_Problem_V63_Addendum': return 'SP', 'V063_addendum'
    if nm == 'Shape_of_a_Problem_Tensor_Geometry_Study': return 'SP', 'V076_tensor_geometry'
    if nm == 'Shape_of_a_Problem_V76_Tensor_Geometry_Master': return 'W', 'V076_tensor_geometry'
    if nm == 'V51_Blind_Grading_Checkpoint': return 'SP', 'V051_blind_grading'
    m = re.match(r'Shape_V(\d+)_(Results|Proof)_(Checkpoint|Continuation)$', nm)
    if m: return ('SP' if m.group(3) == 'Checkpoint' else 'W'), lab(m.group(1), '_' + m.group(2).lower())
    m = re.match(r'Shape_of_a_Problem_Continuation_V(\d+)_Bundle$', nm)
    if m: return 'W', lab(m.group(1))
    m = re.match(r'Shape_of_a_Problem_\w+?_V(\d+)_Checkpoint(\(1\))?$', nm)   # V8-V25 named checkpoints
    if m: return 'SP', lab(m.group(1))
    m = re.match(r'Shape_of_a_Problem_V(\d+[ab]?)_(Checkpoint|Continuation|Master)$', nm)
    if m:
        v, kind = m.group(1), m.group(2)
        if kind == 'Checkpoint': return 'SP', lab(v)
        if kind == 'Master' and int(re.match(r'\d+', v).group()) >= 77: return 'SPM', lab(v)
        return 'W', lab(v)
    return 'PKG', None

role, label = {}, {}
for k in N:
    role[k], label[k] = classify(name_of[k])

# earliest parent (by date) for packages
def earliest_parent(k):
    ps = [(maxt[p], p, path) for p, path in N[k]['parents'] if p]
    return min(ps)
pkg_home = {k: earliest_parent(k)[1:] for k in N if role[k] == 'PKG'}

groups = {}
for k in N:
    if role[k] == 'PKG': continue
    g = groups.setdefault(label[k], dict(label=label[k], nodes=[], time=''))
    g['nodes'].append(k); g['time'] = max(g['time'], maxt[k])
# within a group: content first, then wrappers
rank = {'SP': 0, 'SPM': 0, 'WOWN': 1, 'FINAL': 1, 'W': 2}
for g in groups.values(): g['nodes'].sort(key=lambda k: (rank[role[k]], maxt[k]))
order = sorted(groups.values(), key=lambda g: g['time'])
json.dump(dict(order=order, role=role, label=label, pkg_home=pkg_home), open('plan.json', 'w'), indent=0)
for g in order:
    print(g['time'][5:16], f"{g['label']:30s}", ' + '.join(f"{role[k]}:{name_of[k].replace('Shape_of_a_Problem_', '')[:34]}" for k in g['nodes']))
print(len(order), 'commits;', sum(1 for r in role.values() if r == 'PKG'), 'packages:')
for k, (p, path) in pkg_home.items(): print('   ', name_of[k], '->', label[p], path)
