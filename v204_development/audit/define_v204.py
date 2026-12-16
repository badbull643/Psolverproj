"""Author declarative capability clauses; runtime reads generated data only."""
import json
from pathlib import Path
rows=[]
def rule(name,head,premises,result):
    rows.append(dict(name=name,head=head,premises=premises,result=result))
def host(name,args,out):return ['host',name,args,out]
def request(task,value,proof):return ['request',task,value,proof]
def p(op,*xs):return ['proof','$task',['proof/'+op,*xs]]
# Preexisting host adapters deliberately opaque; preserve them for regression.
# Three actual generic proof constructors now pure B rules: equal, name, delegate.
rule('evaluate-nonreal',['task/evaluate','$x','$params'],[host('real-carrier',['$task'],False),host('old-evaluate',['$task'],'$w')],'$w')
rule('evaluate-real-strategy',['task/evaluate','$x','$params'],[host('real-carrier',['$task'],True),host('strategy-evaluate',['$task'],'$w')],'$w')
rule('evaluate-real-agenda',['task/evaluate','$x','$params'],[host('real-carrier',['$task'],True),host('shared-real-agenda',['$task'],'$w')],'$w')
for name,kind,arity,op in [
 ('legacy-evaluate','evaluate',2,'inherited'),('legacy-construct','construct',1,'inherited'),
 ('ring-normalize','reduce',2,'ring_normal'),('compose','reduce',2,'compose'),('telescope','reduce',2,'telescope'),
 ('combine-subpotentials','potential',3,'combine'),('synthesize-difference','potential',3,'synth'),
 ('strategy-valid','strategy-valid',1,'strategy_valid'),('elementary-rewrite','rewrite',2,'rewrite'),
 ('execute-strategy','strategy-run',2,'run_strategy'),('finish-literal','finish',1,'finish_literal'),
 ('finish-ring','finish',1,'finish_ring'),('finish-compose','finish',1,'finish_compose'),
 ('necessary-interval','necessary-interval',3,'interval'),('restrict-carrier','restrict-carrier',3,'restrict'),('refine-carriers','refine-carriers',1,'refine')]:
    rule(name,['task/'+kind,*['$a'+str(i) for i in range(arity)]],[host(op,['$task'],'$w')],'$w')
rule('ring-equality',['task/equal','$l','$r','$s'],[],p('equal-ring'))
rule('name',['task/name',['claim','$child','$expected']],[request('$child','$expected','$w')],p('name','$w'))
rule('delegate',['task/subtask','$child'],[request('$child','$out','$w')],p('subtask','$w'))
# Generic B root injection (the host V191 agenda only schedules a task).
rule('compose-recursive-evaluation',['task/dispatch-root','$root'],[
    request(['task/attained-extremum','$root'],'$v','$w')],p('dispatch-root',['proof','$root',['proof/recursive-evaluate','$w']]))
rule('compose-attainment',['task/attained-extremum','$root'],[
    host('point-candidates',['$root'],'$point'),
    request(['task/nonnegative','$root','$point'],'$out','$child')],p('recursive-attained','$child'))
rule('compose-cone',['task/nonnegative','$root','$point'],[
    host('ordered-context',['$root','$point'],'$ctx'),
    host('generator-combinations',[],'$plan'),
    host('coefficient-obligations',['$ctx','$plan'],'$coeff'),
    request('$coeff','$weights','$fit'),
    host('residual-obligation',['$ctx','$plan','$coeff','$weights'],'$residual'),
    request('$residual','$truth','$child')],p('recursive-cone','$plan','$fit','$child'))
rule('coefficient-fit',['task/nonnegative-linear','$cols','$rhs','$ids'],[
    host('linear-candidates',['$task'],'$weights')],p('nonnegative-linear','$weights'))
rule('square-leading',['task/square-leading','$p','$scope'],[],p('square-leading'))
rule('square-zero',['task/square-decompose','$p','$scope'],[
    host('ring-zero',['$p','$scope'],True)],p('square-zero'))
rule('compose-square',['task/square-decompose','$p','$scope'],[
    request(['task/square-leading','$p','$scope'],True,'$leading'),
    host('square-candidates',['$p','$scope'],['candidate/square','$c','$sq','$rest']),
    host('identity-obligation',['$p','$c','$sq','$rest','$scope'],'$identity'),
    request('$identity',True,'$eq'),
    request(['task/square-decompose','$rest','$scope'],True,'$child')],p('square-step','$child','$eq'))
# One interchangeable proposal-only constructor, actual V197 learned scheme application.
rule('compose-mined-square',['task/square-decompose','$p','$scope'],[
    request(['task/square-leading','$p','$scope'],True,'$leading'),
    host('square-candidates',['$p','$scope'],['candidate/square','$c','$sq','$rest']),
    host('identity-obligation',['$p','$c','$sq','$rest','$scope'],'$identity'),
    request('$identity',True,'$eq'),
    request(['task/square-decompose','$rest','$scope'],True,'$child'),
    host('mined-wrapper',['$task','$child','$eq'],'$w')],'$w')
Path('capabilities_v204.json').write_text(json.dumps(rows,indent=2)+'\n')
