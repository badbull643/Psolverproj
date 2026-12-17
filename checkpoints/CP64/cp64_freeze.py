import ast,json,sys,shutil,secrets,random
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
from tranche62_generator import repeat
from tranche64_oracle import check
base=cr.read(Path('cp63-proof/input.json'));cfg=cr.read(Path('cp63-proof/config.json'))
pre=cr.read(Path('CP64_PRECOMMIT.json'))
assert cr.sha(cr.canonical(cr.source_inventory(cr.SOURCE)))==pre['source']
assert cr.sha(Path('cp63-proof/input.json').read_bytes())==pre['base_input_sha256']
assert cr.sha(Path('cp63-proof/config.json').read_bytes())==pre['base_config_sha256']
assert cr.sha(Path('v212_self_application/docs/CP64_PROTOCOL.md').read_bytes())==pre['protocol_sha256']
src=cr.read(Path('CP64_SOURCES.json'));oracle=cr.read(Path('CP64_ORACLE.json'))
seed=secrets.randbits(128);rng=random.Random(seed)
n=rng.randint(6,8);k=rng.randint(2,3);j=rng.randint(3,12);w=rng.randint(24,60)
rhs=(n-k)*w+j
body=f'{rhs}==({j}+({repeat(n)}-{repeat(k)}))'
def term(op,*a):return ['term',op,list(a)]
def const(x):return term('const',['int',x])
var=term('var',['str','x'])
BIN={ast.Add:'add',ast.Sub:'sub',ast.Mult:'mul',ast.Div:'div'}
def encode(n):
    if isinstance(n,ast.Constant) and type(n.value) is int:return const(n.value)
    if isinstance(n,ast.Name) and n.id=='x':return var
    if isinstance(n,ast.BinOp) and type(n.op) in BIN:return term(BIN[type(n.op)],encode(n.left),encode(n.right))
    if isinstance(n,ast.Compare) and len(n.ops)==1:
        l,r=encode(n.left),encode(n.comparators[0])
        if isinstance(n.ops[0],ast.Eq):return term('eq',l,r)
        if isinstance(n.ops[0],ast.GtE):return term('le',r,l)
    raise ValueError(ast.dump(n))
def task(role,expr,lo,hi):
    return dict(role=role,mission=dict(kind='evaluate',schema='psolver-v185',parameters={},term=term('exists',var,term('dom_integers',const(lo),const(hi)),encode(ast.parse(expr,mode='eval').body))))
tasks=base['tasks'][:3]+[task('validate',body,0,100)]+[task('transfer',s['expression'],-50,50) for s in src]
data=dict(base,tasks=tasks)
cr.save(Path('CP64_INPUT.json'),data)
cr.save(Path('CP64_DRAW.json'),dict(seed=seed,precommit_sha256=cr.sha(Path('CP64_PRECOMMIT.json').read_bytes()),sources_sha256=cr.sha(Path('CP64_SOURCES.json').read_bytes()),oracle_sha256=cr.sha(Path('CP64_ORACLE.json').read_bytes()),input_sha256=cr.sha(Path('CP64_INPUT.json').read_bytes()),validation=dict(check(body,0,100),claim_ordinal=3),input=data))
for name,pc in [('cp64-cp62',False),('cp64-cp63',True)]:
    p=Path(name);p.mkdir(exist_ok=False)
    cr.save(p/'input.json',data);cr.save(p/'config.json',dict(cfg,parameterized_proof_composition=pc))
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    assert cr.read(p/'FROZEN_MANIFEST.json')['identity']['source']==pre['source']
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+pre['source']+'\n')
    (p/'out').mkdir()
print(pre['source'],seed,body, [r['witnesses'][:5] for r in oracle])
