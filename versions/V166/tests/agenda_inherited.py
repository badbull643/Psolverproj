"""Unchanged V124 fixed controls with V128 library and opt-in V129 planner."""
from pathlib import Path
import json
from psolve import synthesis as Y,lemmas as L,equivalence as E,definitions as D,procedures as V,reasoning as R
load=lambda p:json.loads(Path(p).read_text())
def main():
    base='runs/v125_development/'
    g=Y.Grammar(lemmas=L.Library.from_data(load(base+'promoted_information_lemmas.json')).lemmas,rewrites=E.Library.from_data(load(base+'promoted_shared_rewrites.json')).schemes,procedures=V.Library.from_data(load('runs/v126_development/procedure_library.json')).procedures,definitions=D.Library.from_data(load('runs/v128_development/combined_definition_library.json')).definitions,information=True,incremental=True,optimize_proofs=True,planning=True,agenda=True)
    rows=[]
    for case in load('tests/fixtures/v124_scoped_evaluation.json')['cases']:
        goal=Y.Goal.from_data(case['goal']);r=Y.synthesize(goal,{},g,max_depth=case['depth'])
        if r.program:
            if goal.kind=='fact':assert R.same(r.program.run(),goal.target)
            else:assert r.certificate.verify(goal.context,{})
        rows.append(dict(case=case,result=r.to_data(),actions=len(r.path) if r.path else None,kernel_steps=len(r.program.steps) if r.program else None))
    print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
