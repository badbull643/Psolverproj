"""Reproduce the exposed CP46 positive control and export exact proof lineage."""
import json,sys,time
from pathlib import Path
from tranche46_controls import obtain,CONFIG as CFG,discard
from tranche42_controls import start,events
from psolve import base_objects as O,scoped_proof as C,terms as T
from psolve import construction_learning as CL,body_feedback as BF,goal_construction as GD,residual_unified as U

def finish(e):
    for _ in range(6000):
        if e.status!='searching':break
        e.expand()
    assert e.status=='certificate_candidate'
    assert C.replay(e.a,e.m,e.root_task,e.certificate)
    return e

e=obtain();a,m,t=e.a,e.m,e.root_task
for k in tuple(e.agenda.groups[t].jobs):
    j=e.agenda.jobs[k]
    if j.lane!='goal-revision':discard(e,j,'exposed isolate checked body revision')
finish(e)
assert events(e,'goal_revision_used')
space=e.goal_choices.revisions[t]
d=space.args[1];_,values,_=BF.parts(a,m,t,d)
use=next(u for u in e.goal_choices.used.values() if u.args[0].args[1] is d)
entry=next(z for z in e.choices.entries if z.op=='definition/choice-origin-single' and z.args[3] is use)
catalogue=e.choices.catalogue();CL.verify_catalogue(a,m,catalogue,64)
x=T.var('x');fresh=C.task(a,a.term(T.exists(x,T.integers(None,None),((x+4)*6)-5==73)))
payload=CL.execute(a,m,entry.args[1],fresh.args[0])
z=start(a,m,fresh,CFG);z.choices.inherit(catalogue)
p=next(j for j in z.agenda.jobs.values() if j.task is fresh and j.lane=='primitive')
for ent,proposal in z.choices.candidates(fresh):
    if ent is entry:
        assert proposal is payload and z.try_rule(p,'exists-intro',proposal.args,choice=ent);break
else:raise AssertionError('fresh proposal absent')
for k in tuple(z.agenda.groups[fresh].jobs):
    j=z.agenda.jobs[k]
    if j.lane!='choice':discard(z,j,'exposed isolate acquired choice')
finish(z);assert events(z,'construction_choice_used')
rows=dict(primary_discovery=False,source_task=O.show(t),partial_witnesses=[O.show(v) for v in values],
    revised_witness=O.show(use.args[0].args[2].args[1]),fresh_task=O.show(fresh),fresh_witness=O.show(payload.args[0]),
    acquired_executable=a.pack(entry),source_proof=a.pack(e.certificate),source_use=a.pack(use),revised_space=a.pack(space),
    fresh_proof=a.pack(z.certificate),fresh_use=events(z,'construction_choice_used')[0]['evidence'],
    fresh_origin_replayed=True,warning='Developer-authored exposed fixture and two incorrect seed choices; body feedback and acquired route isolated. Not sealed discovery or generalisation to new structural shapes.')
# Replay portable evidence in a new arena, with separately metered work.
b=O.Arena();n=U.Meter(10000000,time.monotonic()+30)
u=b.unpack(rows['source_use']);tt,_,pp=GD.use_parts(b,n,u)
assert pp is b.unpack(rows['source_proof']) and C.replay(b,n,tt,pp)
ent=b.unpack(rows['acquired_executable']);assert CL.single_origin(b,n,pp,u) is ent
f=b.unpack(rows['fresh_use']);offer,rec=f.args;fresh_task=rec.args[0]
pf=b.unpack(rows['fresh_proof']);assert rec.args[2] is pf and C.replay(b,n,fresh_task,pf)
assert offer.args[1] is ent and CL.execute(b,n,ent.args[1],fresh_task.args[0]) is pf.args[2]
rows.update(fresh_arena_replay_verified=True,fresh_arena_replay_paid=n.paid)
Path(sys.argv[1]).write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
print({k:rows[k] for k in ('partial_witnesses','revised_witness','fresh_witness')})
