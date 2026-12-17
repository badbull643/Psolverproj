from pathlib import Path
def edit(name, pairs):
    p=Path(name);s=p.read_text()
    for old,new in pairs:
        if old not in s:raise Exception((name,old))
        s=s.replace(old,new)
    p.write_text(s)
edit('hypergraph_programs.py',[
("elif p.op=='gp/invoke':","elif p.op=='gp/bind':\n            from . import parameterized_interfaces as PI\n            body,kind=PI.check_binding(a,m,hg,p,run,depth)\n            children=(run(body,depth+1),);result=children[0].args[1];detail=p.args[0]\n            if (result.kind=='tuple')!=(kind=='set'):raise Invalid('pi invocation output contract')\n        elif p.op=='gp/invoke':"),
("if q.op=='gp/invoke':","if q.op=='gp/bind':\n                from . import parameterized_interfaces as PI\n                body,_=PI.materialize(a,m,q);check(body,d+1);return\n            if q.op=='gp/invoke':"),
("capability_composition=False):","capability_composition=False,parameterized=False):"),
("if stage==1:measurements,trace,trials=CC.compose(a,m,hg,cat,acquired)\n                else:measurements,trace=EC.measurements(a,m,hg,cat,max(0,stage-1),acquired);trials=()",
"interfaces=bindings=trials=()\n                if parameterized and stage==1:\n                    from . import parameterized_interfaces as PI\n                    measurements,trace,interfaces,bindings=PI.measurements(a,m,hg,cat)\n                elif stage==(2 if parameterized else 1):measurements,trace,trials=CC.compose(a,m,hg,cat,acquired)\n                else:measurements,trace=EC.measurements(a,m,hg,cat,max(0,stage-(2 if parameterized else 1)),acquired)\n                if parameterized:parameter_stage=a.call('pi/stage',a.seq(*interfaces),a.seq(*bindings))"),
("*((composed,) if capability_composition else ()))","*((composed,) if capability_composition else ()),*((parameter_stage,) if parameterized else ()))")])
edit('hypergraph_composition.py',[("if p.op=='gp/invoke':","if p.op=='gp/bind':return (p.args[2],)\n    if p.op=='gp/invoke':"),("('gp_','hc_')","('gp_','hc_','pi_')")])
edit('hypergraph_capabilities.py',[
("if q.op=='gp/invoke':","if q.op=='gp/bind':\n            from . import parameterized_interfaces as PI\n            body,_=PI.materialize(a,m,q);return visit(body,d+1)\n        if q.op=='gp/invoke':"),
("if p.op=='gp/invoke':","if p.op=='gp/bind':\n        from . import parameterized_interfaces as PI\n        body,_=PI.materialize(a,m,p);return expand(a,m,body)\n    if p.op=='gp/invoke':"),
("q.op=='gp/invoke' for q","q.op in ('gp/invoke','gp/bind') for q")])
edit('capability_composition.py',[("len(f.args[10].args)==4","len(f.args[10].args)>=4")])
edit('hypergraph_economics.py',[
("COMPOSE_LIMITS=(48,64,96,192)","COMPOSE_LIMITS=(48,64,96,192)\nPARAMETER_LIMITS=(48,64,64,96,192)"),
("capability_composition=False):","capability_composition=False,parameterized=False):"),
("COMPOSE_LIMITS if capability_composition else LIMITS","PARAMETER_LIMITS if parameterized else COMPOSE_LIMITS if capability_composition else LIMITS"),
("feedback,capabilities,capability_composition)","feedback,capabilities,capability_composition,parameterized)"),
("*((a.atom(True),) if capability_composition else ()))","*((a.atom(True),) if capability_composition else ()),*((a.atom(True),) if parameterized else ()))"),
("capability_composition=len(seed.args)==6","capability_composition=len(seed.args)>=6;parameterized=len(seed.args)==7")])
edit('occurrence_interfaces.py',[
("(2,3,4) and f.args[10].args[0].atom in ((0,1,2,3) if len(f.args[10].args)==4 else (0,1,2))","(2,3,4,5) and f.args[10].args[0].atom in range(len(f.args[10].args) if len(f.args[10].args)>=4 else 3)"),
("len(f.args[10].args)!=4","len(f.args[10].args)<4"),
("def space(a,m,t,cat","def parameterized_mode(f):\n    if not capability_composition_mode(f) or len(f.args[10].args)!=5:return False\n    O.need(f.args[10].args[4],'pi/stage',2)\n    return True\n\ndef space(a,m,t,cat"),
("capability_composition=False):","capability_composition=False,parameterized=False):"),
("or capability_composition and not capabilities:","or capability_composition and not capabilities or parameterized and not capability_composition:"),
("feedback,capabilities,capability_composition)","feedback,capabilities,capability_composition,parameterized)"),
("capability_mode(f),capability_composition_mode(f))","capability_mode(f),capability_composition_mode(f),parameterized_mode(f))")])
edit('construction_learning.py',[
("capability_composition=False):","capability_composition=False,parameterized=False):"),
("!=capability_composition):","!=capability_composition or OI.parameterized_mode(e.args[3].args[1].args[1])!=parameterized):"),
("self.capability_composition=capability_composition","self.capability_composition=capability_composition;self.parameterized=parameterized"),
("self.capabilities,self.capability_composition)","self.capabilities,self.capability_composition,self.parameterized)"),
("feedback,capabilities,capability_composition)","feedback,capabilities,capability_composition,parameterized)"),
("!=capability_composition:raise Invalid('checkpoint occurrence mode')","!=capability_composition or OI.parameterized_mode(receipt.args[1])!=parameterized:raise Invalid('checkpoint occurrence mode')")])
for name in ('discovery.py','curriculum.py'):
    p=Path(name);s=p.read_text()
    import re
    s=re.sub(r"(self\.config|config)\.get\('capability_composition',False\)",r"\g<0>,\1.get('parameterized_interfaces',False)",s)
    p.write_text(s)
edit('worker.py',[("'capability_composition','proof_progress_purchases'","'capability_composition','proof_progress_purchases','parameterized_interfaces'"),("    if c.get('capability_composition'","    if c.get('parameterized_interfaces',False) and not c.get('capability_composition',False):raise Invalid('parameterized interfaces require named composition')\n    if c.get('capability_composition'")])
# do not change old scheduler family wire formats; param mode has scheduler disabled
