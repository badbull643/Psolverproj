import ast,json,sys,shutil,secrets,random
from pathlib import Path
sys.path.insert(0,'v212_self_application/engineering')
import candidate_readiness as cr
from tranche62_generator import repeat
from tranche64_oracle import check
base=cr.read(Path('cp63-proof/input.json'));cfg=cr.read(Path('cp63-proof/config.json'))
pre=cr.read(Path('CP65_PRECOMMIT.json'))
assert cr.sha(cr.canonical(cr.source_inventory(cr.SOURCE)))==pre['source']
assert cr.sha(Path('cp63-proof/input.json').read_bytes())==pre['base_input']
assert cr.sha(Path('cp63-proof/config.json').read_bytes())==pre['base_config']
assert cr.sha(Path('v212_self_application/docs/CP65_PROTOCOL.md').read_bytes())==pre['protocol']
src=cr.read(Path('CP65_SOURCES.json'))
seed=secrets.randbits(128);rng=random.Random(seed)
a=rng.randint(8,21);w=rng.randint(18,43);k=rng.randint(2,8);u=rng.randint(18,43)
train=[f'x+{a}=={w+a}', f'{k}*x=={k*u}']
n=rng.randint(6,8);k=rng.randint(2,3);j=rng.randint(3,12);w=rng.randint(24,60)
body=f'{(n-k)*w+j}==({j}+({repeat(n)}-{repeat(k)}))'
def term(op,*a):return ['term',op,list(a)]
def const(x):return term('const',['int',x])
var=term('var',['str','x'])
BIN={ast.Add:'add',ast.Sub:'sub',ast.Mult:'mul',ast.Div:'div'}
def encode(n):
    if isinstance(n,ast.Constant) and type(n.value) is int:return const(n.value)
    if isinstance(n,ast.Name) and n.id=='x':return var
    if isinstance(n,ast.BinOp) and type(n.op) in BIN:return term(BIN[type(n.op)],encode(n.left),encode(n.right))
    if isinstance(n,ast.Compare) and len(n.ops)==1 and isinstance(n.ops[0],ast.Eq):return term('eq',encode(n.left),encode(n.comparators[0]))
    raise ValueError(ast.dump(n))
def task(role,expr,lo,hi):
    return dict(role=role,mission=dict(kind='evaluate',schema='psolver-v185',parameters={},term=term('exists',var,term('dom_integers',const(lo),const(hi)),encode(ast.parse(expr,mode='eval').body))))
oracle=[dict(check(s['expression'],-50,50),claim_ordinal=i+6,family=s['family'],exercise=s['exercise']) for i,s in enumerate(src)]
assert all(r['truth']==s['expected'] for r,s in zip(oracle,src))
for i,s in enumerate(train):oracle.append(dict(check(s,0,100),claim_ordinal=i+3,family='new training'))
oracle.append(dict(check(body,0,100),claim_ordinal=5,family='fresh in-family validation'))
cr.save(Path('CP65_ORACLE.json'),oracle)
tasks=base['tasks'][:3]+[task('train',e,0,100) for e in train]+[task('validate',body,0,100)]+[task('transfer',s['expression'],-50,50) for s in src]
data=dict(base,tasks=tasks)
cr.save(Path('CP65_INPUT.json'),data)
cr.save(Path('CP65_DRAW.json'),dict(seed=seed,precommit_sha256=cr.sha(Path('CP65_PRECOMMIT.json').read_bytes()),sources_sha256=cr.sha(Path('CP65_SOURCES.json').read_bytes()),oracle_sha256=cr.sha(Path('CP65_ORACLE.json').read_bytes()),input_sha256=cr.sha(Path('CP65_INPUT.json').read_bytes()),input=data))
for name,learn in [('cp65-coldview',False),('cp65-learned',True),('cp65-cp63',None)]:
    p=Path(name);p.mkdir(exist_ok=False)
    if learn is None:
        cr.SOURCE=Path('cp64-cp63/stage/source').resolve();config=cfg
    else:config=dict(cfg,structural_views=True,learned_views=learn)
    cr.save(p/'input.json',data);cr.save(p/'config.json',config)
    cr.prepare(p/'stage',p/'input.json',p/'config.json','curriculum')
    shutil.copyfile(p/'stage'/'manifest.json',p/'FROZEN_MANIFEST.json')
    h=pre['baseline' if learn is None else 'source']
    assert cr.read(p/'FROZEN_MANIFEST.json')['identity']['source']==h
    (p/'freeze_commit.txt').write_text('Local source freeze, no remote commit.\n'+h+'\n')
    (p/'out').mkdir()
print(seed,train,body,oracle)
