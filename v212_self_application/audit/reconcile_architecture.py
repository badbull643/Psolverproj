"""CP19 read-only architecture reconciliation; never executes archived source.
Metadata triage is not a semantic review. All IDs refer to CP1's frozen indexes.
"""
import ast
import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIVE = HERE.parent / 'strict_source' / 'psolve'
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda f: json.loads((HERE / f).read_text())
origins = []
for file in sorted(HERE.glob('TRANCHE*_ORIGINS.json')):
    for row in json.loads(file.read_text()):
        b = subprocess.check_output(['git','cat-file','blob',row['git_blob']], cwd=ROOT)
        assert sha(b) == row['sha256'], (file.name, row['source'])
        origins.append((file.name, row['git_blob']))
hist = read('historical_symbols.json')
categories = {
    'objects_and_runtime': r'object|arena|dispatch|runtime|task|continuation|worklet|agenda|identity',
    'proof_and_contract': r'proof|certif|contract|obligation|guard|lemma|return|scope',
    'grammar_and_programs': r'grammar|syntax|defin|induc|program|repair|verb|abstract|nam[eing]',
    'information_and_equivalence': r'equiv|egraph|residual|support|information|avoid|necess|represent|quotient|interaction',
    'self_application_and_resources': r'policy|meta|portfolio|schedul|budget|curricul|population|cost|meter|region|transfer',
    'mathematical_admission_review': r'finite|semantic|polynomial|factor|symmetry|optim|domains?|count|solver|arithmet',
}
hits = {k: [] for k in categories}
for digest, row in sorted(hist.items()):
    # Include archive paths, symbols and imports, not source bodies.
    content = json.dumps(row, sort_keys=True).lower()
    for key, pattern in categories.items():
        if re.search(pattern, content):
            hits[key].append(digest)
modules = {}
for file in sorted(LIVE.glob('*.py')):
    b = file.read_bytes()
    tree = ast.parse(b)
    deps = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level:
            deps.update([node.module] if node.module else [a.name for a in node.names])
    symbols = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            symbols.append([node.name, node.lineno, node.end_lineno])
            if isinstance(node, ast.ClassDef):
                symbols.extend([node.name+'.'+m.name,m.lineno,m.end_lineno] for m in node.body if isinstance(m, ast.FunctionDef))
    modules[file.stem] = dict(sha256=sha(b), lines=len(b.splitlines()), imports=sorted(deps), symbols=symbols)
def reachable(entry):
    pending = [entry]
    seen = set()
    while pending:
        name = pending.pop()
        if name not in seen:
            seen.add(name)
            pending.extend(modules[name]['imports'])
    return sorted(seen)
literal = ROOT / 'v210_foundation_audit/literal_source/psolve'
identical = sorted(p.name for p in literal.glob('*.py') if (LIVE/p.name).exists() and p.read_bytes() == (LIVE/p.name).read_bytes())
frozen = read('STATIC_SOURCE_REVIEW_TRANCHE18.json')
# Compare the complete existing admission audit, not just a selected hash.
current = json.loads(subprocess.check_output(['python',str(HERE/'static_audit.py')]))
assert current == frozen
covered = set().union(*map(set,hits.values()))
result = dict(basis='CP1 frozen index; CP18 frozen strict source; metadata categories overlap; reachability is static, not execution',
    prior_inventory=read('inventory_summary.json'), checked_provenance_rows=len(origins),
    historical_source_records=len(hist), metadata_triage={k:len(v) for k,v in hits.items()},
    metadata_unclassified=len(hist)-len(covered), strict_modules=len(modules),
    worker_reachable=reachable('worker'), curriculum_reachable=reachable('curriculum_worker'),
    exact_v210_literal_modules=identical, strict_static_audit_unchanged=True,
    modules={k:{field:v[field] for field in ('sha256','lines','imports')} for k,v in modules.items()})
if __name__ == '__main__':
    import sys
    if '--full' in sys.argv:
        result['category_source_ids'] = hits
        result['modules'] = modules
    print(json.dumps(result,indent=2,sort_keys=True))
