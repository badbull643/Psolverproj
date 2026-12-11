import json,hashlib,random
from pathlib import Path
R=Path(__file__).resolve().parent
# Authored, intentionally composition-rich, not blind. No oracle answers in protocol.
def task(id,lo,hi,kinds,gens,offs,starts):
 return dict(id=id,stations=[dict(kind=k,moves=g,start=s,lo=lo+o,hi=hi+o) for k,g,o,s in zip(kinds,gens,offs,starts)],links=[[0,1,offs[1]-offs[0]],[1,2,offs[2]-offs[1]]])
tasks=[task('J1',6,20,['add']*3,[[9,10],[5,6],[7,13]],[0,0,-1],[1,2,3]),task('J2',5,18,['add']*3,[[6,13],[3,8],[4,7]],[0,1,-2],[4,4,4]),task('J3',5,18,['add','xor','add'],[[9,11],[5,7,18],[3,4]],[0,-2,-1],[6,6,4]),task('J4',7,20,['xor','add','xor'],[[8,21,27],[7,11],[12,14,16]],[0,1,4],[1,3,4]),task('J5',10,24,['add','add','xor'],[[4,8],[6,10],[3,5,16]],[0,1,0],[0,0,2])]
# J5: A even, B even, B=A+1 impossible. Third station is irrelevant.
arms=['A','B','C','D']; schedule=[]; r=random.Random(42001)
for t in tasks:
 a=arms[:];r.shuffle(a)
 for arm in a:schedule.append(dict(task=t['id'],arm=arm,seed=42000+int(t['id'][1:])))
p=dict(version='argument-v4-1',budget=8,temperature=1.0,heuristic_weight=1.5,expected_gguf='2bada8a7450677000f678be90653b85d364de7db25eb5ea54136ada5f3933730',tasks=tasks,schedule=schedule,primary='B versus C on complete tasks; D versus matched stochastic model-free H; S and X stronger reference baselines',arms={'A':'deferred blind plan, eight actions','B':'online receipts, no mathematical mask','C':'online receipts, dominance mask and forced bypass','D':'C plus heuristic bias','S':'same eligible actions and heuristic, greedy without model','U':'uniform eligible actions without model','H':'D policy with zero model logits, matched seeds and heuristic weight','X':'direct dynamic programming and intersection, independent baseline'})
f=R/'protocol.json';f.write_text(json.dumps(p,indent=2)+'\n');(R/'PROTOCOL.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  protocol.json\n')
