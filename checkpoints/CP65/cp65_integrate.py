from pathlib import Path
P=Path('v212_self_application/strict_source/psolve')
def edit(file,changes):
 p=P/file;s=p.read_text()
 for old,new in changes:
  n=s.count(old)
  if not n:raise RuntimeError((file,old))
  s=s.replace(old,new)
 p.write_text(s)
edit('hypergraph_interfaces.py',[
 ('def graph(a,m,t):','def graph(a,m,t,general=False):'),
 ("if len(identities.get(focus,()))<2:","if len(identities.get(focus,()))<(1 if general else 2):"),
 ('if len(vs)<2:continue','if len(vs)<2 and not general:continue'),
 ("return a.call('hyper/graph',t,","return a.call('sv/graph' if general else 'hyper/graph',t,")
])
edit('worker.py',[
 ("'parameterized_proof_composition'}","'parameterized_proof_composition','structural_views','learned_views'}"),
 ("'parameterized_proof_composition') if k in c","'parameterized_proof_composition','structural_views','learned_views') if k in c"),
 ("    if c.get('parameterized_proof_composition',False)", "    if c.get('learned_views',False) and not c.get('structural_views',False):raise Invalid('learned views require structural views')\n    if c.get('structural_views',False) and not c.get('parameterized_proof_composition',False):raise Invalid('structural views require full CP63 economics')\n    if c.get('parameterized_proof_composition',False)")
])
edit('occurrence_interfaces.py',[
 ("'choice/hyper-fold','choice/hyper-program'):return (code,)","'choice/hyper-fold','choice/hyper-program','choice/view'):return (code,)"),
 ("if code.op=='choice/pcall':continue #","if is_view(old):continue # view origins rebind only in the view stage\n        if code.op=='choice/pcall':continue #"),
 ("def economic_mode(f):","def is_view(f):\n    return len(f.args)==11 and f.args[4].op=='sv/graph'\n\ndef view_learning(f):\n    return is_view(f) and f.args[10].args[6].args[0].atom\n\ndef economic_mode(f):\n    if is_view(f):\n        st=f.args[10]\n        if st.op!='ec/stage' or len(st.args)!=7 or st.args[0].atom!=-1 or type(st.args[1].atom) is not bool or st.args[6].op!='sv/stage' or len(st.args[6].args)!=4 or type(st.args[6].args[0].atom) is not bool:raise Invalid('foreign view frontier')\n        return True,st.args[1].atom"),
 ("len(f.args[10].args)!=6:return False","len(f.args[10].args) not in (6,7):return False"),
 ("parameterized=False,proof_composition=False):","parameterized=False,proof_composition=False,views=False,view_learning=False):"),
 ("parameterized,proof_composition)\n    from . import hypergraph_interfaces", "parameterized,proof_composition,views,view_learning)\n    from . import hypergraph_interfaces"),
 ("parameterized,proof_composition)\n    if sp is None", "parameterized,proof_composition,views,view_learning)\n    if sp is None"),
 ("parameterized_mode(f),proof_composition_mode(f))","parameterized_mode(f),proof_composition_mode(f),is_view(f),view_learning(f))")
])
edit('hypergraph_economics.py',[
 ("parameterized=False,proof_composition=False):","parameterized=False,proof_composition=False,views=False,view_learning=False):"),
 ("    limits=PARAMETER_LIMITS", "    if stage==-1:\n        if not views or not proof_composition:raise Invalid('view mode')\n        from . import structural_views as SV\n        return SV.space(a,m,t,cat,view_learning,feedback)\n    limits=PARAMETER_LIMITS"),
 ("for phase in range(len(PARAMETER_LIMITS if parameterized else COMPOSE_LIMITS if capability_composition else LIMITS)):","for phase in range(-1 if views else 0,len(PARAMETER_LIMITS if parameterized else COMPOSE_LIMITS if capability_composition else LIMITS)):"),
 ("capability_composition,parameterized,proof_composition)\n        if sp", "capability_composition,parameterized,proof_composition,views,view_learning)\n        if sp"),
 ("*((a.atom(True),) if proof_composition else ()))","*((a.atom(True),) if proof_composition else ()),*((a.atom(True),a.atom(view_learning)) if views else ()))"),
 ("proof_composition=len(seed.args)==8","proof_composition=len(seed.args)>=8;views=len(seed.args)==10;view_learning=views and seed.args[9].atom"),
 ("capability_composition,parameterized,proof_composition)\n                if ns","capability_composition,parameterized,proof_composition,views,view_learning)\n                if ns"),
 ("if feedback or (proof_composition and recipe.args[0].op=='choice/pcall'):","if phase==-1 or feedback or (proof_composition and recipe.args[0].op=='choice/pcall'):")
])
edit('construction_learning.py',[
 ("        if e.op=='choice/hyper-program':","        if e.op=='choice/view':\n            from . import structural_views as SV\n            return SV.resolve(a,m,source,e)\n        if e.op=='choice/hyper-program':"),
 ("parameterized=False,proof_composition=False):","parameterized=False,proof_composition=False,views=False,view_learning=False):"),
 ("    for e in entries:\n        if e.op=='definition/choice-origin-occurrence'", "    for e in entries:\n        if e.op=='definition/choice-origin-occurrence':\n            f=e.args[3].args[1].args[1]\n            if OI.is_view(f) and (not views or OI.view_learning(f)!=view_learning):raise Invalid('foreign structural view origin mode')\n        if e.op=='definition/choice-origin-occurrence'"),
 ("self.proof_composition=proof_composition","self.proof_composition=proof_composition;self.views=views;self.view_learning=view_learning"),
 ("self.parameterized,self.proof_composition)","self.parameterized,self.proof_composition,self.views,self.view_learning)"),
 ("            r,program,p,q=e.args\n            if g is", "            r,program,p,q=e.args\n            if e.op=='definition/choice-origin-occurrence':\n                from . import occurrence_interfaces as OI\n                if OI.is_view(q.args[1].args[1]):continue # view learning only competes through exact view stage\n            if g is"),
 ("parameterized,proof_composition)\n        if wire","parameterized,proof_composition,views,view_learning)\n        if wire"),
 ("parameterized,proof_composition)\n        if not graph","parameterized,proof_composition,views,view_learning)\n        if not graph"),
 ("                if OI.mode(receipt.args[1])", "                if OI.is_view(receipt.args[1]) and (not views or OI.view_learning(receipt.args[1])!=view_learning):raise Invalid('checkpoint structural view mode')\n                if OI.mode(receipt.args[1])")
])
for file in ('discovery.py','curriculum.py'):
 p=P/file;s=p.read_text()
 for prefix in ('config','self.config'):
  old=prefix+".get('parameterized_proof_composition',False))"
  # ensure only exact end, avoid replacing substring of self.config while handling config
  import re
  s=re.sub(r'(?<![.\w])'+re.escape(old),prefix+".get('parameterized_proof_composition',False),"+prefix+".get('structural_views',False),"+prefix+".get('learned_views',False))",s)
 p.write_text(s)
