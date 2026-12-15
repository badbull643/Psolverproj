"""Audit observed capability records and append-only promoted origins."""
import time,json
from pathlib import Path
from psolve import mission as M,mission_engine as E,construct_unified as C,residual_unified as U,open_growth as O,growth as G
from score import construction
ROOT=Path(__file__).resolve().parents[1]
def main():
 cat=E.read(ROOT/'prior_knowledge.json');obs=[];promoted=0;checks=0;known_paid=0
 for j in E.read(ROOT/'training/jobs.json'):
  d=M.normalize(E.read(ROOT/j['input']));p=ROOT/'training/results'/j['id'];tr=E.read(p/'transition.json');new=E.read(p/'catalogue.json');rs=[]
  assert G.digest(cat)==tr['before'] and G.digest(new)==tr['after'] and new['entries'][:len(cat['entries'])]==cat['entries']
  for route in E.CAPABILITIES[d['kind']]:
   r=E.read(p/(route+'.json'));rs.append(r);known_paid+=r.get('total_paid',0)
   obs.append(dict(route=route,features=E.features(d),verified=int(r.get('verified',False)),elapsed=r['wall']))
   if r.get('verified'):
    if d['kind']=='construct':construction(d,r);C.verify(d,r['certificate'])
    elif route=='residual':assert E.norm(U.verify(d,r['certificate'],time.monotonic()+15))==r['answer']
    else:assert E.replay_old(d,r['legacy'],time.monotonic()+15)
    checks+=1
  fresh=new['entries'][len(cat['entries']):];assert [q['name'] for q in fresh]==tr['added'];O.validate_catalogue(new)
  if fresh:
   r=min([r for r in rs if r['status']=='certified_construction'],key=lambda r:r['paid'])
   ty,*_=C.context(d);possible=set()
   for u in G.walk_expr(G.decode_data(r['certificate']['program'])):
    if u[0] not in ('op','call'):continue
    ids=[]
    def abstract(x):
     if x[0]=='arg':
      if x[1] not in ids:ids.append(x[1])
      return ('arg',ids.index(x[1]))
     return x if x[0]=='const' else (x[0],x[1],*(abstract(a) for a in x[2:]))
    body=abstract(u);possible.add(G.canon((tuple(ty[i] for i in ids),body)))
   assert all(G.canon((x['inputs'],x['body'])) in possible for x in fresh)
  promoted+=len(fresh);known_paid+=tr['promotion_paid'];cat=new
  print(j['id'],'checked',flush=True)
 assert cat==E.read(ROOT/'knowledge.json')
 assert obs==E.read(ROOT/'policy.json')['observations']
 assert known_paid==E.read(ROOT/'training/summary.json')['known_paid']
 print('Training observations',len(obs),'verified',checks,'new definitions',promoted,'known paid',known_paid)
if __name__=='__main__':main()
