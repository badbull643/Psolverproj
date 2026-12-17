from pathlib import Path
def edit(name,pairs):
 p=Path(name);s=p.read_text()
 for old,new in pairs:
  if old not in s:raise Exception((name,old))
  s=s.replace(old,new)
 p.write_text(s)
edit('hypergraph_programs.py',[
 ('parameterized=False):','parameterized=False,proof_composition=False):'),
 ("        if len(ports)>MAX_PORTS:raise Invalid('gc port bound')","        if proof_composition:\n            pc_rows=pc_calls=()\n            if stage==1:\n                from . import proof_composition as PC\n                extras,pc_rows,pc_calls=PC.offer(a,m,hg,cat,parameter_interfaces,ports)\n                ports.extend(extras)\n            pc_stage=a.call('pc/stage',a.seq(*pc_rows),a.seq(*pc_calls))\n        if len(ports)>MAX_PORTS:raise Invalid('gc port bound')"),
 ("*((parameter_stage,) if parameterized else ()))","*((parameter_stage,) if parameterized else ()),*((pc_stage,) if proof_composition else ()))")])
edit('hypergraph_economics.py',[
 ('parameterized=False):','parameterized=False,proof_composition=False):'),
 ('capability_composition,parameterized)','capability_composition,parameterized,proof_composition)'),
 ('*((a.atom(True),) if parameterized else ()))','*((a.atom(True),) if parameterized else ()),*((a.atom(True),) if proof_composition else ()))'),
 ('parameterized=len(seed.args)==7','parameterized=len(seed.args)>=7;proof_composition=len(seed.args)==8'),
 # record explicit proof-contract recipe class for feedback economics.
 ("    code=recipe.args[0]\n    h=", "    code=recipe.args[0]\n    if code.op=='choice/pcall':code=code.args[2]\n    h=")])
edit('occurrence_interfaces.py',[
 ('parameterized=False):','parameterized=False,proof_composition=False):'),
 ('or parameterized and not capability_composition:','or parameterized and not capability_composition or proof_composition and not parameterized:'),
 ('capability_composition,parameterized)','capability_composition,parameterized,proof_composition)'),
 ('len(f.args[10].args) in (2,3,4,5)','len(f.args[10].args) in (2,3,4,5,6)'),
 ('range(len(f.args[10].args) if len(f.args[10].args)>=4 else 3)','range(min(5,len(f.args[10].args)) if len(f.args[10].args)>=4 else 3)'),
 ('len(f.args[10].args)!=5','len(f.args[10].args)<5'),
 ('def space(a,m,t,cat','def proof_composition_mode(f):\n    if not parameterized_mode(f) or len(f.args[10].args)!=6:return False\n    O.need(f.args[10].args[5],\'pc/stage\',2)\n    return True\n\ndef space(a,m,t,cat'),
 ('capability_composition_mode(f),parameterized_mode(f))','capability_composition_mode(f),parameterized_mode(f),proof_composition_mode(f))'),
 ('    w=go(code,0)','    if code.op==\'choice/pcall\':\n        from . import proof_composition as PC\n        code=PC.materialize(a,m,code)\n    w=go(code,0)'),
 ("def leaves(a,code):\n    if code.op", "def leaves(a,code):\n    if code.op=='choice/pcall':return leaves(a,code.args[2])\n    if code.op"),
 ('        code=recipe.args[0];ls=leaves(a,code)','        code=recipe.args[0]\n        if code.op==\'choice/pcall\':continue # only the named contract stage may rebind this call\n        ls=leaves(a,code)'),
 ('    for code,origin in transferred(a,m,f,cat):','    if proof_composition_mode(f):\n        for code in f.args[10].args[5].args[1].args:\n            add(code,None)\n            if len(rs)>=limit:break\n    for code,origin in transferred(a,m,f,cat):'),
 # remove accidental call on older frontiers (proof_composition_mode calls modes correctly)
 ('                if r is prior[x] and (p is x if p.op','                if r is prior[x] and (p is x if p.op') if False else ('def validate(a,m,t,cat,s,counts','def validate(a,m,t,cat,s,counts')])
edit('construction_learning.py',[
 ('parameterized=False):','parameterized=False,proof_composition=False):'),
 ('!=parameterized):','!=parameterized or OI.proof_composition_mode(e.args[3].args[1].args[1])!=proof_composition):'),
 ('self.parameterized=parameterized','self.parameterized=parameterized;self.proof_composition=proof_composition'),
 ('self.capability_composition,self.parameterized)','self.capability_composition,self.parameterized,self.proof_composition)'),
 ('capability_composition,parameterized)','capability_composition,parameterized,proof_composition)'),
 ("!=parameterized:raise Invalid('checkpoint occurrence mode')","!=parameterized or OI.proof_composition_mode(receipt.args[1])!=proof_composition:raise Invalid('checkpoint occurrence mode')"),
 ("        if e.op=='choice/hyper-program':","        if e.op=='choice/pcall':\n            from . import proof_composition as PC\n            return go(PC.materialize(a,m,e),depth+1)\n        if e.op=='choice/hyper-program':")])
for name in ('discovery.py','curriculum.py'):
 p=Path(name);s=p.read_text()
 import re
 s=re.sub(r"(self\.config|config)\.get\('parameterized_interfaces',False\)",r"\g<0>,\1.get('parameterized_proof_composition',False)",s)
 p.write_text(s)
edit('worker.py',[("'parameterized_interfaces'}","'parameterized_interfaces','parameterized_proof_composition'}"),("'parameterized_interfaces') if k in c","'parameterized_interfaces','parameterized_proof_composition') if k in c"),("    if c.get('parameterized_interfaces'","    if c.get('parameterized_proof_composition',False) and not c.get('parameterized_interfaces',False):raise Invalid('proof composition requires parameterized interfaces')\n    if c.get('parameterized_interfaces'")])
